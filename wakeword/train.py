import os
import numpy as np
import librosa
from sklearn.ensemble import RandomForestClassifier
import joblib

def extract_features(audio):
    mfcc = librosa.feature.mfcc(y=audio, sr=16000, n_mfcc=13)

    delta = librosa.feature.delta(mfcc)
    delta2 = librosa.feature.delta(mfcc, order=2)

    features = np.concatenate([
        np.mean(mfcc, axis=1),
        np.std(mfcc, axis=1),
        np.mean(delta, axis=1),
        np.std(delta, axis=1),
        np.mean(delta2, axis=1),
        np.std(delta2, axis=1),
    ])

    return features

X = []
y = []

# positives
pos_path = "samples/positive"
for file in os.listdir(pos_path):
    if file.endswith(".wav"):
        file_path = os.path.join(pos_path, file)

        audio, sr = librosa.load(file_path, sr=16000)  # 🔥 FIX HERE

        features = extract_features(audio)
        X.append(features)
        y.append(1)

# negatives
neg_path = "samples/negative"
for file in os.listdir(neg_path):
    if file.endswith(".wav"):
        file_path = os.path.join(neg_path, file)

        audio, sr = librosa.load(file_path, sr=16000)  # 🔥 FIX HERE

        features = extract_features(audio)
        X.append(features)
        y.append(0)

X = np.array(X)
y = np.array(y)

model = RandomForestClassifier()
model.fit(X, y)

os.makedirs("model", exist_ok=True)
joblib.dump(model, "model/simple_model_better.pkl")

print("Model trained and saved")