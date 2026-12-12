"""Fabrique docs/presentation_en.html : la presentation en anglais.

L'en-tete (styles) vient de la presentation francaise, docs/presentation.html ; le texte anglais est dans
tools/presentation_en_body.html. A relancer apres une retouche de la presentation.
    python3 tools/make_presentation_en.py
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs", "presentation.html")
BODY = os.path.join(ROOT, "tools", "presentation_en_body.html")
DST = os.path.join(ROOT, "docs", "presentation_en.html")


def build():
    with open(SRC, encoding="utf-8") as f:
        fr = f.read()
    with open(BODY, encoding="utf-8") as f:
        body = f.read()
    head = fr[:fr.index("<body>") + len("<body>")]
    head = head.replace('<html lang="fr">', '<html lang="en">').replace("Présentation</title>", "Overview</title>")
    return head + "\n" + body


if __name__ == "__main__":
    text = build()
    with open(DST, "w", encoding="utf-8") as f:
        f.write(text)
    print(DST, len(text), "caracteres")
