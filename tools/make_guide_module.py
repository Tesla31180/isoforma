"""Fabrique orca_thermal/guide_text.py a partir de docs/guide_mesures.html : le guide des mesures est
alors lisible dans l'onglet du plugin (volet « Guide des mesures »), sans fichier a ouvrir.

Garde le texte, les tableaux et les dessins ; retire les captures d'ecran (on est deja dans l'onglet)
et les styles d'impression.    python3 tools/make_guide_module.py
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs", "guide_mesures.html")
DST = os.path.join(ROOT, "orca_thermal", "guide_text.py")
SRC_EN = os.path.join(ROOT, "docs", "guide_mesures_en.html")
DST_EN = os.path.join(ROOT, "orca_thermal", "guide_text_en.py")
QUOTES = "'" * 3


def body(html):
    b = html[html.index("<body>") + 6:html.index("</body>")]
    b = re.sub(r"<h1>.*?</h1>", "", b, count=1, flags=re.S)
    # captures d'ecran : figure qui contient une image
    b = re.sub(r"<figure[^>]*>\s*<img.*?</figure>", "", b, flags=re.S)
    b = re.sub(r"<img[^>]*>", "", b)
    b = re.sub(r'\sstyle="[^"]*break-[^"]*"', "", b)
    b = b.replace(' class="pb"', "")
    # titres : un cran plus bas (la page a deja son h1 et ses h2), avec une ancre pour le sommaire
    out, toc, n = [], [], 0
    for part in re.split(r"(<h2>.*?</h2>)", b, flags=re.S):
        m = re.match(r"<h2>(.*?)</h2>", part, flags=re.S)
        if m:
            n += 1
            toc.append('<li><a href="#g%d">%s</a></li>' % (n, m.group(1)))
            out.append('<h3 class="g-h" id="g%d">%s</h3>' % (n, m.group(1)))
        else:
            out.append(part.replace("<h3>", "<h4>").replace("</h3>", "</h4>"))
    return '<nav class="g-toc" aria-label="Sommaire"><ol>%s</ol></nav>\n%s' % ("".join(toc), "".join(out).strip())


def write(src, dst, name, title):
    with open(src, encoding="utf-8") as f:
        text = body(f.read())
    assert QUOTES not in text
    with open(dst, "w", encoding="utf-8") as f:
        f.write('"""' + title + ' Fichier fabrique par\n'
                'tools/make_guide_module.py a partir de docs/' + os.path.basename(src) + ' : ne pas le modifier a la main."""\n\n'
                + name + " = r" + QUOTES + text + QUOTES + "\n")
    print(dst, len(text), "caracteres")


def main():
    write(SRC, DST, "GUIDE_HTML", "Guide des mesures affiche dans l'onglet (volet « Guide des mesures »).")
    write(SRC_EN, DST_EN, "GUIDE_HTML_EN", "Guide des mesures en anglais, affiche dans l'onglet quand la langue est l'anglais.")


if __name__ == "__main__":
    main()
