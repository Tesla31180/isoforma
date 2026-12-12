"""Resume chiffre d'un document, par couche : sert au rapport et a la validation
apres ecriture (comparer avant / apres)."""
from .state import Machine
from ..i18n import N_, T


class LayerStats:
    __slots__ = ("index", "z", "e", "extrude_len", "travel_len", "bbox", "types", "moves")

    def __init__(self, index, z):
        self.index, self.z = index, z
        self.e = self.extrude_len = self.travel_len = 0.0
        self.bbox = None
        self.types = set()
        self.moves = 0


def summarize(doc):
    """Liste de LayerStats (une par couche). L'etat machine part du debut du fichier."""
    m = Machine()
    stats = []
    layer_at = {}
    for layer in doc.layers:
        layer_at[layer.start] = layer
    cur = None
    end_exec = doc.layers[-1].end if doc.layers else 0
    for i, line in enumerate(doc.lines[:end_exec]):
        if i in layer_at:
            cur = LayerStats(layer_at[i].index, layer_at[i].z)
            stats.append(cur)
        x0, y0 = m.x, m.y
        d, de = m.feed(line)
        if cur is None:
            continue
        if line.startswith(";TYPE:"):
            cur.types.add(line[6:].strip())
        if d > 0:
            cur.moves += 1
            if de > 0:
                cur.e += de
                cur.extrude_len += d
                b = cur.bbox
                xs = (x0, m.x)
                ys = (y0, m.y)
                if b is None:
                    cur.bbox = [min(xs), min(ys), max(xs), max(ys)]
                else:
                    b[0] = min(b[0], *xs); b[1] = min(b[1], *ys)
                    b[2] = max(b[2], *xs); b[3] = max(b[3], *ys)
            else:
                cur.travel_len += d
    return stats


def failing(before, after, e_tol=0.02, xy_tol=1.0):
    """Indices des couches qui sortent des tolerances de compare (version 0.16)."""
    out = set()
    for a, b in zip(before, after):
        if (a.e > 0 and abs(b.e - a.e) / a.e > e_tol) or (
                a.bbox and b.bbox and max(abs(p - q) for p, q in zip(a.bbox, b.bbox)) > xy_tol):
            out.add(a.index)
    return out


def compare(before, after, e_tol=0.02, xy_tol=1.0):
    """Ecarts entre deux resumes : liste de messages (vide = equivalents dans les tolerances).
    e_tol : ecart relatif d'extrusion admis par couche ; xy_tol : mm d'ecart de boite englobante."""
    msgs = []
    if len(before) != len(after):
        msgs.append(T("nombre de couches different : %d -> %d") % (len(before), len(after)))
    for a, b in zip(before, after):
        if a.e > 0 and abs(b.e - a.e) / a.e > e_tol:
            msgs.append(T("couche %d : extrusion %.4f -> %.4f mm") % (a.index + 1, a.e, b.e))
        if a.bbox and b.bbox and max(abs(p - q) for p, q in zip(a.bbox, b.bbox)) > xy_tol:
            msgs.append(T("couche %d : contour deplace de plus de %.2f mm") % (a.index + 1, xy_tol))
    return msgs
