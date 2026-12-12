"""Fabrique docs/guide_mesures_en.html : le guide des mesures en anglais.

L'en-tete (styles) vient du guide francais, docs/guide_mesures.html ;
le texte anglais est dans tools/guide_en_body.html (images *_en.png / *_en.jpg dans docs/).
A relancer apres une retouche du guide, puis lancer tools/make_guide_module.py.
    python3 tools/make_guide_en.py
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs", "guide_mesures.html")
BODY = os.path.join(ROOT, "tools", "guide_en_body.html")
DST = os.path.join(ROOT, "docs", "guide_mesures_en.html")

def build():
    with open(SRC, encoding="utf-8") as f:
        fr = f.read()
    with open(BODY, encoding="utf-8") as f:
        body = f.read()
    head = fr[:fr.index("<body>") + len("<body>")]
    head = head.replace('<html lang="fr">', '<html lang="en">').replace("Guide des mesures</title>", "Measuring guide</title>")
    return head + "\n\n" + body + "\n</body>\n</html>\n"


if __name__ == "__main__":
    text = build()
    with open(DST, "w", encoding="utf-8") as f:
        f.write(text)
    print(DST, len(text), "caracteres")
