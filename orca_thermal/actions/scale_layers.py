"""Agrandissement couche par couche autour du centre de chaque section (le "trapeze inverse").

Chaque point d'une couche d'un objet (murs, remplissage, deplacements, essuyages) devient
    p' = c + (1 + s_l) (p - c)
ou c est le centre du contour exterieur de l'objet sur la couche et s_l l'agrandissement de la couche. E est recalcule en proportion
de la nouvelle longueur de chaque trait (meme largeur de ligne). Z, vitesses, temperatures,
ventilateur et retractions ne changent pas. La jupe et la bordure ne bougent pas.
"""
import math

from ..core.document import Edits
from ..core.lexer import rewrite
from ..core.paths import scan_positions
from ..i18n import N_, T

MARK = "; ORCA_THERMAL: retrait compense"
FIXED_TYPES = {"Skirt", "Brim", "Prime tower", "Wipe tower"}


class ScaleStats:
    def __init__(self):
        self.layers = {}       # index -> (mm max, s max)
        self.lines = 0
        self.skipped = {}

    def skip(self, why):
        self.skipped[why] = self.skipped.get(why, 0) + 1


def scale(doc, ana, plans, pos=None, nature=None, ev=None, s_x=0.0, s_y=0.0):
    """Renvoie (Edits, ScaleStats). plans : sortie de shrinkage.predict.
    s_x, s_y : etirement des axes de l'imprimante appris des mesures, compense en plus."""
    lines = doc.lines
    st = ScaleStats()
    edits = Edits()
    if pos is None:
        pos, nature, ev = scan_positions(lines)
    factor = {}       # (couche, objet) -> s
    for lp in plans:
        info = ana.layers[lp.index]
        if info.unsafe:
            if any(o["s"] for o in lp.objects.values()):
                st.skip(T("couche avec deplacements relatifs (G91)"))
            continue
        for name, o in lp.objects.items():
            if not o["s"] and not (s_x or s_y):
                continue
            if o.get("arc"):
                st.skip(T("couche avec arcs G2/G3"))
                continue
            factor[(lp.index, name)] = (o["s"], o.get("center") or ana.objects[name])
            prev = st.layers.get(lp.index, (0.0, 0.0))
            st.layers[lp.index] = (max(prev[0], o["mm"]), max(prev[1], o["s"]))
    if not factor:
        return edits, st

    layer_of = {}
    for L in doc.layers:
        layer_of[L.start] = L.index
    obj_of, type_of = ana.object_of_line, ana.type_of_line
    old_prev = new_prev = (0.0, 0.0)
    li = -1
    first = doc.layers[0].start
    last = doc.layers[-1].end
    for i in range(first, last):
        if i in layer_of:
            li = layer_of[i]
        k = nature[i]
        if k in ("e", "t"):
            old_t = pos[i]
            new_t = old_t
            name = obj_of[i]
            if name is not None and type_of[i] not in FIXED_TYPES:
                fs = factor.get((li, name))
                if fs:
                    s, (cx, cy) = fs
                    new_t = (cx + (1.0 + s) * (1.0 - s_x) * (old_t[0] - cx), cy + (1.0 + s) * (1.0 - s_y) * (old_t[1] - cy))
            e = None
            if k == "e" and (new_prev != old_prev or new_t != old_t):
                L0 = math.hypot(old_t[0] - old_prev[0], old_t[1] - old_prev[1])
                L1 = math.hypot(new_t[0] - new_prev[0], new_t[1] - new_prev[1])
                if L0 > 1e-4:
                    r = max(0.5, min(2.0, L1 / L0))
                    e = ev[i] * r
            if new_t != old_t or e is not None:
                nl = rewrite(lines[i], new_t[0], new_t[1], e)
                if nl != lines[i]:
                    edits.replace_line(i, nl)
                    st.lines += 1
            old_prev, new_prev = old_t, new_t
        elif k in ("a", "r"):
            old_prev = new_prev = pos[i]
    for li, (mm, s) in sorted(st.layers.items()):
        edits.insert(doc.layers[li].start + 1, [T("%s : +%.3f mm au plus loin du centre (x%.5f)") % (MARK, mm, 1 + s)])
    return edits, st
