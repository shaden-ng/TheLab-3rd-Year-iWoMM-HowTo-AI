import sounddevice as sd
import numpy as np
import librosa
import joblib
import time

# Load trained model
model = joblib.load("model/simple_model_better.pkl")

# Global state
audio_buffer = np.array([], dtype=np.float32)
last_trigger_time = 0

COOLDOWN = 2.0  # seconds
THRESHOLD = 0.85  # adjust if needed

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

def callback(indata, frames, time_info, status):
    global audio_buffer, last_trigger_time

    # Get mono audio
    audio = indata[:, 0]

    # Normalize audio (important)
    audio = audio / (np.max(np.abs(audio)) + 1e-6)

    # Append to buffer
    audio_buffer = np.concatenate((audio_buffer, audio))

    # Keep last ~1.5 seconds (16000 * 1.5 = 24000 samples)
    if len(audio_buffer) > 24000:
        audio_buffer = audio_buffer[-24000:]

    # Wait until enough audio collected
    if len(audio_buffer) < 16000:
        return

    # Extract features from buffer
    features = extract_features(audio_buffer)
    features = features.reshape(1, -1)

    # Energy of the signal (for silence detection)
    energy = np.mean(np.abs(audio_buffer))

    if energy < 0.01:
        return  # ignore silence completely

    prediction = model.predict(features)[0]
    confidence = model.predict_proba(features)[0][1]

    print(f"Confidence: {confidence:.2f} | energy={energy:.3f}", flush=True)

    current_time = time.time()

    if prediction == 1 and confidence > THRESHOLD:
        if current_time - last_trigger_time > COOLDOWN:
            print("🔥 WAKE WORD DETECTED: Hey HowTo", flush=True)
            last_trigger_time = current_time

with sd.InputStream(
    callback=callback,
    channels=1,
    samplerate=16000,
    blocksize=1024  # smaller = smoother updates
):
    print("Listening for 'Hey HowTo'...")
    while True:
        time.sleep(0.1)