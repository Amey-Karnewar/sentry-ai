"""
===========================================================================
  app.py — Flask Web Application for Spam Detection
===========================================================================
  Serves the premium UI and provides REST API endpoints for
  real-time spam prediction with threat classification.
===========================================================================
"""

import os
import json
import pickle
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS

from utils import preprocess_for_prediction, classify_threat

# ---------------------------------------------------------------------------
#  Initialize Flask
# ---------------------------------------------------------------------------
app = Flask(__name__)
CORS(app)

# ---------------------------------------------------------------------------
#  Load trained model artifacts
# ---------------------------------------------------------------------------
MODELS_DIR = 'models'

model = pickle.load(open(os.path.join(MODELS_DIR, 'best_model.pkl'), 'rb'))
vectorizer = pickle.load(open(os.path.join(MODELS_DIR, 'vectorizer.pkl'), 'rb'))

# Load model comparison metrics
with open(os.path.join(MODELS_DIR, 'model_comparison.json'), 'r') as f:
    model_metrics = json.load(f)

print(f"✅ Loaded best model: {model_metrics.get('best_model', 'Unknown')}")


# ===========================================================================
#  Routes
# ===========================================================================

@app.route('/')
def home():
    """Serve the main UI page."""
    return send_from_directory('.', 'index.html')


@app.route('/predict', methods=['POST'])
def predict():
    """
    Predict whether a message is spam or ham.
    
    Request JSON: { "message": "text to analyze" }
    Response JSON: {
        "prediction": 0 or 1,
        "label": "ham" or "spam",
        "confidence": 0.0 - 1.0,
        "threat_type": "safe" | "spam" | "phishing" | "fraud" | "promo",
        "threat_label": "Human readable threat name",
        "description": "Detailed description",
        "indicators": ["list", "of", "detected", "indicators"]
    }
    """
    data = request.json
    message = data.get('message', '').strip()

    if not message:
        return jsonify({'error': 'No message provided'}), 400

    # Preprocess and predict
    vectorized = preprocess_for_prediction(message, vectorizer)
    prediction = int(model.predict(vectorized)[0])

    # Get confidence score
    try:
        proba = model.predict_proba(vectorized)[0]
        confidence = float(max(proba))
    except Exception:
        confidence = 0.95

    # Classify threat type
    threat_info = classify_threat(message, prediction)

    return jsonify({
        'prediction': prediction,
        'label': 'spam' if prediction == 1 else 'ham',
        'confidence': round(confidence, 4),
        **threat_info,
    })


@app.route('/api/stats')
def get_stats():
    """Return model performance statistics."""
    return jsonify(model_metrics)


@app.route('/api/visualizations')
def get_visualizations():
    """Return list of available visualization images."""
    viz_dir = os.path.join('static', 'images', 'visualizations')
    if os.path.exists(viz_dir):
        files = [f for f in os.listdir(viz_dir) if f.endswith('.png')]
        return jsonify({'visualizations': sorted(files)})
    return jsonify({'visualizations': []})


# ===========================================================================
#  Run Server
# ===========================================================================
if __name__ == '__main__':
    print("\n🚀 Starting SentryAI Spam Detection Server...")
    print("   Open http://127.0.0.1:5001 in your browser\n")
    app.run(port=5001, debug=True)
