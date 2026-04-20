import argostranslate.package
import argostranslate.translate
from deep_translator import GoogleTranslator

INPUT = "v3_structured.txt"
OUTPUT = "translation.txt"

# Argos install (à faire une fois)
# argostranslate.package.install_from_path("en_fr.argosmodel")

def translate_line(text):
    try:
        return argostranslate.translate.translate(text, "en", "fr")
    except:
        try:
            return GoogleTranslator(source='auto', target='fr').translate(text)
        except:
            return text


with open(INPUT, encoding="utf-8") as f:
    lines = f.readlines()

out = []

for l in lines:
    if l.startswith("===") or l.strip() == "":
        out.append(l)
    else:
        out.append(translate_line(l) + "\n")

with open(OUTPUT, "w", encoding="utf-8") as f:
    f.writelines(out)

print("✔ translation.txt")