# wakeword/listener.py
from openwakeword import Model
import sounddevice as sd
import numpy as np

model = Model()  # default pretrained models

def callback(indata, frames, time, status):
    audio = indata.flatten()
    prediction = model.predict(audio)

    for key, score in prediction.items():
        if score > 0.5:
            print(f"🔥 Detected: {key} ({score:.2f})")

with sd.InputStream(callback=callback, channels=1, samplerate=16000):
    print("Listening...")
    while True:
        pass