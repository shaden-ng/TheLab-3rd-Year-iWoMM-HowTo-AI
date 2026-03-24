import threading
import sounddevice as sd
import numpy as np
import librosa
import joblib
import time
from fastapi import FastAPI

app = FastAPI()

model = joblib.load("model/simple_model_better.pkl")
COOLDOWN = 2.0
THRESHOLD = 0.65
last_processed = 0
PROCESS_INTERVAL = 0.3

wakeword_detected = False
last_trigger_time = 0
listening = True
stream: sd.InputStream | None = None
listener_running = False
audio_buffer = np.array([], dtype=np.float32)


def extract_features(audio):
    mfcc = librosa.feature.mfcc(y=audio, sr=16000, n_mfcc=13)
    delta = librosa.feature.delta(mfcc)
    delta2 = librosa.feature.delta(mfcc, order=2)
    return np.concatenate([
        np.mean(mfcc, axis=1), np.std(mfcc, axis=1),
        np.mean(delta, axis=1), np.std(delta, axis=1),
        np.mean(delta2, axis=1), np.std(delta2, axis=1),
    ])


def callback(indata, frames, time_info, status):
    global wakeword_detected, last_trigger_time, audio_buffer, listening, last_processed

    # 🔹 get audio once
    audio = indata[:, 0]
    audio = audio / (np.max(np.abs(audio)) + 1e-6)

    # 🔹 ALWAYS update buffer
    audio_buffer = np.concatenate((audio_buffer, audio))

    if len(audio_buffer) > 24000:
        audio_buffer = audio_buffer[-24000:]

    # 🔹 pause detection only (not buffer)
    if not listening:
        return

    now = time.time()
    if now - last_processed < PROCESS_INTERVAL:
        return
    last_processed = now

    if len(audio_buffer) < 16000:
        return

    energy = np.mean(np.abs(audio))
    if energy < 0.01:
        return

    features = extract_features(audio_buffer)
    features = features.reshape(1, -1)

    prediction = model.predict(features)[0]
    confidence = model.predict_proba(features)[0][1]

    print(f"Confidence: {confidence:.2f} | energy={energy:.3f}", flush=True)

    current_time = time.time()
    if prediction == 1 and confidence > THRESHOLD:
        if current_time - last_trigger_time > COOLDOWN:
            print("🔥 WAKE WORD DETECTED: Hey HowTo", flush=True)

            wakeword_detected = True
            audio_buffer = np.array([], dtype=np.float32)
            listening = False
            last_trigger_time = current_time

            def auto_resume():
                global listening
                time.sleep(1.5)
                listening = True
                print("🔄 Auto resumed", flush=True)

            threading.Thread(target=auto_resume, daemon=True).start()

def start_stream():
    global stream
    stream = sd.InputStream(
        device=0,
        callback=callback,
        channels=1,
        samplerate=16000,
        blocksize=1024
    )
    stream.start()


@app.get("/wakeword")
def get_wakeword():
    global wakeword_detected
    if wakeword_detected:
        wakeword_detected = False
        return {"detected": True}
    return {"detected": False}

@app.get("/trigger")
def trigger():
    global wakeword_detected
    wakeword_detected = True
    return {"status": "triggered"}

@app.on_event("startup")
def start_listener():
    global listener_running
    if not listener_running:
        listener_running = True
        def run():
            start_stream()
            print("Listening for 'Hey HowTo'...")
            while True:
                time.sleep(0.1)
        threading.Thread(target=run, daemon=True).start()

@app.post("/resume-listening")
def resume_listening():
    global listening, audio_buffer

    audio_buffer = np.array([], dtype=np.float32)
    listening = True

    print("✅ Resumed listening", flush=True)
    return {"status": "back to listening"}