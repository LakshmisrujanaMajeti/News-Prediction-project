"""
FastAPI Backend for Fake News Detection
Production-ready backend with ML model, News API integration, and weighted scoring
"""

import os
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from fastapi import FastAPI, HTTPException, Depends, Request, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn
from typing import List, Optional, Dict, Any
import pandas as pd
import numpy as np
import joblib
import requests
from datetime import datetime, timedelta
import re
from sentence_transformers import SentenceTransformer, util
import torch
import asyncio
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Fake News Detection API",
    description="AI-powered fake news detection with live news verification",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
NEWS_API_KEY = os.getenv("NEWS_API_KEY", "5f71a29ec2a049b1b75b28ed15f54e05")
MODEL_PATH = os.getenv("MODEL_PATH", "./models/fake_news_model.joblib")
VECTORIZER_PATH = os.getenv("VECTORIZER_PATH", "./models/tfidf_vectorizer.joblib")
SENTENCE_MODEL_NAME = os.getenv("SENTENCE_MODEL_NAME", "all-MiniLM-L6-v2")

# Trusted sources
TRUSTED_SOURCES = [
    "Reuters", "BBC News", "Associated Press", "The Hindu", "NDTV",
    "The Indian Express", "The Times of India", "Hindustan Times",
    "CNN", "Al Jazeera", "Bloomberg", "The New York Times", "The Washington Post",
    "The Guardian", "The Wall Street Journal"
]

# Global variables for models
ml_model = None
vectorizer = None
sentence_model = None

# Load models on startup
@app.on_event("startup")
async def startup_event():
    """Load ML models on startup"""
    global ml_model, vectorizer, sentence_model
    
    try:
        # Load TF-IDF model
        if os.path.exists(MODEL_PATH) and os.path.exists(VECTORIZER_PATH):
            ml_model = joblib.load(MODEL_PATH)
            vectorizer = joblib.load(VECTORIZER_PATH)
            logger.info("TF-IDF model loaded successfully")
        else:
            logger.warning("TF-IDF model files not found. Run train_model.py first")
        
        # Load Sentence Transformer model
        sentence_model = SentenceTransformer(SENTENCE_MODEL_NAME)
        logger.info(f"Sentence Transformer model '{SENTENCE_MODEL_NAME}' loaded")
        
    except Exception as e:
        logger.error(f"Error loading models: {e}")
        raise

# ==================== NEWS API FUNCTIONS ====================

async def fetch_live_news(query: str, max_results: int = 20) -> List[Dict[str, Any]]:
    """
    Fetch live news from News API with multiple search strategies
    """
    try:
        # Clean and prepare query
        query = query.strip()
        
        # Strategy 1: Direct query
        url1 = f"https://newsapi.org/v2/everything?q={query}&apiKey={NEWS_API_KEY}&pageSize={max_results}&sortBy=relevancy&language=en"
        
        # Strategy 2: Broader search with keywords
        keywords = [word for word in query.split() if len(word) > 3][:5]
        if keywords:
            broad_query = " OR ".join(keywords)
            url2 = f"https://newsapi.org/v2/everything?q={broad_query}&apiKey={NEWS_API_KEY}&pageSize={max_results//2}&sortBy=publishedAt&language=en"
        else:
            url2 = None
        
        all_articles = []
        
        # Fetch from first URL
        response1 = requests.get(url1, timeout=10)
        if response1.status_code == 200:
            data1 = response1.json()
            if data1.get("status") == "ok":
                all_articles.extend(data1.get("articles", []))
        
        # Fetch from second URL if available
        if url2:
            response2 = requests.get(url2, timeout=10)
            if response2.status_code == 200:
                data2 = response2.json()
                if data2.get("status") == "ok":
                    # Add unique articles
                    existing_urls = {article.get("url", "") for article in all_articles}
                    for article in data2.get("articles", []):
                        if article.get("url", "") not in existing_urls:
                            all_articles.append(article)
        
        # Process articles
        processed_articles = []
        for article in all_articles[:max_results]:
            processed_articles.append({
                "title": article.get("title", ""),
                "description": article.get("description", ""),
                "content": article.get("content", ""),
                "source": article.get("source", {}).get("name", "Unknown"),
                "url": article.get("url", ""),
                "published_at": article.get("publishedAt", ""),
                "is_trusted": article.get("source", {}).get("name", "") in TRUSTED_SOURCES
            })
        
        logger.info(f"Fetched {len(processed_articles)} articles for query: {query}")
        return processed_articles
        
    except Exception as e:
        logger.error(f"Error fetching news: {e}")
        return []

# ==================== SEMANTIC SIMILARITY ====================

def calculate_semantic_similarity(user_text: str, articles: List[Dict[str, Any]]) -> float:
    """
    Calculate semantic similarity between user text and articles using Sentence Transformers
    """
    if not articles:
        return 0.0
    
    try:
        # Encode user text
        user_embedding = sentence_model.encode(user_text, convert_to_tensor=True)
        
        # Encode article texts
        article_texts = []
        for article in articles:
            article_text = f"{article['title']} {article['description']}"
            article_texts.append(article_text)
        
        article_embeddings = sentence_model.encode(article_texts, convert_to_tensor=True)
        
        # Calculate cosine similarities
        similarities = util.cos_sim(user_embedding, article_embeddings)[0]
        
        # Get maximum similarity
        max_similarity = float(torch.max(similarities))
        
        return max_similarity
        
    except Exception as e:
        logger.error(f"Error calculating semantic similarity: {e}")
        return 0.0

# ==================== SOURCE CREDIBILITY ====================

def calculate_source_credibility(articles: List[Dict[str, Any]]) -> float:
    """
    Calculate credibility score based on trusted sources
    """
    if not articles:
        return 0.0
    
    trusted_count = sum(1 for article in articles if article.get("is_trusted", False))
    total_articles = len(articles)
    
    if total_articles == 0:
        return 0.0
    
    credibility_score = trusted_count / total_articles
    
    # Bonus for having multiple trusted sources
    if trusted_count >= 3:
        credibility_score = min(1.0, credibility_score + 0.2)
    
    return credibility_score

# ==================== ML MODEL PREDICTION ====================

def predict_with_ml_model(text: str) -> Dict[str, Any]:
    """
    Predict using TF-IDF + Logistic Regression model
    """
    if ml_model is None or vectorizer is None:
        return {"prediction": 0.5, "confidence": 0.5}
    
    try:
        # Vectorize text
        text_vector = vectorizer.transform([text])
        
        # Get prediction and probability
        prediction = ml_model.predict(text_vector)[0]
        probabilities = ml_model.predict_proba(text_vector)[0]
        
        # Return as fake probability (0 = fake, 1 = true)
        fake_probability = probabilities[0]  # Probability of being fake
        true_probability = probabilities[1]  # Probability of being true
        
        # We want probability of being TRUE
        return {
            "prediction": float(true_probability),
            "confidence": max(true_probability, fake_probability),
            "is_fake": prediction == 0
        }
        
    except Exception as e:
        logger.error(f"Error in ML prediction: {e}")
        return {"prediction": 0.5, "confidence": 0.5}

# ==================== WEIGHTED SCORING ====================

async def calculate_final_verdict(user_text: str) -> Dict[str, Any]:
    """
    Calculate final verdict using weighted scoring
    FinalScore = 0.5(ArticleSimilarity) + 0.3(SourceCredibility) + 0.2(ModelPrediction)
    """
    try:
        # Step 1: Fetch live news
        articles = await fetch_live_news(user_text)
        
        # Step 2: Calculate semantic similarity
        similarity_score = calculate_semantic_similarity(user_text, articles)
        
        # Step 3: Calculate source credibility
        source_score = calculate_source_credibility(articles)
        
        # Step 4: Get ML model prediction
        ml_result = predict_with_ml_model(user_text)
        ml_score = ml_result["prediction"]
        
        # Step 5: Calculate weighted score
        weighted_score = (
            0.5 * similarity_score +
            0.3 * source_score +
            0.2 * ml_score
        )
        
        # Step 6: Determine verdict
        if weighted_score > 0.75:
            verdict = "REAL NEWS"
            confidence = weighted_score
        elif weighted_score < 0.40:
            verdict = "FAKE NEWS"
            confidence = 1 - weighted_score
        else:
            verdict = "UNVERIFIED"
            confidence = 0.5
        
        # Step 7: Prepare response
        trusted_articles = [article for article in articles if article.get("is_trusted", False)]
        
        response = {
            "verdict": verdict,
            "confidence": round(confidence, 3),
            "weighted_score": round(weighted_score, 3),
            "component_scores": {
                "semantic_similarity": round(similarity_score, 3),
                "source_credibility": round(source_score, 3),
                "ml_prediction": round(ml_score, 3)
            },
            "articles_found": len(articles),
            "trusted_articles_found": len(trusted_articles),
            "supporting_articles": trusted_articles[:5],  # Top 5 trusted articles
            "all_sources": list(set([article.get("source", "Unknown") for article in articles]))[:10],
            "explanation": generate_explanation(verdict, weighted_score, similarity_score, source_score, ml_score)
        }
        
        return response
        
    except Exception as e:
        logger.error(f"Error calculating verdict: {e}")
        raise HTTPException(status_code=500, detail=str(e))

def generate_explanation(verdict: str, weighted_score: float, 
                         similarity: float, source_score: float, ml_score: float) -> str:
    """
    Generate human-readable explanation
    """
    explanations = []
    
    if verdict == "REAL NEWS":
        explanations.append("This news appears to be authentic based on multiple verification factors.")
        if similarity > 0.7:
            explanations.append("High semantic similarity with recent trusted news articles.")
        if source_score > 0.6:
            explanations.append("Multiple trusted news sources have reported similar information.")
        if ml_score > 0.7:
            explanations.append("Machine learning model indicates high probability of authenticity.")
    
    elif verdict == "FAKE NEWS":
        explanations.append("This news appears to be fake or misleading.")
        if similarity < 0.3:
            explanations.append("Low similarity with recent news articles from trusted sources.")
        if source_score < 0.2:
            explanations.append("No credible news sources have reported this information.")
        if ml_score < 0.3:
            explanations.append("Machine learning model indicates high probability of being fake.")
    
    else:  # UNVERIFIED
        explanations.append("Unable to verify this news with high confidence.")
        explanations.append("Consider checking multiple sources or waiting for more information.")
    
    return " ".join(explanations)

# ==================== API ENDPOINTS ====================

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Fake News Detection API",
        "version": "1.0.0",
        "endpoints": {
            "/verify": "POST - Verify news text",
            "/health": "GET - Health check",
            "/train": "GET - Train model (admin)"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    models_loaded = ml_model is not None and vectorizer is not None and sentence_model is not None
    return {
        "status": "healthy" if models_loaded else "degraded",
        "models_loaded": models_loaded,
        "timestamp": datetime.now().isoformat()
    }

@app.post("/verify")
async def verify_news(text: str = Form(...)):
    """
    Verify news text
    """
    if not text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    
    try:
        result = await calculate_final_verdict(text)
        return JSONResponse(content=result)
        
    except Exception as e:
        logger.error(f"Error verifying news: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/verify-batch")
async def verify_batch(file: UploadFile = File(...)):
    """
    Verify multiple news texts from CSV file
    """
    try:
        # Read CSV file
        contents = await file.read()
        df = pd.read_csv(pd.io.common.BytesIO(contents))
        
        if 'text' not in df.columns:
            raise HTTPException(status_code=400, detail="CSV must contain 'text' column")
        
        results = []
        for idx, row in df.iterrows():
            text = str(row['text']).strip()
            if text:
                try:
                    result = await calculate_final_verdict(text)
                    results.append({
                        "text": text[:100] + ("..." if len(text) > 100 else ""),
                        "verdict": result["verdict"],
                        "confidence": result["confidence"],
                        "weighted_score": result["weighted_score"]
                    })
                except Exception as e:
                    results.append({
                        "text": text[:100] + ("..." if len(text) > 100 else ""),
                        "error": str(e)
                    })
        
        return {
            "total_processed": len(results),
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Error processing batch file: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/train")
async def train_model():
    """
    Train the ML model (admin endpoint)
    """
    # This would typically be protected in production
    try:
        import subprocess
        result = subprocess.run([sys.executable, "train_model.py"], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            return {"message": "Model training completed", "output": result.stdout}
        else:
            return {"message": "Model training failed", "error": result.stderr}
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== RUN APPLICATION ====================

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        reload=os.getenv("DEBUG", "True").lower() == "true"
    )