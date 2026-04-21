import os
import pandas as pd
import requests   # ✅ NEW

from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

# For similarity and ML
from difflib import SequenceMatcher
import re
from datetime import datetime, timedelta

# -----------------------
# PATH SETUP
# -----------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")

app = Flask(__name__, template_folder=TEMPLATE_DIR)
app.secret_key = "secret123"

# -----------------------
# DATABASE
# -----------------------
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(BASE_DIR, 'users.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# -----------------------
# MODEL
# -----------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

with app.app_context():
    db.create_all()

# -----------------------
# 🔥 NEWS API KEY (PUT YOUR KEY HERE)
# -----------------------
API_KEY = "5f71a29ec2a049b1b75b28ed15f54e05"

# -----------------------
# IMPROVED NEWS FETCHING WITH QUERY EXPANSION
# -----------------------
def expand_query_for_better_search(query):
    """
    Expand the query to get more relevant results
    """
    # Extract keywords
    words = query.lower().split()
    
    # Common news categories to add
    news_categories = ['news', 'update', 'latest', 'report', 'breaking']
    
    # Location-based expansion
    location_keywords = []
    if any(word in query.lower() for word in ['india', 'indian', 'delhi', 'mumbai', 'chennai', 'kolkata', 'bangalore']):
        location_keywords.extend(['india', 'indian', 'national'])
    if any(word in query.lower() for word in ['weather', 'rain', 'temperature', 'climate']):
        location_keywords.extend(['weather', 'forecast', 'meteorological', 'climate'])
    if any(word in query.lower() for word in ['politics', 'government', 'election', 'minister']):
        location_keywords.extend(['politics', 'government', 'policy'])
    if any(word in query.lower() for word in ['sports', 'cricket', 'football', 'match']):
        location_keywords.extend(['sports', 'game', 'tournament'])
    if any(word in query.lower() for word in ['technology', 'tech', 'ai', 'computer']):
        location_keywords.extend(['technology', 'innovation', 'digital'])
    
    # Combine all keywords
    expanded_keywords = list(set(words[:5] + news_categories[:2] + location_keywords[:3]))
    
    # Create expanded query
    expanded_query = ' OR '.join(expanded_keywords)
    
    return expanded_query

def get_latest_news_with_sources(query):
    """
    Fetch news with improved query expansion and multiple search strategies
    """
    # Strategy 1: Original query
    search_query1 = ' '.join(query.split()[:8])
    
    # Strategy 2: Expanded query
    search_query2 = expand_query_for_better_search(query)
    
    # Strategy 3: Keywords only (remove common words)
    words = [word for word in query.split() if len(word) > 3]
    search_query3 = ' '.join(words[:6]) if words else query
    
    all_articles = []
    all_articles_with_sources = []
    
    # Try multiple search strategies
    search_queries = [search_query1, search_query2, search_query3]
    
    for search_query in search_queries:
        if not search_query.strip():
            continue
            
        url = f"https://newsapi.org/v2/everything?q={search_query}&apiKey={API_KEY}&pageSize=15&sortBy=relevancy&language=en"
        
        try:
            response = requests.get(url, timeout=10)
            data = response.json()
            
            if data.get("status") == "ok":
                for item in data["articles"]:
                    article_text = item["title"] + " - " + item.get("description", "")
                    
                    # Avoid duplicates
                    if article_text not in all_articles:
                        all_articles.append(article_text)
                        
                        # Store detailed article info including source
                        all_articles_with_sources.append({
                            'text': article_text,
                            'title': item["title"],
                            'description': item.get("description", ""),
                            'source': item.get("source", {}).get("name", "Unknown"),
                            'url': item.get("url", ""),
                            'publishedAt': item.get("publishedAt", ""),
                            'search_query': search_query
                        })
        except Exception as e:
            print(f"Error fetching news for query '{search_query}': {e}")
            continue
    
    # If no results, try a broader search
    if not all_articles:
        print("No results with specific queries, trying broader search...")
        # Extract main keywords
        main_words = [word for word in query.split() if len(word) > 3][:3]
        if main_words:
            broad_query = ' OR '.join(main_words)
            url = f"https://newsapi.org/v2/everything?q={broad_query}&apiKey={API_KEY}&pageSize=10&sortBy=publishedAt&language=en"
            
            try:
                response = requests.get(url, timeout=10)
                data = response.json()
                
                if data.get("status") == "ok":
                    for item in data["articles"]:
                        article_text = item["title"] + " - " + item.get("description", "")
                        
                        if article_text not in all_articles:
                            all_articles.append(article_text)
                            all_articles_with_sources.append({
                                'text': article_text,
                                'title': item["title"],
                                'description': item.get("description", ""),
                                'source': item.get("source", {}).get("name", "Unknown"),
                                'url': item.get("url", ""),
                                'publishedAt': item.get("publishedAt", ""),
                                'search_query': broad_query
                            })
            except Exception as e:
                print(f"Error in broad search: {e}")
    
    return all_articles, all_articles_with_sources

# -----------------------
# TRUSTED NEWS SOURCES LIST
# -----------------------
TRUSTED_SOURCES = [
    # Major international news agencies
    'Reuters', 'Associated Press', 'AFP', 'BBC News', 'CNN', 
    'Al Jazeera', 'Bloomberg', 'The New York Times', 'The Washington Post',
    'The Guardian', 'The Wall Street Journal', 'NPR', 'PBS', 'CBS News',
    'ABC News', 'NBC News', 'Fox News', 'MSNBC', 'CNBC', 'Forbes',
    'Time', 'Newsweek', 'The Economist', 'Financial Times',
    
    # Indian trusted sources
    'The Hindu', 'The Indian Express', 'Times of India', 'Hindustan Times',
    'NDTV', 'India Today', 'Mint', 'Business Standard', 'Deccan Herald',
    'The Tribune', 'The Telegraph', 'Outlook', 'Frontline',
    
    # Regional trusted sources
    'Eenadu', 'Sakshi', 'Andhra Jyothy', 'Mana Telangana',
    
    # Government and official sources
    'PIB India', 'Press Information Bureau', 'Government of India'
]

def is_trusted_source(source_name):
    """Check if a news source is in our trusted list"""
    if not source_name:
        return False
    
    source_lower = source_name.lower()
    for trusted in TRUSTED_SOURCES:
        if trusted.lower() in source_lower:
            return True
    return False

def calculate_source_credibility_score(articles_with_sources):
    """Calculate credibility score based on source trustworthiness"""
    if not articles_with_sources:
        return 0
    
    trusted_count = 0
    total_articles = len(articles_with_sources)
    
    for article in articles_with_sources:
        source = article.get('source', 'Unknown')
        if is_trusted_source(source):
            trusted_count += 1
    
    # Calculate percentage of articles from trusted sources
    if total_articles > 0:
        return (trusted_count / total_articles) * 100
    return 0

# -----------------------
# 🔥 ENHANCED NEWS DETECTION WITH SOURCE CREDIBILITY
# -----------------------
def calculate_news_credibility(user_text, articles, articles_with_sources):
    """
    Enhanced credibility calculation with source verification
    """
    if not articles:
        return {
            'status': 'Fake News',
            'confidence': 85,
            'real_percentage': 15,
            'fake_percentage': 85,
            'reason': 'No related news found in recent articles',
            'source_credibility': 0,
            'trusted_sources_found': 0,
            'sources': []
        }
    
    user_lower = user_text.lower().strip()
    
    # Remove common noise words for better matching
    noise_words = ['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were']
    user_words = [word for word in user_lower.split() if word not in noise_words and len(word) > 2]
    
    similarities = []
    keyword_matches = []
    trusted_sources = []
    all_sources = []
    
    for i, article in enumerate(articles):
        article_lower = article.lower()
        
        # Calculate text similarity
        similarity = SequenceMatcher(None, user_lower, article_lower).ratio()
        similarities.append(similarity)
        
        # Calculate keyword matching
        article_words = [word for word in article_lower.split() if word not in noise_words and len(word) > 2]
        common_words = set(user_words) & set(article_words)
        if len(user_words) > 0:
            keyword_match = len(common_words) / len(user_words)
            keyword_matches.append(keyword_match)
        
        # Check source credibility
        if i < len(articles_with_sources):
            source_info = articles_with_sources[i]
            source_name = source_info.get('source', 'Unknown')
            all_sources.append(source_name)
            
            if is_trusted_source(source_name):
                trusted_sources.append({
                    'name': source_name,
                    'title': source_info.get('title', ''),
                    'url': source_info.get('url', '')
                })
    
    # Get best matches
    max_similarity = max(similarities) if similarities else 0
    max_keyword_match = max(keyword_matches) if keyword_matches else 0
    avg_similarity = sum(similarities) / len(similarities) if similarities else 0
    
    # Calculate source credibility score
    source_credibility = calculate_source_credibility_score(articles_with_sources)
    
    # Enhanced scoring algorithm with source credibility
    # Weight different factors
    similarity_score = max_similarity * 0.35
    keyword_score = max_keyword_match * 0.25
    avg_score = avg_similarity * 0.15
    source_score = (source_credibility / 100) * 0.15
    article_count_bonus = min(len(articles) / 20, 0.1)  # Bonus for more articles found
    
    total_score = similarity_score + keyword_score + avg_score + source_score + article_count_bonus
    
    # Convert to percentage
    real_percentage = min(int(total_score * 100), 95)  # Cap at 95%
    fake_percentage = 100 - real_percentage
    
    # Determine status based on improved thresholds with source consideration
    if real_percentage >= 60 and source_credibility >= 50:
        status = "Real News (Verified Sources)"
        confidence = real_percentage
        reason = f"High similarity ({max_similarity:.2f}) with articles from trusted sources"
    elif real_percentage >= 60:
        status = "Real News"
        confidence = real_percentage
        reason = f"High similarity ({max_similarity:.2f}) with recent articles"
    elif real_percentage >= 40 and source_credibility >= 70:
        status = "Likely Real (Trusted Sources)"
        confidence = real_percentage
        reason = f"Moderate similarity ({max_similarity:.2f}) with articles from highly trusted sources"
    elif real_percentage >= 40:
        status = "Possibly Real"
        confidence = real_percentage
        reason = f"Moderate similarity ({max_similarity:.2f}) with recent articles"
    elif real_percentage >= 25:
        status = "Uncertain"
        confidence = 50
        reason = f"Low similarity ({max_similarity:.2f}) with recent articles"
    elif source_credibility >= 80 and real_percentage >= 20:
        status = "Likely Real (Highly Trusted Sources)"
        confidence = source_credibility
        reason = f"Found in highly trusted sources despite low similarity"
    else:
        status = "Fake News"
        confidence = fake_percentage
        reason = f"Very low similarity ({max_similarity:.2f}) and no trusted sources"
    
    return {
        'status': status,
        'confidence': confidence,
        'real_percentage': real_percentage,
        'fake_percentage': fake_percentage,
        'reason': reason,
        'max_similarity': round(max_similarity, 3),
        'articles_found': len(articles),
        'source_credibility': round(source_credibility, 1),
        'trusted_sources_found': len(trusted_sources),
        'trusted_sources': trusted_sources[:5],  # Show top 5 trusted sources
        'all_sources': list(set(all_sources))[:10]  # Show unique sources
    }

# -----------------------
# ROUTES
# -----------------------

@app.route('/')
def home():
    if 'user' in session:
        return redirect(url_for('detect'))
    return redirect(url_for('login'))

# -----------------------
# SIGNUP
# -----------------------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if not username or not password:
            return "Fill all fields ❌"

        username = username.strip()

        if User.query.filter_by(username=username).first():
            return "Username already exists ❌"

        hashed_pw = generate_password_hash(password)

        user = User(username=username, password=hashed_pw)
        db.session.add(user)
        db.session.commit()

        return redirect(url_for('login'))

    return render_template('signup.html')

# -----------------------
# LOGIN
# -----------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if not username or not password:
            return "Enter all fields ❌"

        username = username.strip()

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            session['user'] = username
            return redirect(url_for('detect'))
        else:
            return "Invalid username or password ❌"

    return render_template('login.html')

# -----------------------
# 🔥 FAKE NEWS PAGE (UPDATED WITH VOICE INPUT)
# -----------------------
@app.route('/detect', methods=['GET', 'POST'])
def detect():
    if 'user' not in session:
        return redirect(url_for('login'))

    result_data = None
    articles = []
    file_results = []

    if request.method == 'POST':
        news = request.form.get('news')
        voice_text = request.form.get('voice_text')  # From voice input
        file = request.files.get('file')

        # Use voice text if provided, otherwise use typed text
        text_to_analyze = voice_text if voice_text else news

        if text_to_analyze:
            try:
                articles, articles_with_sources = get_latest_news_with_sources(text_to_analyze)
                result_data = calculate_news_credibility(text_to_analyze, articles, articles_with_sources)
            except Exception as e:
                result_data = {
                    'status': 'Error',
                    'confidence': 0,
                    'real_percentage': 0,
                    'fake_percentage': 0,
                    'reason': f"Error fetching news: {str(e)}",
                    'source_credibility': 0,
                    'trusted_sources_found': 0,
                    'trusted_sources': [],
                    'all_sources': []
                }
        elif file and file.filename.endswith('.csv'):
            try:
                df = pd.read_csv(file)
                if 'text' in df.columns:
                    for idx, row in df.iterrows():
                        text = str(row['text']).strip()
                        if text:
                            try:
                                articles_batch, articles_with_sources_batch = get_latest_news_with_sources(text)
                                pred_data = calculate_news_credibility(text, articles_batch, articles_with_sources_batch)
                                file_results.append((text, pred_data))
                            except Exception as e:
                                file_results.append((text, {
                                    'status': 'Error',
                                    'confidence': 0,
                                    'real_percentage': 0,
                                    'fake_percentage': 0,
                                    'reason': f"Error: {str(e)}",
                                    'source_credibility': 0,
                                    'trusted_sources_found': 0,
                                    'trusted_sources': [],
                                    'all_sources': []
                                }))
                else:
                    result_data = {
                        'status': 'Error',
                        'confidence': 0,
                        'real_percentage': 0,
                        'fake_percentage': 0,
                        'reason': "CSV must have a 'text' column"
                    }
            except Exception as e:
                result_data = {
                    'status': 'Error',
                    'confidence': 0,
                    'real_percentage': 0,
                    'fake_percentage': 0,
                    'reason': f"Error processing file: {str(e)}"
                }
        else:
            result_data = {
                'status': 'Error',
                'confidence': 0,
                'real_percentage': 0,
                'fake_percentage': 0,
                'reason': "Please enter news text or upload a valid CSV file"
            }

    return render_template(
        'index.html',
        result_data=result_data,
        articles=articles,
        username=session['user'],
        file_results=file_results
    )

# -----------------------
# LOGOUT
# -----------------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# -----------------------
if __name__ == "__main__":
    app.run(debug=True)