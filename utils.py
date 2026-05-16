"""
===========================================================================
  utils.py — Shared NLP Utilities for the Spam Detection System
===========================================================================
"""

import re
import ssl
import string
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

# Fix SSL for NLTK downloads on macOS
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

# Download required NLTK data
for resource in ['stopwords', 'wordnet', 'omw-1.4']:
    try:
        nltk.data.find(f'corpora/{resource}')
    except LookupError:
        nltk.download(resource, quiet=True)

STOP_WORDS = set(stopwords.words('english'))
LEMMATIZER = WordNetLemmatizer()

URGENCY_WORDS = [
    'urgent', 'hurry', 'now', 'immediately', 'limited', 'expire',
    'act now', "don't miss", 'last chance', 'today only', 'asap',
]

PROMO_WORDS = [
    'free', 'win', 'winner', 'won', 'prize', 'congratulations',
    'offer', 'discount', 'deal', 'order', 'buy', 'sale', 'claim',
    'reward', 'bonus', 'gift', 'subscribe', 'click', 'promotion',
]

PHISHING_WORDS = [
    'verify your account', 'confirm your identity', 'update your payment',
    'suspicious activity', 'account suspended', 'security alert',
    'click here to verify', 'login now', 'reset your password',
]

SCAM_WORDS = [
    'inheritance', 'lottery', 'beneficiary', 'wire transfer',
    'nigerian prince', 'bank transfer', 'million dollars',
]


def _match_keywords(text: str, keywords: list) -> bool:
    """Match keywords using word boundaries for single words, substring for phrases."""
    for kw in keywords:
        if ' ' in kw:
            # Multi-word phrase: use substring matching
            if kw in text:
                return True
        else:
            # Single word: use word boundary regex to avoid partial matches
            if re.search(r'\b' + re.escape(kw) + r'\b', text):
                # Extra check: skip 'free' if it appears in casual context
                if kw == 'free' and not re.search(r'free\s+(entry|prize|gift|offer|win|cash|money|iphone|phone|ticket|trip|reward|voucher|coupon|trial|sample|credit|ringtone|tone|msg|txt|text|call|access|membership)', text):
                    continue
                return True
    return False


def clean_text(text: str) -> str:
    """Lowercase, remove punctuation, remove stopwords, lemmatize."""
    text = text.lower()
    text = text.translate(str.maketrans('', '', string.punctuation))
    tokens = text.split()
    tokens = [LEMMATIZER.lemmatize(w) for w in tokens if w not in STOP_WORDS]
    return ' '.join(tokens)


def extract_features(text: str) -> str:
    """Extract spam-indicator meta-features from raw text."""
    features = []
    caps_count = len(re.findall(r'\b[A-Z]{2,}\b', text))
    if caps_count > 0:
        features.append('__HAS_CAPS__')
    if caps_count > 2:
        features.append('__MANY_CAPS__')

    excl_count = text.count('!')
    if excl_count > 0:
        features.append('__HAS_EXCLAIM__')
    if excl_count > 2:
        features.append('__MANY_EXCLAIM__')

    if re.search(r'https?://|www\.|\.com|\.net|\.org|bit\.ly|tinyurl', text, re.IGNORECASE):
        features.append('__HAS_URL__')
    if re.search(r'\b\d{10,}\b|\b\d{3}[-.\s]\d{3}[-.\s]\d{4}\b|call\s+\d+', text, re.IGNORECASE):
        features.append('__HAS_PHONE__')
    if re.search(r'[$\u00a3\u20ac\u20b9]\s*\d+|\d+\s*(dollar|pound|euro|cash|prize|reward)', text, re.IGNORECASE):
        features.append('__HAS_MONEY__')

    text_lower = text.lower()
    # Use word-boundary matching for single words, substring for phrases
    if _match_keywords(text_lower, URGENCY_WORDS):
        features.append('__URGENCY__')
    if _match_keywords(text_lower, PROMO_WORDS):
        features.append('__PROMO__')
    if any(p in text_lower for p in PHISHING_WORDS):
        features.append('__PHISHING__')
    if any(p in text_lower for p in SCAM_WORDS):
        features.append('__SCAM__')

    return ' '.join(features)


def classify_threat(text: str, prediction: int) -> dict:
    """Classify the type of threat based on content patterns."""
    if prediction == 0:
        return {
            'threat_type': 'safe',
            'threat_label': 'Safe Message',
            'description': 'No significant spam indicators found. This message appears safe.',
            'indicators': [],
        }

    text_lower = text.lower()
    indicators = []

    if re.search(r'https?://|www\.|\.com|bit\.ly', text, re.IGNORECASE):
        indicators.append('Contains URL/link')
    if re.search(r'\b\d{10,}\b|call\s+\d+', text, re.IGNORECASE):
        indicators.append('Contains phone number')
    if re.search(r'[$\u00a3\u20ac]\s*\d+|\d+\s*(dollar|cash|prize)', text, re.IGNORECASE):
        indicators.append('Mentions money/currency')
    if len(re.findall(r'\b[A-Z]{2,}\b', text)) > 2:
        indicators.append('Excessive capitalization')
    if text.count('!') > 2:
        indicators.append('Excessive exclamation marks')
    if _match_keywords(text_lower, URGENCY_WORDS):
        indicators.append('Urgency language detected')
    if _match_keywords(text_lower, PROMO_WORDS):
        indicators.append('Promotional keywords detected')

    has_phishing = any(p in text_lower for p in PHISHING_WORDS)
    has_scam = any(p in text_lower for p in SCAM_WORDS)
    has_url = bool(re.search(r'https?://|www\.|bit\.ly', text, re.IGNORECASE))
    has_money = bool(re.search(r'[$\u00a3\u20ac]\s*\d+', text, re.IGNORECASE))
    has_urgency = _match_keywords(text_lower, URGENCY_WORDS)
    has_promo = _match_keywords(text_lower, PROMO_WORDS)

    if has_phishing or (has_url and has_urgency):
        indicators.append('Phishing pattern detected')
        return {'threat_type': 'phishing', 'threat_label': 'Phishing Attempt',
                'description': 'This message shows signs of a phishing attack.', 'indicators': list(set(indicators))}
    elif has_scam or (has_money and has_urgency):
        indicators.append('Fraud/scam pattern detected')
        return {'threat_type': 'fraud', 'threat_label': 'Fraud / Scam',
                'description': 'This message contains characteristics of a scam.', 'indicators': list(set(indicators))}
    elif has_promo:
        return {'threat_type': 'promo', 'threat_label': 'Promotional Spam',
                'description': 'This message appears to be unsolicited promotional content.', 'indicators': list(set(indicators))}
    else:
        return {'threat_type': 'spam', 'threat_label': 'General Spam',
                'description': 'This message contains markers typical of spam.', 'indicators': list(set(indicators)) or ['Generic spam pattern']}


def preprocess_for_prediction(text: str, vectorizer):
    """Full pipeline: extract features -> clean -> vectorize."""
    features = extract_features(text)
    cleaned = clean_text(text) + ' ' + features
    return vectorizer.transform([cleaned])
