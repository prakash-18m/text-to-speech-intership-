# train_text_quality_model.py
from textblob import TextBlob
from sklearn.linear_model import LinearRegression
import numpy as np
import joblib

# -----------------------------
# 1. Small training dataset
#    (You can modify / extend these examples)
# -----------------------------
training_samples = [
    ("This is a clear and pleasant sentence.", 4.5),
    ("The audio is a bit noisy and hard to understand.", 2.0),
    ("Everything sounds okay, not too good, not too bad.", 3.0),
    ("Excellent quality, very clear speech and natural tone.", 5.0),
    ("There is distortion and background noise.", 1.5),
    ("Good clarity but a little fast.", 3.8),
    ("Very bad, almost nothing is understandable.", 1.0),
    ("Quite smooth and natural sounding speech.", 4.2),
    ("Average quality, could be better.", 2.8),
    ("Nice and comfortable to listen to for a long time.", 4.7),
]

# -----------------------------
# 2. Feature extraction from text
#    Features = [length, |polarity|]
# -----------------------------
X = []
y = []

for text, score in training_samples:
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    length = len(text)

    X.append([length, abs(polarity)])
    y.append(score)

X = np.array(X)
y = np.array(y)

# -----------------------------
# 3. Train regression model
# -----------------------------
model = LinearRegression()
model.fit(X, y)

print("Model trained!")
print("Example coeffs:", model.coef_, "intercept:", model.intercept_)

# -----------------------------
# 4. Save model to web_app/models
# -----------------------------
save_path = "web_app/models/text_quality_model.pkl"

import os
os.makedirs(os.path.dirname(save_path), exist_ok=True)
joblib.dump(model, save_path)

print(f"Model saved to: {save_path}")
