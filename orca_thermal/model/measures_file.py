"""Fichier de mesures `mesures.csv`, dans le dossier du plugin.

Fait pour LibreOffice Calc (et Excel) : UTF-8, separateur ';', virgule decimale acceptee.
Une ligne = une cote mesuree apres impression. Les lignes qui commencent par '#' sont des
commentaires. Le plugin relit le fichier a chaque export ; il y ajoute aussi tout seul les lignes
a remplir quand on exporte la piece test (voir test_piece.py).

Colonnes :
  date            date de l'impression (2026-12-04, 04/12/2026, avec ou sans heure)
  matiere         PLA, PETG, ABS... (vide = matiere de l'export retrouve dans le journal)
  piece           nom de l'objet dans Orca (un morceau du nom suffit)
  hauteur_mm      hauteur de la mesure au-dessus du plateau (vide pour une hauteur totale)
  sens            X, Y (axes de l'imprimante), D (diametre ou autre direction), Z (hauteur totale)
  cote            ext (largeur exterieure) ou int (trou, largeur interieure)
  cote_voulue_mm  cote du modele 3D
  mesure_1_mm..3  une a trois lectures au pied a coulisse (moyennees)
  temp_mesure_c   temperature de la piece (de l'atelier) au moment de la mesure, en degC ; vide =
                  la temperature d'atelier de la fiche. Le plugin ramene la mesure a cette reference.
  avec_plugin     oui / non : imprimee avec la compensation (utile seulement sans id_export)
  remarque        libre
  id_export       rempli par le plugin : relie la ligne a l'export exact
  filament        nom du profil de filament dans Orca (rempli par le plugin pour la piece test) ;
                  chaque filament apprend a part, en partant de sa famille. Vide = celui de l'export.
  plan            lettre de la cote dans le plan de mesure de la piece (A a D, onglet Mesures) : le
                  plugin se sert alors de ce que la simulation prevoyait a cet endroit precis.
"""
import datetime
import os
import time

ROUND_MARK = "rond"


def is_round(remark):
    """Lecture libre prise sur un rond (diametre) : la remarque commence par « rond » (case « Forme » de
    l'onglet) ou parle d'un rond, d'un cylindre ou d'un diametre."""
    t = (remark or "").lower()
    return any(w in t for w in ("rond", "cylindre", "diamètre", "diametre", "ø", "round", "cylinder", "diameter"))


COLUMNS = ["date", "matiere", "piece", "hauteur_mm", "sens", "cote", "cote_voulue_mm",
           "mesure_1_mm", "mesure_2_mm", "mesure_3_mm", "temp_mesure_c", "avec_plugin", "remarque", "id_export",
           "filament", "plan"]
FILE_NAME = "mesures.csv"
HEADER_COMMENT = ("# Mesures après impression pour IsoForma. Une ligne par cote mesurée."
                  " Mode d'emploi : fichier mode_d_emploi_mesures.txt dans ce dossier.")
ALIASES = {"hauteur": "hauteur_mm", "cote_voulue": "cote_voulue_mm", "voulu": "cote_voulue_mm",
           "mesure": "mesure_1_mm", "mesure_1": "mesure_1_mm", "mesure_2": "mesure_2_mm",
           "mesure_3": "mesure_3_mm", "id": "id_export", "temp_mesure": "temp_mesure_c",
           "temperature": "temp_mesure_c", "temp": "temp_mesure_c"}


def _norm_key(k):
    k = (k or "").strip().lower().replace(" ", "_").replace("-", "_")
    for a, b in (("é", "e"), ("è", "e"), ("ê", "e"), ("à", "a"), ("ô", "o"), ("ç", "c"), ("﻿", "")):
        k = k.replace(a, b)
    return ALIASES.get(k, k)


def num(v):
    if v is None:
        return None
    s = str(v).strip().replace(" ", "").replace(" ", "").replace(",", ".")
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def parse_date(v):
    """Secondes depuis 1970 ; une date sans heure compte pour la fin de la journee."""
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return v / 1000.0 if v > 1e11 else float(v)
    s = str(v).strip()
    if not s:
        return None
    n = num(s)
    if n is not None and n > 1e8:
        return n / 1000.0 if n > 1e11 else n
    for fmt, day_only in (("%Y-%m-%d %H:%M:%S", False), ("%Y-%m-%d %H:%M", False), ("%Y-%m-%dT%H:%M:%S", False),
                          ("%Y-%m-%dT%H:%M", False), ("%d/%m/%Y %H:%M:%S", False), ("%d/%m/%Y %H:%M", False),
                          ("%d/%m/%y %H:%M", False), ("%Y-%m-%d", True), ("%d/%m/%Y", True), ("%d/%m/%y", True),
                          ("%d.%m.%Y", True)):
        try:
            d = datetime.datetime.strptime(s, fmt)
        except ValueError:
            continue
        if day_only:
            d = d.replace(hour=23, minute=59, second=59)
        return time.mktime(d.timetuple())
    return None


def _sens(v):
    s = (v or "").strip().upper()
    if s in ("X", "Y", "Z"):
        return s
    if s.startswith("H"):          # hauteur
        return "Z"
    return "D"                     # diametre, diagonale (D45, D135 de la version 0.6) ou autre direction


def _cote(v):
    s = (v or "").strip().lower()
    if s.startswith(("int", "tro", "ale", "hole", "in")) and not s.startswith("ext"):
        return "int"
    return "ext"


def _oui(v):
    s = (v or "").strip().lower()
    if s in ("non", "n", "no", "0", "false", "faux"):
        return False
    if s in ("oui", "o", "yes", "y", "1", "true", "vrai"):
        return True
    return None


def normalize(row, line=None, source="fichier"):
    """Ligne (dict de textes) -> mesure normalisee, ou None si la ligne n'est pas exploitable."""
    r = {_norm_key(k): (v if v is not None else "") for k, v in row.items()}
    readings = [x for x in (num(r.get("mesure_1_mm")), num(r.get("mesure_2_mm")), num(r.get("mesure_3_mm")))
                if x is not None and x > 0]
    V = num(r.get("cote_voulue_mm"))
    if not readings or not V or V <= 0:
        return None
    sens = _sens(r.get("sens"))
    z = num(r.get("hauteur_mm"))
    if sens != "Z" and (z is None or z <= 0):
        return None
    comp = r.get("avec_plugin")
    comp = _oui(comp) if isinstance(comp, str) else (None if comp is None or comp == "" else bool(comp))
    return {
        "ligne": line, "source": source,
        "date": parse_date(r.get("date")),
        "matiere": (r.get("matiere") or "").strip().upper(),
        "filament": (r.get("filament") or "").strip(),
        "piece": (r.get("piece") or "").strip(),
        "hauteur": z, "sens": sens, "cote": _cote(r.get("cote")),
        "voulu": V, "mesures": readings,
        "compense": comp,
        "temp_mesure": num(r.get("temp_mesure_c")),
        "id_export": (r.get("id_export") or "").strip(),
        "plan": (r.get("plan") or "").strip().upper()[:2],
        "rond": is_round(r.get("remarque")),
    }


def from_fiche(rows):
    """Mesures du tableau de la fiche (largeur exterieure, direction non precisee)."""
    out = []
    for n, m in enumerate(rows or []):
        if not isinstance(m, dict):
            continue
        comp = m.get("compense", True)
        d = normalize({"date": m.get("date"), "matiere": m.get("matiere"), "piece": m.get("piece"),
                       "hauteur_mm": m.get("hauteur"), "sens": m.get("sens", "D"), "cote": m.get("cote", "ext"),
                       "cote_voulue_mm": m.get("voulu"), "mesure_1_mm": m.get("mesure"),
                       "avec_plugin": comp, "id_export": m.get("id_export", "")}, n + 1, "fiche")
        if d:
            out.append(d)
    return out


# ------------------------------------------------------------------ lecture / ecriture
def _decode(raw):
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw[3:].decode("utf-8", errors="replace"), "utf-8-sig"
    try:
        return raw.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace"), "cp1252"


def _delimiter(lines):
    for l in lines:
        if l.strip() and not l.lstrip().startswith("#"):
            counts = {d: l.count(d) for d in (";", "\t", ",")}
            best = max(counts, key=counts.get)
            return best if counts[best] else ";"
    return ";"


def _split(line, delim):
    import csv
    return next(csv.reader([line], delimiter=delim))


def read_raw(path):
    """(lignes du fichier, encodage, separateur, fin de ligne) ; ([], ...) si absent."""
    if not path or not os.path.exists(path):
        return [], "utf-8-sig", ";", "\n"
    with open(path, "rb") as f:
        raw = f.read()
    text, enc = _decode(raw)
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(nl)
    while lines and lines[-1] == "":
        lines.pop()
    return lines, enc, _delimiter(lines), nl


def read(path):
    """Mesures exploitables du fichier (liste de dicts normalises)."""
    lines, _, delim, _ = read_raw(path)
    header = None
    out = []
    for n, l in enumerate(lines, 1):
        if not l.strip() or l.lstrip().startswith("#"):
            continue
        cells = _split(l, delim)
        if header is None:
            header = [_norm_key(c) for c in cells]
            if "cote_voulue_mm" not in header:
                header = COLUMNS          # pas d'en-tete : ordre des colonnes par defaut
            else:
                continue
        row = dict(zip(header, cells))
        d = normalize(row, n)
        if d:
            out.append(d)
    return out


def ensure(path):
    """Cree le fichier (en-tete et commentaire) s'il n'existe pas. Renvoie True s'il existe ensuite."""
    if not path:
        return False
    if os.path.exists(path):
        return True
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            f.write(HEADER_COMMENT + "\n" + ";".join(COLUMNS) + "\n")
        return True
    except OSError:
        return False


def _fmt_num(v):
    s = ("%.3f" % v).rstrip("0").rstrip(".")
    return s.replace(".", ",")


def _csv_cell(v, delim):
    s = "" if v is None else str(v)
    if delim in s or '"' in s or "\n" in s:
        s = '"' + s.replace('"', '""') + '"'
    return s


def replace_template_rows(path, piece_key, new_rows):
    """Retire les lignes pre-remplies encore vides de la piece test (exports precedents jamais
    mesures), puis ajoute new_rows (liste de dicts avec les cles de COLUMNS). Le reste du fichier,
    ecrit par l'utilisateur, est garde tel quel. Renvoie le nombre de lignes ajoutees."""
    if not ensure(path):
        return 0
    lines, enc, delim, nl = read_raw(path)
    header = None
    kept = []
    for l in lines:
        if not l.strip() or l.lstrip().startswith("#"):
            kept.append(l)
            continue
        cells = _split(l, delim)
        if header is None:
            keys = [_norm_key(c) for c in cells]
            if "cote_voulue_mm" in keys:
                header = keys
                kept.append(l)
                continue
            header = COLUMNS
        row = dict(zip(header, cells))
        empty = not any((row.get(k) or "").strip() for k in ("mesure_1_mm", "mesure_2_mm", "mesure_3_mm"))
        if empty and (row.get("id_export") or "").strip() and piece_key in (row.get("piece") or "").lower():
            continue
        kept.append(l)
    if header is not None:
        missing = [c for c in COLUMNS if c not in header]
        if missing:       # fichier d'une version precedente : nouvelles colonnes ajoutees a droite
            for n, l in enumerate(kept):
                if l.strip() and not l.lstrip().startswith("#"):
                    kept[n] = l + delim + delim.join(missing)
                    break
            header = header + missing
    cols = header or COLUMNS
    if header is None:
        kept.append(delim.join(COLUMNS))
    for r in new_rows:
        kept.append(delim.join(_csv_cell(r.get(c, ""), delim) for c in cols))
    try:
        tmp = path + ".tmp"
        with open(tmp, "w", encoding=enc, newline="") as f:
            f.write(nl.join(kept) + nl)
        os.replace(tmp, path)
    except OSError:
        return 0
    return len(new_rows)


def format_number(v):
    return _fmt_num(v)


# ------------------------------------------------------------------ modification ligne par ligne
READINGS = ("mesure_1_mm", "mesure_2_mm", "mesure_3_mm")


def is_data(line):
    return bool(line.strip()) and not line.lstrip().startswith("#")


def locked(path):
    """True si le fichier est ouvert dans LibreOffice Calc (fichier verrou .~lock.<nom># a cote)."""
    d, n = os.path.split(os.path.abspath(path))
    return os.path.exists(os.path.join(d, ".~lock.%s#" % n))


class Table:
    """mesures.csv en memoire, pour le modifier ligne par ligne (onglet Mesures). Les lignes qu'on ne
    touche pas sont reecrites telles quelles (commentaires, lignes ecrites dans LibreOffice Calc).
    Les numeros de ligne sont ceux du fichier (indice 0 = premiere ligne), comme read() les compte
    a partir de 1."""

    def __init__(self, path):
        self.path = path
        ensure(path)
        self.lines, self.enc, self.delim, self.nl = read_raw(path)
        self.header, self.header_at = None, None
        for i, l in enumerate(self.lines):
            if not is_data(l):
                continue
            keys = [_norm_key(c) for c in _split(l, self.delim)]
            if "cote_voulue_mm" in keys:
                self.header, self.header_at = keys, i
            break
        if self.header is None:
            self.header = list(COLUMNS)       # pas d'en-tete : ordre des colonnes par defaut
        missing = [c for c in COLUMNS if c not in self.header]
        if missing:                           # fichier d'une version precedente
            self.header += missing
            if self.header_at is not None:
                self.lines[self.header_at] += self.delim + self.delim.join(missing)

    def rows(self):
        """[(numero de ligne, {colonne: texte})] des lignes de donnees, dans l'ordre du fichier."""
        out = []
        for i, l in enumerate(self.lines):
            if i == self.header_at or not is_data(l):
                continue
            cells = _split(l, self.delim)
            cells += [""] * (len(self.header) - len(cells))
            out.append((i, dict(zip(self.header, cells))))
        return out

    def _line(self, values, cells=None):
        cells = list(cells or [])
        cells += [""] * (len(self.header) - len(cells))
        for k, v in values.items():
            k = _norm_key(k)
            if k in self.header:
                cells[self.header.index(k)] = "" if v is None else str(v)
        while len(cells) > len(self.header) and cells[-1] == "":
            cells.pop()
        return self.delim.join(_csv_cell(c, self.delim) for c in cells)

    def set(self, i, values):
        """Change quelques colonnes de la ligne i ; les autres cellules restent telles quelles."""
        self.lines[i] = self._line(values, _split(self.lines[i], self.delim))

    def append(self, values):
        self.lines.append(self._line(values))
        return len(self.lines) - 1

    def delete(self, indices):
        for i in sorted(set(indices), reverse=True):
            if i != self.header_at and 0 <= i < len(self.lines):
                del self.lines[i]
                if self.header_at is not None and i < self.header_at:
                    self.header_at -= 1

    def save(self):
        lines = list(self.lines)
        if self.header_at is None:            # en-tete ajoute avant la premiere ligne de donnees
            at = next((i for i, l in enumerate(lines) if is_data(l)), len(lines))
            lines.insert(at, self.delim.join(self.header))
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding=self.enc, errors="replace", newline="") as f:
            f.write(self.nl.join(lines) + self.nl)
        os.replace(tmp, self.path)
