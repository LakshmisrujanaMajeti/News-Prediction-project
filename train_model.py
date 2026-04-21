"""
Fake News Detection Model Training Script
Trains a balanced model using TF-IDF + Logistic Regression
"""

import pandas as pd
import numpy as np
import os
import joblib
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
import warnings
warnings.filterwarnings('ignore')

def load_and_prepare_data():
    """Load and prepare balanced dataset"""
    print("Loading datasets...")
    
    # Load datasets
    fake_df = pd.read_csv('venv/Fake.csv')
    true_df = pd.read_csv('venv/True.csv')
    
    # Add labels
    fake_df['label'] = 0  # Fake news
    true_df['label'] = 1  # True news
    
    # Combine text from title and content
    fake_df['combined_text'] = fake_df['title'] + ' ' + fake_df['text']
    true_df['combined_text'] = true_df['title'] + ' ' + true_df['text']
    
    # Sample balanced dataset (to avoid memory issues)
    sample_size = min(len(fake_df), len(true_df), 20000)
    fake_sample = fake_df.sample(n=sample_size, random_state=42)
    true_sample = true_df.sample(n=sample_size, random_state=42)
    
    # Combine datasets
    df = pd.concat([fake_sample, true_sample], ignore_index=True)
    
    # Shuffle the data
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    print(f"Dataset size: {len(df)}")
    print(f"Fake news: {len(df[df['label']==0])}, True news: {len(df[df['label']==1])}")
    
    return df

def train_tfidf_model(df):
    """Train TF-IDF + Logistic Regression model"""
    print("\nTraining TF-IDF + Logistic Regression model...")
    
    # Split data
    X = df['combined_text']
    y = df['label']
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Create TF-IDF vectorizer
    vectorizer = TfidfVectorizer(
        max_features=10000,
        stop_words='english',
        ngram_range=(1, 2),
        min_df=5,
        max_df=0.7
    )
    
    # Fit and transform
    print("Vectorizing text...")
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf = vectorizer.transform(X_test)
    
    # Train Logistic Regression
    print("Training Logistic Regression...")
    model = LogisticRegression(
        C=1.0,
        max_iter=1000,
        random_state=42,
        class_weight='balanced'  # Handle class imbalance
    )
    
    model.fit(X_train_tfidf, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test_tfidf)
    y_pred_proba = model.predict_proba(X_test_tfidf)
    
    print("\nModel Evaluation:")
    print(f"Accuracy: {accuracy_score(y_test, y_pred):.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Fake', 'True']))
    
    # Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    print("\nConfusion Matrix:")
    print(cm)
    
    return model, vectorizer

def save_model(model, vectorizer):
    """Save trained model and vectorizer"""
    os.makedirs('models', exist_ok=True)
    
    model_path = 'models/fake_news_model.joblib'
    vectorizer_path = 'models/tfidf_vectorizer.joblib'
    
    joblib.dump(model, model_path)
    joblib.dump(vectorizer, vectorizer_path)
    
    print(f"\nModel saved to: {model_path}")
    print(f"Vectorizer saved to: {vectorizer_path}")
    
    # Test loading
    loaded_model = joblib.load(model_path)
    loaded_vectorizer = joblib.load(vectorizer_path)
    print("Model and vectorizer loaded successfully for verification")

def main():
    """Main training function"""
    print("=" * 60)
    print("FAKE NEWS DETECTION MODEL TRAINING")
    print("=" * 60)
    
    # Load and prepare data
    df = load_and_prepare_data()
    
    # Train model
    model, vectorizer = train_tfidf_model(df)
    
    # Save model
    save_model(model, vectorizer)
    
    print("\nTraining completed successfully!")
    
    # Test with sample predictions
    print("\nSample Predictions:")
    test_samples = [
        "Breaking: Earthquake hits Japan, tsunami warning issued",
        "Aliens land in New York City, government confirms",
        "COVID-19 vaccine proven 100% effective in new study",
        "President announces new economic stimulus package"
    ]
    
    loaded_model = joblib.load('models/fake_news_model.joblib')
    loaded_vectorizer = joblib.load('models/tfidf_vectorizer.joblib')
    
    for sample in test_samples:
        sample_vec = loaded_vectorizer.transform([sample])
        prediction = loaded_model.predict(sample_vec)[0]
        probability = loaded_model.predict_proba(sample_vec)[0]
        
        label = "True" if prediction == 1 else "Fake"
        confidence = probability[1] if prediction == 1 else probability[0]
        
        print(f"Text: {sample[:50]}...")
        print(f"Prediction: {label} (Confidence: {confidence:.2%})")
        print("-" * 40)

if __name__ == "__main__":
    main()