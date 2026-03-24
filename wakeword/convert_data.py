import os
from pydub import AudioSegment

BASE_PATH = "samples"

input_positive_folders = [
    # os.path.join(BASE_PATH, "positive_raw"),
    # os.path.join(BASE_PATH, "positive_raw_background")
    os.path.join(BASE_PATH, "positive_family_raw"),
]

# input_negative_folder = os.path.join(BASE_PATH, "negative_raw")

output_positive = os.path.join(BASE_PATH, "positive")
# output_negative = os.path.join(BASE_PATH, "negative")

os.makedirs(output_positive, exist_ok=True)
# os.makedirs(output_negative, exist_ok=True)

# Convert positives
for folder in input_positive_folders:
    if not os.path.exists(folder):
        print(f"⚠Folder not found: {folder}")
        continue

    for file in os.listdir(folder):
        if file.endswith(".m4a"):
            input_path = os.path.join(folder, file)
            output_path = os.path.join(output_positive, file.split('.')[0] + ".wav")

            audio = AudioSegment.from_file(input_path)
            audio = audio.set_frame_rate(16000).set_channels(1)
            audio.export(output_path, format="wav")

            print(f"Converted positive: {file}")

# # Convert negatives
# if os.path.exists(input_negative_folder):
#     for file in os.listdir(input_negative_folder):
#         if file.endswith((".m4a", ".mp3", ".wav")):
#             input_path = os.path.join(input_negative_folder, file)
#             output_path = os.path.join(output_negative, file.split('.')[0] + ".wav")
#
#             audio = AudioSegment.from_file(input_path)
#             audio = audio.set_frame_rate(16000).set_channels(1)
#             audio.export(output_path, format="wav")
#
#             print(f"Converted negative: {file}")
# else:
#     print(f" Negative folder not found: {input_negative_folder}")