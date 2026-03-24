import os
import librosa
import numpy as np
import soundfile as sf

input_dir = "samples/positive"
output_dir = "samples/positive_trimmed"

os.makedirs(output_dir, exist_ok=True)

TARGET_LEN = 16000  # 1 second

def trim_center(audio, sr=16000, target_len=16000):
    if len(audio) > target_len:
        start = (len(audio) - target_len) // 2
        return audio[start:start + target_len]
    else:
        pad = target_len - len(audio)
        return np.pad(audio, (pad // 2, pad - pad // 2))

for file in os.listdir(input_dir):
    if file.endswith(".wav"):
        path = os.path.join(input_dir, file)
        audio, sr = librosa.load(path, sr=16000)

        # Find loudest part (where speech is)
        energy = np.abs(audio)
        peak = np.argmax(energy)

        start = max(0, peak - TARGET_LEN // 2)
        end = start + TARGET_LEN

        trimmed = audio[start:end]

        # Pad if too short
        if len(trimmed) < TARGET_LEN:
            trimmed = np.pad(trimmed, (0, TARGET_LEN - len(trimmed)))

        out_path = os.path.join(output_dir, file)
        sf.write(out_path, trimmed, sr)

print("Trimming done")