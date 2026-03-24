import os
import librosa
import numpy as np
import soundfile as sf

input_dir = "samples/positive_trimmed"
output_dir = "samples/positive_augmented"

os.makedirs(output_dir, exist_ok=True)

def augment(audio, sr):
    augmented = []

    # 1. Slight noise
    noise = np.random.randn(len(audio))
    augmented.append(audio + 0.003 * noise)

    # 2. Slight pitch shift
    augmented.append(librosa.effects.pitch_shift(audio, sr=sr, n_steps=1))
    augmented.append(librosa.effects.pitch_shift(audio, sr=sr, n_steps=-1))

    # 3. Slight speed change
    augmented.append(librosa.effects.time_stretch(audio, rate=0.95))
    augmented.append(librosa.effects.time_stretch(audio, rate=1.05))

    return augmented

for file in os.listdir(input_dir):
    if file.endswith(".wav"):
        path = os.path.join(input_dir, file)
        audio, sr = librosa.load(path, sr=16000)

        aug_list = augment(audio, sr)

        for i, aug in enumerate(aug_list):
            out_path = os.path.join(output_dir, f"{file[:-4]}_aug{i}.wav")
            sf.write(out_path, aug, sr)

print("✅ Augmentation complete!")