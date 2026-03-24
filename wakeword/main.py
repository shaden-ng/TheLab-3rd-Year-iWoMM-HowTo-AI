import threading
import sounddevice as sd
import numpy as np
import librosa
import joblib
import time
from fastapi import FastAPI

app = FastAPI()

# model
model = joblib.load("model/simple_model_better.pkl")

# config
COOLDOWN = 2.0
THRESHOLD = 0.8
PROCESS_INTERVAL = 0.1
SMOOTHING_WINDOW = 8

# state
last_processed = 0
last_trigger_time = 0
wakeword_detected = False
listening = True
listener_running = False

stream: sd.InputStream | None = None
audio_buffer = np.array([], dtype=np.float32)
recent_confidences = []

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
    global audio_buffer, listening, last_processed
    global wakeword_detected, last_trigger_time, recent_confidences

    # normalize audio
    audio = indata[:, 0]
    audio = audio / (np.max(np.abs(audio)) + 1e-6)

    # always update buffer
    audio_buffer = np.concatenate((audio_buffer, audio))

    if len(audio_buffer) > 24000:
        audio_buffer = audio_buffer[-24000:]

    # if paused, keep buffering
    if not listening:
        return

    # throttle processing
    now = time.time()
    if now - last_processed < PROCESS_INTERVAL:
        return
    last_processed = now

    if len(audio_buffer) < 16000:
        return

    # energy filter
    energy = np.mean(np.abs(audio))
    if energy < 0.01:
        return

    # extract features
    features = extract_features(audio_buffer)
    features = features.reshape(1, -1)

    prediction = model.predict(features)[0]
    confidence = model.predict_proba(features)[0][1]

    # smoothing
    recent_confidences.append(confidence)
    if len(recent_confidences) > SMOOTHING_WINDOW:
        recent_confidences.pop(0)

    avg_conf = sum(recent_confidences) / len(recent_confidences)

    print(f"Conf: {confidence:.2f} | Avg: {avg_conf:.2f} | Energy: {energy:.3f}", flush=True)

    current_time = time.time()

    # detection logic
    if avg_conf > THRESHOLD and prediction == 1:
        if current_time - last_trigger_time > COOLDOWN:
            print("WAKE WORD DETECTED: Hey HowTo", flush=True)

            wakeword_detected = True
            audio_buffer = audio_buffer[-8000:]  # keep context
            listening = False
            last_trigger_time = current_time

            # 🔁 Auto resume
            def auto_resume():
                global listening
                time.sleep(1.5)
                listening = True
                print("🔄 Auto resumed listening", flush=True)

            threading.Thread(target=auto_resume, daemon=True).start()


# =========================
# 🎧 Start audio stream
# =========================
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


#api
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


@app.post("/resume-listening")
def resume_listening():
    global listening, audio_buffer
    audio_buffer = np.array([], dtype=np.float32)
    listening = True
    print("Resumed listening manually", flush=True)
    return {"status": "back to listening"}


#start
@app.on_event("startup")
def start_listener():
    global listener_running

    if not listener_running:
        listener_running = True

        def run():
            start_stream()
            print("listening for 'Hey HowTo'...", flush=True)
            while True:
                time.sleep(0.1)

        threading.Thread(target=run, daemon=True).start()