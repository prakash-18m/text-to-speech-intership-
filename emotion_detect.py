import librosa
import numpy as np
from tensorflow.keras.models import load_model

model = load_model("emotion_model.h5")

emotion_labels = ["Neutral", "Happy", "Sad", "Angry", "Fear", "Surprise"]

def detect_emotion(audio_path):
    audio, sr = librosa.load(audio_path, sr=22050)
    mfcc = np.mean(librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=40).T, axis=0)
    mfcc = mfcc.reshape(1, -1)
    prediction = model.predict(mfcc)
    return emotion_labels[np.argmax(prediction)]
