# 🛡️ SentryAI — AI-Powered Spam Message Detection System

An intelligent spam detection system built with **Python**, **Machine Learning**, and **Natural Language Processing**. Classifies messages as Spam or Safe (Ham) in real-time with detailed threat categorization.

---

## ✨ Features

- **Multi-Model Comparison** — Trains and compares Naive Bayes, Logistic Regression, Random Forest, and SVM
- **Real-Time Prediction** — Instant spam/safe classification with confidence scores
- **Threat Categorization** — Detects Spam, Phishing, Fraud/Scam, and Promotional messages
- **NLP Pipeline** — Tokenization, lemmatization, stopword removal, and feature engineering
- **Data Visualizations** — Word clouds, distribution charts, model comparison, confusion matrices
- **Premium Web UI** — Glassmorphism dark theme with smooth animations
- **Responsive Design** — Works on desktop, tablet, and mobile

---

## 📁 Folder Structure

```
spam detection model/
├── dataset/
│   └── spam.csv                 # SMS Spam Collection dataset (5,572 messages)
├── models/
│   ├── best_model.pkl           # Best performing model (auto-selected)
│   ├── vectorizer.pkl           # Fitted TF-IDF vectorizer
│   └── model_comparison.json    # Performance metrics for all models
├── static/
│   ├── css/style.css            # Premium design system
│   ├── js/app.js                # Frontend application logic
│   └── images/
│       └── visualizations/      # Generated training visualizations
├── templates/
│   └── index.html               # Flask Jinja2 template
├── app.py                       # Flask web application
├── train_model.py               # ML training pipeline
├── utils.py                     # Shared NLP utilities
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

---

## 🚀 Installation

### 1. Clone or navigate to the project

```bash
cd "spam detection model"
```

### 2. Create a virtual environment (recommended)

```bash
python3 -m venv venv
source venv/bin/activate   # macOS/Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Train the models

```bash
python train_model.py
```

This will:
- Preprocess the dataset
- Train 4 ML models
- Generate visualizations
- Save the best model to `models/`

### 5. Run the web application

```bash
python app.py
```

Open **http://127.0.0.1:5001** in your browser.

---

## 📊 Dataset

Uses the **SMS Spam Collection Dataset** containing 5,572 SMS messages labeled as `ham` (legitimate) or `spam`.

- **Ham messages:** ~4,825 (86.6%)
- **Spam messages:** ~747 (13.4%)
- **Source:** UCI Machine Learning Repository

---

## 🧠 Model Training Explanation

### Preprocessing Pipeline
1. **Lowercase conversion** — Normalize text case
2. **Punctuation removal** — Strip all punctuation characters
3. **Tokenization** — Split text into individual words
4. **Stopword removal** — Remove common English words (the, is, at, etc.)
5. **Lemmatization** — Reduce words to their base form (running → run)
6. **Feature engineering** — Extract spam indicators (URLs, phone numbers, urgency, etc.)

### Feature Extraction
- **TF-IDF Vectorizer** with 8,000 features, trigrams (1-3 word combinations), and sublinear TF scaling

### Models Trained
| Model | Description |
|-------|-------------|
| **Multinomial Naive Bayes** | Probabilistic classifier, fast and effective for text |
| **Logistic Regression** | Linear model with class weighting for spam emphasis |
| **Random Forest** | Ensemble of decision trees with balanced class weights |
| **Support Vector Machine** | Linear SVM with probability calibration |

### Auto-Selection
The system automatically selects the best model based on **F1-score** (spam class), balancing precision and recall.

---

## 🔍 Threat Detection Categories

| Category | Description | Indicators |
|----------|-------------|------------|
| ✅ **Safe** | Legitimate message | No spam markers |
| 🚨 **Spam** | General unsolicited content | Caps, exclamation marks |
| 🎣 **Phishing** | Identity/credential theft | URLs + urgency language |
| 💰 **Fraud/Scam** | Financial fraud | Money references + urgency |
| 📢 **Promotional** | Unwanted advertising | Offers, discounts, deals |

---

## 🛠️ Tech Stack

| Technology | Purpose |
|-----------|---------|
| Python 3 | Core language |
| scikit-learn | ML models and evaluation |
| NLTK | NLP preprocessing |
| TF-IDF | Feature extraction |
| Flask | Web framework |
| Matplotlib & Seaborn | Visualizations |
| WordCloud | Word cloud generation |
| HTML/CSS/JS | Frontend interface |

---

## 🔮 Future Scope & Improvements

- **Deep Learning** — Implement LSTM/BERT for improved accuracy on complex patterns
- **Multi-language Support** — Extend NLP pipeline to detect spam in multiple languages
- **Email Analysis** — Expand to email headers, attachments, and sender reputation
- **API Integration** — REST API for third-party integration
- **User Feedback Loop** — Allow users to report false positives/negatives to retrain the model
- **Browser Extension** — Real-time spam detection in email clients
- **Docker Deployment** — Containerized deployment for production environments
- **Database Logging** — Store predictions for analytics and model improvement

---

## 📄 License

This project is for educational purposes.

---

Built with ❤️ using Python, Machine Learning, and NLP.
