"""
Simple Fake News Detection App
Fast working version with ML model, News API, Voice Input, and Image Upload
"""

from flask import Flask, render_template, request, jsonify
import joblib
import requests
import numpy as np
from sentence_transformers import SentenceTransformer, util
import torch
import base64
import io
from PIL import Image
import pytesseract
import os

app = Flask(__name__)

# Load models
print("Loading models...")
ml_model = joblib.load('models/fake_news_model.joblib')
vectorizer = joblib.load('models/tfidf_vectorizer.joblib')
sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
print("Models loaded!")

# News API
API_KEY = "5f71a29ec2a049b1b75b28ed15f54e05"

# Trusted sources
TRUSTED_SOURCES = ['Reuters', 'BBC News', 'Associated Press', 'The Hindu', 'NDTV']

# OCR setup (optional - requires Tesseract installation)
try:
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    OCR_AVAILABLE = True
except:
    OCR_AVAILABLE = False
    print("OCR not available. Install Tesseract for image text extraction.")

def fetch_news(query):
    """Fetch news from API"""
    url = f"https://newsapi.org/v2/everything?q={query}&apiKey={API_KEY}&pageSize=10"
    try:
        response = requests.get(url, timeout=5)
        data = response.json()
        articles = []
        if data.get('status') == 'ok':
            for article in data['articles'][:5]:
                articles.append({
                    'title': article['title'],
                    'source': article['source']['name'],
                    'description': article.get('description', ''),
                    'url': article['url']
                })
        return articles
    except:
        return []

def extract_text_from_image(image_data):
    """Extract text from image using OCR"""
    if not OCR_AVAILABLE:
        return "OCR not available. Please install Tesseract for image text extraction."
    
    try:
        # Decode base64 image
        if ',' in image_data:
            image_data = image_data.split(',')[1]
        
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))
        
        # Extract text
        text = pytesseract.image_to_string(image)
        return text.strip() if text.strip() else "No text found in image"
    except Exception as e:
        return f"Error extracting text: {str(e)}"

def check_news(text):
    """Check if news is real or fake"""
    # 1. ML Prediction
    text_vec = vectorizer.transform([text])
    ml_score = ml_model.predict_proba(text_vec)[0][1]  # Probability of being TRUE
    
    # 2. Fetch live news
    articles = fetch_news(text)
    
    # 3. Semantic similarity
    similarity_score = 0
    if articles:
        article_texts = [f"{a['title']} {a['description']}" for a in articles]
        article_embeddings = sentence_model.encode(article_texts, convert_to_tensor=True)
        text_embedding = sentence_model.encode(text, convert_to_tensor=True)
        similarities = util.cos_sim(text_embedding, article_embeddings)[0]
        similarity_score = float(torch.max(similarities))
    
    # 4. Source credibility
    source_score = 0
    if articles:
        trusted_count = sum(1 for a in articles if a['source'] in TRUSTED_SOURCES)
        source_score = trusted_count / len(articles)
    
    # 5. Weighted score
    weighted_score = (0.5 * similarity_score) + (0.3 * source_score) + (0.2 * ml_score)
    
    # 6. Determine verdict
    if weighted_score > 0.75:
        verdict = "REAL NEWS"
    elif weighted_score < 0.40:
        verdict = "FAKE NEWS"
    else:
        verdict = "UNVERIFIED"
    
    return {
        'verdict': verdict,
        'confidence': weighted_score,
        'ml_score': ml_score,
        'similarity': similarity_score,
        'source_score': source_score,
        'articles_found': len(articles),
        'trusted_sources': [a['source'] for a in articles if a['source'] in TRUSTED_SOURCES],
        'explanation': f"ML: {ml_score:.1%}, Similarity: {similarity_score:.1%}, Sources: {source_score:.1%}"
    }

@app.route('/')
def home():
    return render_template('simple_index.html')

@app.route('/check', methods=['POST'])
def check():
    data = request.json
    text = data.get('text', '')
    image_data = data.get('image', '')
    
    # If image provided, extract text
    if image_data and not text:
        if OCR_AVAILABLE:
            text = extract_text_from_image(image_data)
        else:
            text = "Image uploaded but OCR not available. Please enter text manually."
    
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    
    result = check_news(text)
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True, port=5000)