"""Decalage des contours couche par couche (pre-compensation du retrait).

Inspire de top_efc_layers (memes briques : boucles fermees, offset par sommet,
suivi du bord du remplissage, essuyages, recalcul de E), mais pilote par une
valeur par couche au lieu des surfaces du dessus :

    compensation(couche) -> (murs_mm, trous_mm)

Convention : murs_mm > 0 elargit la piece (le contour part vers l'exterieur),
trous_mm > 0 agrandit les trous. Une valeur negative fait l'inverse.
Tous les murs d'un ilot (exterieur et interieurs) bougent ensemble ; le bord du
remplissage suit le mur le plus proche, le chevauchement reste celui du profil.
"""
import math

from ..core.document import Edits
from ..core.geometry import Grid, area2, loop_vertices, material_left, offset_loop, seg_dist
from ..core.lexer import fmt, rewrite
from ..core.paths import scan_positions, strokes
from ..i18n import N_, T

MARK = "; ORCA_THERMAL: couche compensee"
WALL_TYPES = {"Inner wall", "Outer wall", "Overhang wall"}
OUTER_TYPES = {"Outer wall", "Overhang wall"}
INFILL_TYPES = {"Sparse infill", "Internal solid infill", "Top surface", "Bottom surface", "Bridge",
                "Internal Bridge", "Gap infill", "Ironing", "Floating vertical shell"}
MAX_GAP = 1.0          # mm : ecart maximal debut/fin pour qu'un mur soit une boucle fermee
E_RATIO = (0.5, 2.0)   # bornes du rapport de longueur pour corriger E
MIN_COMP = 0.001       # mm : en dessous, la couche n'est pas touchee


def _follow(seg_grid, q, width):
    """Deplacement d'un sommet de remplissage pour suivre le mur qui le borde (None : ne bouge pas).
    Dans un coin, il suit les deux murs (jointure en onglet). Repris de top_efc_layers."""
    dist, k = seg_grid.nearest(q, 1.5)
    if k is None:
        return None
    _, _, wwall, loop, nx, ny, c = seg_grid.items[k][2]
    thr = 0.5 * (wwall + width) + 0.35 * min(wwall, width)
    if dist > thr or c == 0:
        return None
    normals = [(nx, ny)]
    for kk in seg_grid.near(q, thr):
        a, b, data = seg_grid.items[kk]
        if data[3] != loop or seg_dist(q, a, b) > thr:
            continue
        m = (data[4], data[5])
        if all(m[0] * o[0] + m[1] * o[1] < math.cos(math.radians(20)) for o in normals):
            normals.append(m)
    if len(normals) >= 2:
        (a1, b1), (a2, b2) = normals[0], normals[1]
        det = a1 * b2 - a2 * b1
        if abs(det) > 1e-3:
            vx, vy = c * (b2 - b1) / det, c * (a1 - a2) / det
            if math.hypot(vx, vy) <= 4 * abs(c):
                return vx, vy
    return c * nx, c * ny


class Stats:
    def __init__(self):
        self.modified = {}          # couche -> (murs, trous) appliques
        self.loops = 0
        self.holes = 0
        self.infill_points = 0
        self.wipes = 0
        self.e_clamped = 0
        self.skipped = {}

    def skip(self, reason):
        self.skipped[reason] = self.skipped.get(reason, 0) + 1

    def summary(self):
        if not self.modified:
            return T("aucune couche modifiee")
        vals = list(self.modified.values())
        s = (T("%d couches modifiees (murs %+.3f a %+.3f mm, trous %+.3f a %+.3f mm), %d boucles dont %d trous, "
             "%d sommets de remplissage suivis") % (
                 len(vals), min(v[0] for v in vals), max(v[0] for v in vals),
                 min(v[1] for v in vals), max(v[1] for v in vals), self.loops, self.holes, self.infill_points))
        if self.skipped:
            s += " ; ignore : " + ", ".join("%s (%d)" % kv for kv in sorted(self.skipped.items()))
        return s


def compensate(doc, compensation, inner_walls=True, infill=True, holes=True, skip_layers=()):
    """Calcule les modifications. compensation(layer) -> (murs_mm, trous_mm).
    Renvoie (Edits, Stats). Le document n'est pas modifie."""
    lines = doc.lines
    stats = Stats()
    edits = Edits()
    if not doc.layers:
        return edits, stats
    pos, nature, ev = scan_positions(lines)
    nwalls = doc.setting("wall_loops", 3, int)
    mapping = {}      # index de ligne -> nouvelle fin (x, y)
    inserts = {}      # index de ligne -> points ajoutes avant sa fin (non utilise : boucles uniformes)
    skip_layers = set(skip_layers)

    for layer in doc.layers:
        li = layer.index
        if li in skip_layers:
            continue
        cw, ch = compensation(layer)
        if not holes:
            ch = 0.0
        if abs(cw) < MIN_COMP and abs(ch) < MIN_COMP:
            continue
        paths, wipes, unsafe = strokes(lines, layer.start, layer.end, pos, nature, ev)
        if unsafe:
            stats.skip(T("couche avec deplacements relatifs (G91)"))
            continue
        walls = [p for p in paths if p.type in WALL_TYPES]
        if not walls:
            continue
        ww = sorted(p.width for p in walls)[len(walls) // 2]

        loops = []
        for p in walls:
            if p.has_arc:
                stats.skip(T("mur avec arc G2/G3")); continue
            if len(p.pts) < 4 or math.hypot(p.pts[-1][0] - p.pts[0][0], p.pts[-1][1] - p.pts[0][1]) > MAX_GAP:
                stats.skip(T("mur non ferme")); continue
            poly, owner = loop_vertices(p.pts)
            if len(poly) < 3 or abs(area2(poly)) < 1e-6:
                stats.skip(T("boucle degeneree")); continue
            loops.append((p, poly, owner))
        outer_polys = [poly for p, poly, _ in loops if p.type in OUTER_TYPES]
        outer_grid = Grid(2.0)
        for p, poly, _ in loops:
            if p.type in OUTER_TYPES:
                for i in range(len(poly)):
                    outer_grid.add(poly[i], poly[(i + 1) % len(poly)])

        seg_grid = Grid(2.0)
        moved = False
        for p, poly, owner in loops:
            is_outer = p.type in OUTER_TYPES
            left = material_left(poly, outer_polys, is_outer, outer_grid, p.width, (nwalls + 0.5) * ww + 0.5)
            if left == "loin":
                left = True
                stats.skip(T("mur interieur loin de tout mur exterieur"))
                cvec = 0.0
                hole = False
            elif left is None:
                stats.skip(T("cote matiere indetermine"))
                left, cvec, hole = True, 0.0, False
            else:
                hole = (area2(poly) > 0) != left
                # distance vers la matiere (convention offset_loop) : negative = vers le vide
                cvec = ch if hole else -cw
                if not is_outer and not inner_walls:
                    cvec = 0.0
            new = None
            if abs(cvec) > 1e-6:
                new = offset_loop(poly, cvec, left)
                a0, a1 = area2(poly), area2(new)
                grows = hole == (cvec > 0)
                if a0 * a1 <= 0 or abs(a1) < 0.2 * abs(a0) or (grows and abs(a1) < abs(a0) - 1e-9) or \
                        (not grows and abs(a1) > abs(a0) + 1e-9):
                    stats.skip(T("boucle trop petite pour la compensation"))
                    new = None
            c_applied = cvec if new is not None else 0.0
            s = 1.0 if left else -1.0
            m = len(poly)
            for i in range(m):
                a, b = poly[i], poly[(i + 1) % m]
                L = math.hypot(b[0] - a[0], b[1] - a[1])
                if L < 1e-9:
                    continue
                n = (-s * (b[1] - a[1]) / L, s * (b[0] - a[0]) / L)
                seg_grid.add(a, b, (n[0] * c_applied, n[1] * c_applied, p.width, id(p), n[0], n[1], c_applied))
            if new is None:
                continue
            for k, q in enumerate(new):
                for j in owner[k]:
                    if j == 0:
                        if p.lead is not None:
                            mapping[p.lead] = q
                        else:
                            stats.skip(T("depart de boucle sans deplacement (debut garde)"))
                    else:
                        mapping[p.idx[j - 1]] = q
            stats.loops += 1
            if hole:
                stats.holes += 1
            moved = True

        if not moved:
            continue
        if infill:
            for p in paths:
                if p.type not in INFILL_TYPES or p.has_arc:
                    continue
                for j, q in enumerate(p.pts):
                    v = _follow(seg_grid, q, p.width)
                    if v is None:
                        continue
                    nq = (q[0] + v[0], q[1] + v[1])
                    if j == 0:
                        if p.lead is None:
                            continue
                        mapping[p.lead] = nq
                    else:
                        mapping[p.idx[j - 1]] = nq
                    stats.infill_points += 1
        for i in wipes:
            q = pos[i]
            dist, k = seg_grid.nearest(q, 1.0)
            if k is None:
                continue
            dx, dy, wwall = seg_grid.items[k][2][:3]
            if dist <= 0.75 * wwall and (dx or dy):
                mapping[i] = (q[0] + dx, q[1] + dy)
                stats.wipes += 1
        stats.modified[li] = (cw, ch if holes else 0.0)

    if not stats.modified:
        return edits, stats

    # reecriture : positions et E (meme logique que top_efc_layers)
    old_prev = new_prev = (0.0, 0.0)
    for i, l in enumerate(lines):
        k = nature[i]
        if k in ("e", "t"):
            old_t = pos[i]
            new_t = mapping.get(i, old_t)
            e = None
            if k == "e" and (new_prev != old_prev or new_t != old_t):
                L0 = math.hypot(old_t[0] - old_prev[0], old_t[1] - old_prev[1])
                L1 = math.hypot(new_t[0] - new_prev[0], new_t[1] - new_prev[1])
                if L0 > 1e-3:
                    r = L1 / L0
                    if L0 < 0.2 and r < E_RATIO[0]:
                        pass
                    elif r < E_RATIO[0] or r > E_RATIO[1]:
                        stats.e_clamped += 1
                        r = min(E_RATIO[1], max(E_RATIO[0], r))
                    e = ev[i] * r
            if new_t != old_t or e is not None:
                edits.replace_line(i, rewrite(l, new_t[0] if new_t[0] != old_t[0] or True else None,
                                              new_t[1], e))
            old_prev, new_prev = old_t, new_t
        elif k in ("a", "r"):
            old_prev = new_prev = pos[i]
    for li, (cw, ch) in stats.modified.items():
        layer = doc.layers[li]
        edits.insert(layer.start + 1, ["%s murs %+.3f mm trous %+.3f mm" % (MARK, cw, ch)])
    return edits, stats


def ramp(zones):
    """Fonction de compensation a partir de zones lineaires.
    zones : [(z_debut, z_fin, murs_debut, murs_fin, trous_debut, trous_fin)] ; hors zones : 0.
    Si deux zones se recouvrent, la valeur de plus grande amplitude l'emporte."""
    zs = [tuple(float(v) for v in z) for z in zones if z is not None]

    def comp(layer):
        z = layer.z
        if z is None:
            return 0.0, 0.0
        cw = ch = 0.0
        for (z0, z1, w0, w1, h0, h1) in zs:
            lo, hi = min(z0, z1), max(z0, z1)
            if lo - 1e-6 <= z <= hi + 1e-6:
                t = 0.0 if hi - lo < 1e-9 else (z - z0) / (z1 - z0)
                w = w0 + (w1 - w0) * t
                h = h0 + (h1 - h0) * t
                if abs(w) > abs(cw):
                    cw = w
                if abs(h) > abs(ch):
                    ch = h
        return round(cw, 4), round(ch, 4)
    return comp


def fmt_mm(v):
    return fmt(v)
