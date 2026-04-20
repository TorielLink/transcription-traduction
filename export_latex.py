INPUT = "v3_structured.txt"
OUTPUT = "interview.tex"

def escape_latex(text):
    replacements = {
        "&": "\\&",
        "%": "\\%",
        "$": "\\$",
        "#": "\\#",
        "_": "\\_",
        "{": "\\{",
        "}": "\\}",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text


with open(INPUT, encoding="utf-8") as f:
    lines = f.readlines()

latex = []

latex.append(r"\documentclass{article}")
latex.append(r"\usepackage[utf8]{inputenc}")
latex.append(r"\begin{document}")

for line in lines:
    line = escape_latex(line.strip())

    if line.startswith("==="):
        title = line.replace("=", "").strip()
        latex.append(f"\\section*{{{title}}}")
    elif "INTERVIEWER:" in line:
        latex.append(f"\\textbf{{Interviewer:}} {line.split(':',1)[1]}\\\\")
    elif "INTERVIEWEE:" in line:
        latex.append(f"\\textbf{{Interviewee:}} {line.split(':',1)[1]}\\\\")
    else:
        latex.append(line + "\\\\")

latex.append(r"\end{document}")

with open(OUTPUT, "w", encoding="utf-8") as f:
    f.write("\n".join(latex))

print("✔ interview.tex")