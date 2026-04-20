import whisper

AUDIO_FILE = "interviewAneta.m4a"
MODEL = "large"

model = whisper.load_model(MODEL)

print("Transcribing...")
result = model.transcribe(AUDIO_FILE)

# transcript horodaté
with open("transcript.txt", "w", encoding="utf-8") as f:
    for seg in result["segments"]:
        f.write(f"[{seg['start']:.2f} - {seg['end']:.2f}] {seg['text']}\n")

# traduction Whisper (backup)
print("Generating Whisper translation...")
translated = model.transcribe(AUDIO_FILE, task="translate")

with open("whisper_translation.txt", "w", encoding="utf-8") as f:
    for seg in translated["segments"]:
        f.write(seg["text"] + "\n")

print("✔ transcript.txt + whisper_translation.txt")