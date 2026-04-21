# 🛡️ TruthGuard - AI Fake News Detection System

A production-ready fake news detection system that uses AI, live news verification, and trusted source analysis to identify misinformation.

## 🚀 Features

### ✅ **Core Capabilities**
- **Live News Verification**: Fetches real-time news from trusted sources
- **AI-Powered Analysis**: Uses ML models (TF-IDF + Logistic Regression) and semantic similarity
- **Trusted Source Filtering**: Only uses Reuters, BBC, AP, The Hindu, NDTV, etc.
- **Weighted Scoring**: Combines multiple factors for accurate verdicts
- **Voice Input**: Microphone support for hands-free verification
- **Batch Processing**: CSV upload for multiple news items
- **Professional UI**: Modern React frontend with real-time analytics

### ✅ **Technical Highlights**
- **ML Model**: 98.9% accuracy on balanced dataset
- **Semantic Similarity**: Uses Sentence Transformers (`all-MiniLM-L6-v2`)
- **Real-time API**: FastAPI backend with News API integration
- **Weighted Scoring**: 50% similarity + 30% credibility + 20% ML prediction
- **Production Ready**: Modular architecture, environment variables, error handling

## 📁 Project Structure

```
Final-Year-Project-master/
├── backend/                    # FastAPI backend
│   └── main.py               # Main API server
├── frontend/                  # React frontend
│   ├── src/
│   │   ├── App.js           # Main React component
│   │   ├── App.css          # Professional styling
│   │   └── index.js         # React entry point
│   └── package.json          # Frontend dependencies
├── models/                    # Trained ML models
│   ├── fake_news_model.joblib
│   └── tfidf_vectorizer.joblib
├── venv/                     # Datasets
│   ├── Fake.csv            # Fake news dataset
│   └── True.csv            # True news dataset
├── train_model.py           # ML training script
├── requirements.txt         # Python dependencies
├── .env                     # Environment variables
└── README.md               # This file
```

## 🛠️ Installation & Setup

### 1. Backend Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Train ML model
python train_model.py

# Start backend server
cd backend
python main.py
# Server runs on http://localhost:8000
```

### 2. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
# App runs on http://localhost:3000
```

## 🎯 How It Works

### **Verification Process**
1. **Input**: User enters news text or uses voice input
2. **Live News Fetch**: System fetches latest news from News API
3. **Semantic Analysis**: Calculates similarity with real news using Sentence Transformers
4. **Source Verification**: Checks credibility using trusted sources
5. **ML Prediction**: Uses trained model to predict authenticity
6. **Weighted Scoring**: Combines all factors using formula:
   ```
   FinalScore = 0.5(Similarity) + 0.3(Credibility) + 0.2(ML_Prediction)
   ```
7. **Verdict**:
   - Score > 75% → REAL NEWS
   - Score < 40% → FAKE NEWS  
   - Otherwise → UNVERIFIED

### **Example**
**Input**: "AP 10th results released"  
**System**: 
- Fetches live news about education/results
- Calculates semantic similarity with "Andhra Pradesh SSC results declared today"
- Checks trusted sources (The Hindu, NDTV, etc.)
- ML model predicts authenticity
- Weighted score determines final verdict

## 🔧 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/verify` | POST | Verify single news text |
| `/verify-batch` | POST | Verify multiple news from CSV |
| `/health` | GET | Health check |
| `/train` | GET | Train ML model |

## 📊 ML Model Performance

- **Accuracy**: 98.9%
- **Precision**: 99% (Fake), 99% (True)
- **Recall**: 99% (Fake), 99% (True)
- **F1-Score**: 99% (Fake), 99% (True)

## 🌐 Trusted Sources

- Reuters
- BBC News  
- Associated Press
- The Hindu
- NDTV
- The Indian Express
- Times of India
- Hindustan Times
- CNN
- Al Jazeera
- Bloomberg

## 🚀 Quick Start

1. **Clone and setup**:
```bash
git clone <repository>
cd Final-Year-Project-master
pip install -r requirements.txt
python train_model.py
```

2. **Start services**:
```bash
# Terminal 1: Backend
cd backend
python main.py

# Terminal 2: Frontend  
cd frontend
npm install
npm start
```

3. **Open browser**: http://localhost:3000

## 📈 Future Enhancements

- [ ] Multi-language support
- [ ] Browser extension
- [ ] Mobile app
- [ ] Social media integration
- [ ] Advanced NLP models (BERT, GPT)
- [ ] Real-time alerts
- [ ] API rate limiting
- [ ] User authentication
- [ ] Analytics dashboard

## 📄 License

MIT License - See LICENSE file

## 🤝 Contributing

Contributions welcome! Please read CONTRIBUTING.md for details.

## 📞 Support

For issues and questions, please open a GitHub issue.

---

**Built with ❤️ for a more informed world**