"""Lecture ligne par ligne du G-code (bibliotheque standard uniquement).

Reprend, a l'identique, les fonctions dupliquees dans les 5 plugins
(parse_move, kind, is_motion, fmt, rewrite) pour que le portage des actions
garde exactement le meme comportement.
"""
import re

RE_PARAM = re.compile(r"([XYZEFIJR])(-?\d*\.?\d+)")
RE_CSTATE = re.compile(r"^;(TYPE|WIDTH|HEIGHT):(.*)$")

MOVE_HEADS = {"G0": "G0", "G1": "G1", "G2": "G2", "G3": "G3",
              "G00": "G0", "G01": "G1", "G02": "G2", "G03": "G3"}

# Classes de lignes renvoyees par kind()
EXT, MOVE, ZMOVE, RETRACT, UNRETRACT, FEED, OTHER = (
    "ext", "move", "zmove", "retract", "unretract", "feed", "other")


def code_part(line):
    """Partie commande d'une ligne (sans commentaire), espaces retires."""
    return line.split(";", 1)[0].strip()


def head_of(line):
    """Premier mot de la commande en majuscules ('G1', 'M104', 'START_PRINT'...), ou None."""
    code = code_part(line)
    if not code:
        return None
    return code.split(None, 1)[0].upper()


def parse_params(code):
    """Parametres X Y Z E F I J R d'une commande (texte sans le premier mot)."""
    return {k: float(v) for k, v in RE_PARAM.findall(code.upper())}


def parse_move(line):
    """(cmd, params) pour G0/G1/G2/G3 (cmd normalise en 'G0'...'G3'), sinon (None, None)."""
    code = code_part(line)
    if not code:
        return None, None
    head = code.split(None, 1)[0].upper()
    cmd = MOVE_HEADS.get(head)
    if cmd is None:
        return None, None
    return cmd, parse_params(code[len(head):])


def kind(line):
    """Classe une ligne : ext, move, zmove, retract, unretract, feed, other.

    G10 / G11 (retraction firmware) sont des retract / unretract."""
    code = code_part(line)
    if not code:
        return OTHER
    head = code.split(None, 1)[0].upper()
    if head == "G10":
        return RETRACT
    if head == "G11":
        return UNRETRACT
    cmd, p = parse_move(line)
    if cmd is None:
        return OTHER
    xy = "X" in p or "Y" in p
    if "E" in p:
        if xy:
            return EXT if p["E"] > 0 else MOVE
        return RETRACT if p["E"] < 0 else UNRETRACT
    if xy:
        return MOVE
    if "Z" in p:
        return ZMOVE
    if "F" in p:
        return FEED
    return OTHER


def is_motion(line):
    """Ligne qui deplace la tete ou l'extrudeur. Un simple 'G1 F...' n'en est pas une."""
    code = code_part(line)
    if not code:
        return line.startswith(";WIPE_")
    head = code.split(None, 1)[0].upper()
    if head in ("G10", "G11"):
        return True
    if head in MOVE_HEADS:
        return kind(line) != FEED
    return False


def fmt(v):
    """Coordonnee au format d'OrcaSlicer : 3 decimales max, zeros inutiles retires."""
    s = ("%.3f" % v).rstrip("0").rstrip(".")
    return s if s not in ("", "-0") else "0"


def fmt_e(v):
    """Valeur E au format des plugins (5 decimales)."""
    return "%.5f" % v


def rewrite(line, x=None, y=None, e=None, z=None):
    """Remplace X, Y, E et/ou Z d'une ligne G0/G1 ; le reste (F, commentaire) est garde.

    Un axe a None n'est pas touche. X ou Y absent de la ligne mais fourni est ajoute
    juste apres la commande (comportement de top_efc_layers) ; Z n'est remplace que s'il
    est deja present."""
    code, sep, comment = line.partition(";")
    toks = code.split()
    out, seen = [], set()
    for t in toks:
        k = t[0].upper()
        if k == "X" and x is not None:
            out.append("X" + fmt(x)); seen.add("X")
        elif k == "Y" and y is not None:
            out.append("Y" + fmt(y)); seen.add("Y")
        elif k == "E" and e is not None:
            out.append("E" + fmt_e(e)); seen.add("E")
        elif k == "Z" and z is not None:
            out.append("Z" + fmt(z)); seen.add("Z")
        else:
            out.append(t)
    pos = 1
    for k, v in (("X", x), ("Y", y)):
        if v is not None and k not in seen:
            out.insert(pos, k + fmt(v))
            pos += 1
    if e is not None and "E" not in seen:
        out.append("E" + fmt_e(e))
    s = " ".join(out)
    return s + (" ;" + comment if sep else "")
