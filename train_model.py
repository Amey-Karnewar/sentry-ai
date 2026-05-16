"""
===========================================================================
  train_model.py — Full ML Training Pipeline
===========================================================================
  Trains and compares 4 models (Naive Bayes, Logistic Regression,
  Random Forest, SVM), generates visualizations, and saves the best model.
===========================================================================
"""

import os
import json
import pickle
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for saving plots
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, classification_report, confusion_matrix
)

from utils import clean_text, extract_features

warnings.filterwarnings('ignore')

# ---------------------------------------------------------------------------
#  Configuration
# ---------------------------------------------------------------------------
DATASET_PATH = os.path.join('dataset', 'spam.csv')
MODELS_DIR = 'models'
VIZ_DIR = os.path.join('static', 'images', 'visualizations')

os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(VIZ_DIR, exist_ok=True)

# Set plot style
plt.style.use('dark_background')
sns.set_palette('Set2')
COLORS = {'spam': '#ff4b6e', 'ham': '#00f2a9', 'accent': '#4facfe'}


# ===========================================================================
#  1. Load & Explore Dataset
# ===========================================================================
print("=" * 60)
print("  SPAM DETECTION MODEL — TRAINING PIPELINE")
print("=" * 60)

df = pd.read_csv(DATASET_PATH, encoding='latin-1')

# Keep only needed columns (the CSV has extra unnamed columns)
df = df[['v1', 'v2']]
df.columns = ['label', 'message']

print(f"\n📊 Dataset shape: {df.shape}")
print(f"📊 Class distribution:\n{df['label'].value_counts()}")
print(f"📊 Null values: {df.isnull().sum().sum()}")

# Encode labels: ham=0, spam=1
df['label_encoded'] = df['label'].map({'ham': 0, 'spam': 1})


# ===========================================================================
#  2. Preprocess Text
# ===========================================================================
print("\n🔄 Preprocessing text...")
df['features'] = df['message'].apply(extract_features)
df['message_clean'] = df['message'].apply(clean_text)
df['combined'] = df['message_clean'] + ' ' + df['features']

# Add message length features for EDA
df['msg_length'] = df['message'].apply(len)
df['word_count'] = df['message'].apply(lambda x: len(x.split()))

print("✅ Preprocessing complete.")


# ===========================================================================
#  3. Feature Extraction — TF-IDF
# ===========================================================================
print("\n🔄 Vectorizing with TF-IDF...")

vectorizer = TfidfVectorizer(
    max_features=8000,
    ngram_range=(1, 3),
    sublinear_tf=True,
)

X = vectorizer.fit_transform(df['combined'])
y = df['label_encoded']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"✅ Train set: {X_train.shape[0]} samples")
print(f"✅ Test set:  {X_test.shape[0]} samples")


# ===========================================================================
#  4. Train & Compare Models
# ===========================================================================
print("\n" + "=" * 60)
print("  TRAINING MODELS")
print("=" * 60)

models = {
    'Naive Bayes': MultinomialNB(alpha=0.1),
    'Logistic Regression': LogisticRegression(C=10, max_iter=1000, class_weight={0: 1, 1: 3}),
    'Random Forest': RandomForestClassifier(n_estimators=200, class_weight='balanced', random_state=42, n_jobs=-1),
    'SVM': SVC(kernel='linear', C=1.0, class_weight='balanced', probability=True, random_state=42),
}

results = {}

for name, model in models.items():
    print(f"\n🤖 Training {name}...")
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred)

    results[name] = {
        'accuracy': round(acc, 4),
        'precision': round(prec, 4),
        'recall': round(rec, 4),
        'f1_score': round(f1, 4),
        'confusion_matrix': cm.tolist(),
        'model': model,
    }

    print(f"   Accuracy:  {acc:.4f}")
    print(f"   Precision: {prec:.4f}")
    print(f"   Recall:    {rec:.4f}")
    print(f"   F1-score:  {f1:.4f}")
    print(f"\n{classification_report(y_test, y_pred, target_names=['Ham', 'Spam'])}")


# ===========================================================================
#  5. Select Best Model
# ===========================================================================
best_name = max(results, key=lambda k: results[k]['f1_score'])
best_model = results[best_name]['model']

print("\n" + "=" * 60)
print(f"  🏆 BEST MODEL: {best_name}")
print(f"     F1-score: {results[best_name]['f1_score']}")
print("=" * 60)


# ===========================================================================
#  6. Generate Visualizations
# ===========================================================================
print("\n📊 Generating visualizations...")

# --- 6a. Spam vs Ham Distribution ---
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.patch.set_facecolor('#0a0c10')

counts = df['label'].value_counts()
colors_bar = [COLORS['ham'], COLORS['spam']]
axes[0].bar(counts.index, counts.values, color=colors_bar, edgecolor='white', linewidth=0.5, width=0.5)
axes[0].set_title('Message Distribution', fontsize=14, fontweight='bold', color='white', pad=15)
axes[0].set_ylabel('Count', color='white')
for i, (idx, val) in enumerate(zip(counts.index, counts.values)):
    axes[0].text(i, val + 50, str(val), ha='center', fontweight='bold', color='white', fontsize=12)
axes[0].set_facecolor('#0f1117')
axes[0].tick_params(colors='white')
axes[0].spines['bottom'].set_color('#333')
axes[0].spines['left'].set_color('#333')
axes[0].spines['top'].set_visible(False)
axes[0].spines['right'].set_visible(False)

axes[1].pie(counts.values, labels=counts.index, autopct='%1.1f%%', colors=colors_bar,
            textprops={'color': 'white', 'fontsize': 12}, startangle=90,
            wedgeprops={'edgecolor': '#0a0c10', 'linewidth': 2})
axes[1].set_title('Spam vs Ham Ratio', fontsize=14, fontweight='bold', color='white', pad=15)
axes[1].set_facecolor('#0a0c10')

plt.tight_layout()
plt.savefig(os.path.join(VIZ_DIR, 'spam_ham_distribution.png'), dpi=150, bbox_inches='tight',
            facecolor='#0a0c10', edgecolor='none')
plt.close()
print("   ✅ spam_ham_distribution.png")

# --- 6b. Word Clouds ---
for label, label_name, color in [('spam', 'Spam', '#ff4b6e'), ('ham', 'Ham', '#00f2a9')]:
    text = ' '.join(df[df['label'] == label]['message_clean'])
    wc = WordCloud(
        width=800, height=400,
        background_color='#0a0c10',
        colormap='coolwarm' if label == 'spam' else 'winter',
        max_words=150,
        contour_width=1,
        contour_color=color,
    ).generate(text)

    fig, ax = plt.subplots(figsize=(10, 5))
    fig.patch.set_facecolor('#0a0c10')
    ax.imshow(wc, interpolation='bilinear')
    ax.set_title(f'{label_name} Messages — Word Cloud', fontsize=14, fontweight='bold', color='white', pad=15)
    ax.axis('off')
    plt.savefig(os.path.join(VIZ_DIR, f'word_cloud_{label}.png'), dpi=150, bbox_inches='tight',
                facecolor='#0a0c10', edgecolor='none')
    plt.close()
    print(f"   ✅ word_cloud_{label}.png")

# --- 6c. Model Comparison Bar Chart ---
model_names = list(results.keys())
metrics_names = ['accuracy', 'precision', 'recall', 'f1_score']
x = np.arange(len(model_names))
width = 0.18
metric_colors = ['#4facfe', '#00f2a9', '#f9ca24', '#ff4b6e']

fig, ax = plt.subplots(figsize=(14, 6))
fig.patch.set_facecolor('#0a0c10')
ax.set_facecolor('#0f1117')

for i, metric in enumerate(metrics_names):
    values = [results[m][metric] for m in model_names]
    bars = ax.bar(x + i * width, values, width, label=metric.replace('_', ' ').title(), color=metric_colors[i],
                  edgecolor='white', linewidth=0.3)
    for bar, val in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2., bar.get_height() + 0.008,
                f'{val:.2f}', ha='center', va='bottom', fontsize=8, color='white')

ax.set_xlabel('Model', color='white', fontsize=12)
ax.set_ylabel('Score', color='white', fontsize=12)
ax.set_title('Model Performance Comparison', fontsize=14, fontweight='bold', color='white', pad=15)
ax.set_xticks(x + width * 1.5)
ax.set_xticklabels(model_names, fontsize=10, color='white')
ax.set_ylim(0, 1.12)
ax.legend(loc='upper right', framealpha=0.3)
ax.tick_params(colors='white')
ax.spines['bottom'].set_color('#333')
ax.spines['left'].set_color('#333')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

plt.tight_layout()
plt.savefig(os.path.join(VIZ_DIR, 'model_comparison.png'), dpi=150, bbox_inches='tight',
            facecolor='#0a0c10', edgecolor='none')
plt.close()
print("   ✅ model_comparison.png")

# --- 6d. Confusion Matrices Grid ---
fig, axes = plt.subplots(2, 2, figsize=(12, 10))
fig.patch.set_facecolor('#0a0c10')
fig.suptitle('Confusion Matrices', fontsize=16, fontweight='bold', color='white', y=0.98)

for idx, name in enumerate(model_names):
    ax = axes[idx // 2][idx % 2]
    cm = np.array(results[name]['confusion_matrix'])
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax,
                xticklabels=['Ham', 'Spam'], yticklabels=['Ham', 'Spam'],
                annot_kws={'size': 14, 'fontweight': 'bold'},
                linewidths=1, linecolor='#0a0c10')
    ax.set_title(name, fontsize=12, fontweight='bold', color='white', pad=10)
    ax.set_ylabel('Actual', color='white')
    ax.set_xlabel('Predicted', color='white')
    ax.tick_params(colors='white')
    ax.set_facecolor('#0f1117')

plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.savefig(os.path.join(VIZ_DIR, 'confusion_matrices.png'), dpi=150, bbox_inches='tight',
            facecolor='#0a0c10', edgecolor='none')
plt.close()
print("   ✅ confusion_matrices.png")

# --- 6e. Feature Importance (from Logistic Regression) ---
lr_model = results['Logistic Regression']['model']
feature_names = vectorizer.get_feature_names_out()
coefs = lr_model.coef_[0]

top_spam_idx = np.argsort(coefs)[-20:]
top_ham_idx = np.argsort(coefs)[:20]

fig, axes = plt.subplots(1, 2, figsize=(16, 8))
fig.patch.set_facecolor('#0a0c10')

# Top spam features
axes[0].barh(range(20), coefs[top_spam_idx], color=COLORS['spam'], edgecolor='white', linewidth=0.3)
axes[0].set_yticks(range(20))
axes[0].set_yticklabels(feature_names[top_spam_idx], fontsize=9, color='white')
axes[0].set_title('Top 20 Spam Indicators', fontsize=13, fontweight='bold', color='white', pad=10)
axes[0].set_facecolor('#0f1117')
axes[0].tick_params(colors='white')
axes[0].spines['bottom'].set_color('#333')
axes[0].spines['left'].set_color('#333')
axes[0].spines['top'].set_visible(False)
axes[0].spines['right'].set_visible(False)

# Top ham features
axes[1].barh(range(20), coefs[top_ham_idx], color=COLORS['ham'], edgecolor='white', linewidth=0.3)
axes[1].set_yticks(range(20))
axes[1].set_yticklabels(feature_names[top_ham_idx], fontsize=9, color='white')
axes[1].set_title('Top 20 Ham (Safe) Indicators', fontsize=13, fontweight='bold', color='white', pad=10)
axes[1].set_facecolor('#0f1117')
axes[1].tick_params(colors='white')
axes[1].spines['bottom'].set_color('#333')
axes[1].spines['left'].set_color('#333')
axes[1].spines['top'].set_visible(False)
axes[1].spines['right'].set_visible(False)

plt.tight_layout()
plt.savefig(os.path.join(VIZ_DIR, 'feature_importance.png'), dpi=150, bbox_inches='tight',
            facecolor='#0a0c10', edgecolor='none')
plt.close()
print("   ✅ feature_importance.png")

# --- 6f. Message Length Distribution ---
fig, ax = plt.subplots(figsize=(12, 5))
fig.patch.set_facecolor('#0a0c10')
ax.set_facecolor('#0f1117')

for label, color, name in [('ham', COLORS['ham'], 'Ham'), ('spam', COLORS['spam'], 'Spam')]:
    subset = df[df['label'] == label]['msg_length']
    ax.hist(subset, bins=50, alpha=0.7, color=color, label=name, edgecolor='white', linewidth=0.3)

ax.set_title('Message Length Distribution', fontsize=14, fontweight='bold', color='white', pad=15)
ax.set_xlabel('Message Length (characters)', color='white')
ax.set_ylabel('Frequency', color='white')
ax.legend(framealpha=0.3)
ax.tick_params(colors='white')
ax.spines['bottom'].set_color('#333')
ax.spines['left'].set_color('#333')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

plt.tight_layout()
plt.savefig(os.path.join(VIZ_DIR, 'message_length_distribution.png'), dpi=150, bbox_inches='tight',
            facecolor='#0a0c10', edgecolor='none')
plt.close()
print("   ✅ message_length_distribution.png")


# ===========================================================================
#  7. Save Artifacts
# ===========================================================================
print("\n💾 Saving model artifacts...")

pickle.dump(best_model, open(os.path.join(MODELS_DIR, 'best_model.pkl'), 'wb'))
pickle.dump(vectorizer, open(os.path.join(MODELS_DIR, 'vectorizer.pkl'), 'wb'))

# Save metrics (without model objects)
metrics_export = {}
for name, data in results.items():
    metrics_export[name] = {k: v for k, v in data.items() if k != 'model'}

metrics_export['best_model'] = best_name

with open(os.path.join(MODELS_DIR, 'model_comparison.json'), 'w') as f:
    json.dump(metrics_export, f, indent=2)

print(f"   ✅ models/best_model.pkl  ({best_name})")
print(f"   ✅ models/vectorizer.pkl")
print(f"   ✅ models/model_comparison.json")


# ===========================================================================
#  8. Sanity Check
# ===========================================================================
print("\n" + "=" * 60)
print("  SANITY CHECK — Test Predictions")
print("=" * 60)

test_msgs = [
    "Congratulations! You won a free iPhone. Click here now!",
    "WINNER!! You have been selected for a 1000 cash prize. Call 09061701461",
    "Free entry in 2 a wkly comp to win FA Cup final tkts",
    "URGENT: Verify your account immediately at http://bit.ly/fake",
    "You have inherited $5,000,000 from a beneficiary. Wire transfer required.",
    "Hey, are you coming to the party tonight?",
    "Ok I will meet you at 5pm",
    "Can you pick up some groceries on the way home?",
]

for msg in test_msgs:
    feat = extract_features(msg)
    cleaned = clean_text(msg) + ' ' + feat
    vec = vectorizer.transform([cleaned])
    pred = best_model.predict(vec)[0]
    try:
        proba = best_model.predict_proba(vec)[0]
        conf = max(proba) * 100
    except Exception:
        conf = 95.0
    label = 'SPAM' if pred == 1 else 'HAM'
    print(f"  [{label}] ({conf:.1f}%) {msg[:65]}")

print("\n" + "=" * 60)
print("  ✅ TRAINING PIPELINE COMPLETE")
print("=" * 60)
