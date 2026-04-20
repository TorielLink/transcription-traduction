import re
from rapidfuzz import fuzz

WHISPER_FILE = "transcript.txt"
MAGNETO_FILE = "magneto.txt"

SIM_THRESHOLD = 65

SECTIONS = [
    "1. Social and Geographical Differences",
    "2. Education and University (AGH)",
    "3. Society, Culture, and Identity",
    "4. History and Collective Memory",
    "5. Geopolitics and Current Affairs",
    "6. Ecology and Environmental Issues"
]

QUESTION_WORDS = [
    "how", "why", "what", "do you", "would you", "in your opinion",
    "can you", "to what extent", "have you", "is it", "do you think"
]

# =========================
# UTILITAIRES
# =========================

def clean(text):
    return re.sub(r"\s+", " ", text.lower().strip())


def is_question(text):
    t = text.lower()
    return "?" in text or any(q in t for q in QUESTION_WORDS)


# =========================
# LOAD WHISPER
# =========================

def load_whisper():
    segments = []
    with open(WHISPER_FILE, encoding="utf-8") as f:
        for line in f:
            if "]" in line:
                ts, text = line.split("]", 1)
                segments.append({
                    "ts": ts + "]",
                    "text": text.strip()
                })
    return segments


# =========================
# LOAD MAGNETO (TON FORMAT)
# =========================

def load_magneto():
    data = []

    with open(MAGNETO_FILE, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            # Format : Orateur 1 00:00:00 TEXT
            if line.startswith("Orateur"):
                parts = line.split(" ", 3)

                speaker = parts[0] + " " + parts[1]  # Orateur 1
                timestamp = parts[2] if len(parts) > 2 else ""
                text = parts[3] if len(parts) > 3 else ""

                data.append({
                    "speaker_raw": speaker,
                    "ts": timestamp,
                    "text": text
                })
            else:
                data.append({
                    "speaker_raw": "UNKNOWN",
                    "ts": "",
                    "text": line
                })

    return data


# =========================
# FUSION WHISPER + MAGNETO
# =========================

def fuse(whisper, magneto):
    fused = []
    mag_idx = 0

    for w in whisper:
        best_score = 0
        best_match = ""
        best_j = mag_idx

        for j in range(mag_idx, min(mag_idx + 15, len(magneto))):
            m = magneto[j]["text"]
            score = fuzz.ratio(clean(w["text"]), clean(m))

            if score > best_score:
                best_score = score
                best_match = m
                best_j = j

        if best_score > SIM_THRESHOLD and len(best_match) > len(w["text"]) * 0.8:
            final = best_match
            mag_idx = best_j + 1
        else:
            final = w["text"]

        fused.append({
            "ts": w["ts"],
            "text": final
        })

    return fused


# =========================
# SPEAKER ASSIGNMENT (ROBUSTE)
# =========================

def assign_speakers(fused, magneto):
    dialogue = []

    for i, seg in enumerate(fused):

        speaker = "UNKNOWN"

        if i < len(magneto):
            raw = magneto[i]["speaker_raw"]

            if "Orateur 1" in raw:
                speaker = "INTERVIEWER"
            elif "Orateur 2" in raw:
                speaker = "INTERVIEWEE"

        # fallback heuristique si désynchro
        if speaker == "UNKNOWN":
            if is_question(seg["text"]):
                speaker = "INTERVIEWER"
            else:
                speaker = "INTERVIEWEE"

        dialogue.append({
            "ts": seg["ts"],
            "speaker": speaker,
            "text": seg["text"]
        })

    return dialogue


# =========================
# STRUCTURATION PAR SECTIONS
# =========================

def structure(dialogue):
    output = []
    sec = 0
    qcount = 0

    for d in dialogue:

        if d["speaker"] == "INTERVIEWER":
            qcount += 1

            if qcount % 3 == 1 and sec < len(SECTIONS):
                output.append(f"\n=== {SECTIONS[sec]} ===\n")
                sec += 1

        output.append(f"{d['ts']} {d['speaker']}: {d['text']}")

    return output


# =========================
# MAIN
# =========================

def main():
    print("Loading Whisper...")
    whisper = load_whisper()

    print("Loading Magneto...")
    magneto = load_magneto()

    print("Fusing...")
    fused = fuse(whisper, magneto)

    print("Assigning speakers...")
    dialogue = assign_speakers(fused, magneto)

    print("Structuring...")
    structured = structure(dialogue)

    with open("v3_dialogue.txt", "w", encoding="utf-8") as f:
        for d in dialogue:
            f.write(f"{d['ts']} {d['speaker']}: {d['text']}\n")

    with open("v3_structured.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(structured))

    print("✔ v3_dialogue.txt")
    print("✔ v3_structured.txt")


if __name__ == "__main__":
    main()