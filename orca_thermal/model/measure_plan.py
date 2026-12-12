"""Plan de mesure de ses pieces (version 0.8, section 14 du document de conception).

Pour chaque piece exportee (sauf la piece test, qui garde sa fiche fixe), le plugin choisit 3 ou 4
cotes a mesurer au pied a coulisse, celles qui apprendront le plus a l'algorithme vu ce qu'il sait deja,
et prepare un dessin : vue de face de la piece reconstruite couche par couche (un scan sur Z), avec les
hauteurs des coupes, et la coupe a chaque hauteur avec la cote a mesurer, comme une vue de section en CAO.

Choix des cotes :
  1. candidates, seulement ce qu'un pied a coulisse atteint (machoires de 38 mm, becs interieurs de
     15 mm, 150 mm au plus) :
       - largeurs exterieures en X et en Y dans les zones droites de la piece (la cote ne varie pas de
         plus de 0,05 mm sur l'epaisseur du pied a coulisse), hors couches pleines ;
       - bords tout en bas et tout en haut, la ou des couches pleines touchent les parois ;
       - trous droits et convexes, ouverts en haut (ou en bas), mesures pres de leur ouverture ;
       - hauteur totale si le dessus est plat et que les machoires l'atteignent ;
  2. pour chacune, ce que la simulation prevoit a cet endroit precis : retrait libre f et part du
     plateau d entre les deux points de contact, poussee des couches pleines b_u sur ces parois. Cela
     donne la ligne de la cote dans le modele de mesure (model/calibration.py) ;
  3. selection gloutonne D-optimale : on prend la cote qui reduit le plus l'incertitude de l'ensemble
     des reglages (determinant de la covariance a posteriori), on met a jour, on recommence (4 au plus).
     Un trou compte comme une lecture deux fois moins precise (plus difficile a mesurer).
Les valeurs prevues au point choisi sont notees dans le journal : l'apprentissage s'en sert a la place
du profil moyen de la couche quand la mesure vient du plan.
"""
import json
import math
import os
import re

try:
    import numpy as np
except ImportError:       # pragma: no cover
    np = None

from . import curves, single_piece
from .analysis import OUTER_TYPES, convex_hull
from .solid_layers import foot_shape, top_shape, under
from ..i18n import N_, T
from ..i18n import num as i18n_num

JAW_OUT = 38.0            # mm, longueur utile des machoires exterieures
JAW_IN = 15.0             # mm, profondeur utile des becs interieurs
CAPACITY = 150.0          # mm, pied a coulisse courant
BAND = 3.5                # mm, epaisseur du pied a coulisse : bande touchee par les machoires
FLAT_TOL = 0.05           # mm, variation toleree de la cote dans une zone droite
ZONE_MIN = BAND + 0.5     # mm, hauteur minimale d'une zone droite mesurable
MIN_DIM = 10.0            # mm, plus petite largeur exterieure proposee
MIN_HOLE = 4.0            # mm, plus petit trou propose
MAX_ITEMS = 8
THIN = (0.9, 2.3)         # mm du bord : zone lue avec le bout fin des machoires (cotes « juste au-dessus du bas »
                          # et « juste sous le dessus », version 0.11)
IDS = "ABCDEFGHJKLM"         # pas de I (se confond avec 1) ; 12 lettres pour la piece test unique
FACET_MAX = 20.0          # degres : au-dela, le sommet est un vrai coin, pas une facette de courbe
HOLE_NOISE = 2.0          # un trou se lit moins bien
MAX_LOOPS = 40
SIL_MAX = 160             # lignes de la silhouette gardees pour le dessin
LOOP_PTS = 260            # points par contour gardes pour le dessin
PLANS_NAME = "orca_thermal_plans.json"
PLANS_MAX = 30
PARAMS = ("delta", "s_x", "s_y", "dz", "eta", "pied", "tete", "courbe", "pied2", "tete2", "k", "c", "kz")
WHY = {
    "delta": N_("la largeur du trait (elle décale l'extérieur et les trous en sens inverse)"),
    "s_x": N_("l'étirement de l'axe X"),
    "s_y": N_("l'étirement de l'axe Y"),
    "dz": N_("la première couche (Z offset)"),
    "eta": N_("la poussée du remplissage plein sur la paroi"),
    "pied": N_("le débord du bas de la pièce"),
    "tete": N_("le débord du haut de la pièce"),
    "pied2": N_("la zone juste au-dessus du bas de la pièce"),
    "tete2": N_("la zone juste sous le dessus de la pièce"),
    "courbe": N_("le resserrement des ronds (plus ils sont petits, plus ils sortent petits)"),
    "k": N_("l'ampleur du retrait de ce filament"),
    "c": N_("le maintien par le plateau (le bas se retracte moins)"),
    "kz": N_("le retrait en hauteur"),
}
APPROACH = {(0, "min"): N_("par l'avant"), (0, "max"): N_("par l'arrière"),
            (1, "min"): N_("par la gauche"), (1, "max"): N_("par la droite")}
# version 0.16 : piece plus large que les machoires, la regle du pied a coulisse posee en travers
FROM_TOP = N_("par le dessus (règle du pied à coulisse posée en travers de la pièce)")
FROM_BELOW = N_("par le dessous (pièce retournée, règle posée en travers)")
STRIP = 5.0               # mm, demi-largeur de la bande que la regle et les machoires survolent


# ------------------------------------------------------------------ geometrie des couches
def _area(P):
    x, y = P[:, 0], P[:, 1]
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def inside(P, q):
    """Le point q est-il a l'interieur du contour P (rayon horizontal) ?"""
    x, y = P[:, 0], P[:, 1]
    x2, y2 = np.roll(x, -1), np.roll(y, -1)
    cross = (y > q[1]) != (y2 > q[1])
    with np.errstate(divide="ignore", invalid="ignore"):
        xi = x + (q[1] - y) * (x2 - x) / (y2 - y)
    return bool(np.count_nonzero(cross & (q[0] < xi)) % 2)


def layer_loops(lo, hi, pos, nature, type_of, obj_of, obj):
    """Contours fermes des parois exterieures d'un objet sur une couche (tableaux (N, 2))."""
    runs, cur = [], None
    for i in range(max(lo, 1), hi):
        kd = nature[i]
        if kd is None:
            continue
        if obj_of[i] == obj and kd in ("e", "a") and type_of[i] in OUTER_TYPES:
            a, b = pos[i - 1], pos[i]
            if cur is None or abs(a[0] - cur[-1][0]) > 1e-3 or abs(a[1] - cur[-1][1]) > 1e-3:
                if cur:
                    runs.append(cur)
                cur = [a]
            cur.append(b)
        elif cur:
            runs.append(cur)
            cur = None
    if cur:
        runs.append(cur)
    out = []
    for r in runs:
        if len(r) < 4:
            continue
        P = np.asarray(r, dtype=float)
        if math.hypot(P[0, 0] - P[-1, 0], P[0, 1] - P[-1, 1]) > 1.5 or abs(_area(P)) < 1.0:
            continue
        out.append(P)
    out.sort(key=lambda P: -abs(_area(P)))
    return out[:MAX_LOOPS]


class Section:
    """Coupe d'un objet a une couche : contours exterieurs et trous."""
    __slots__ = ("li", "z", "zb", "outer", "holes", "pts", "lo", "hi", "prev_z")

    def __init__(self, li, z, zb, loops):
        self.li, self.z, self.zb = li, z, zb
        self.prev_z = None        # hauteur de la coupe precedente du meme objet (version 0.16)
        areas = [abs(_area(P)) for P in loops]
        self.outer, self.holes = [], []
        for i, P in enumerate(loops):
            depth = sum(1 for j in range(len(loops)) if areas[j] > areas[i] and inside(loops[j], P[0]))
            (self.holes if depth % 2 else self.outer).append(P)
        self.pts = np.concatenate(self.outer) if self.outer else np.zeros((0, 2))
        self.lo = self.pts.min(axis=0) if len(self.pts) else np.zeros(2)
        self.hi = self.pts.max(axis=0) if len(self.pts) else np.zeros(2)

    def material_at(self, q):
        if not any(inside(P, q) for P in self.outer):
            return False
        return not any(inside(P, q) for P in self.holes)


def sections(doc, ana, pos, nature, type_of, obj_of, obj):
    out = []
    for L in doc.layers:
        if obj not in ana.layers[L.index].objects or L.z is None:
            continue
        loops = layer_loops(L.start, L.end, pos, nature, type_of, obj_of, obj)
        if loops:
            s = Section(L.index, float(L.z), float(L.z) - float(L.height or 0.2), loops)
            if s.outer:
                s.prev_z = out[-1].z if out else None
                out.append(s)
    return out


# ------------------------------------------------------------------ candidates
class Cand:
    def __init__(self, kind, axis, sec, z, plage, contacts=None, approach="", Vc=0.0, bord=None, hole=None):
        self.kind, self.axis, self.sec, self.z, self.plage = kind, axis, sec, z, plage
        self.contacts, self.approach, self.Vc, self.bord, self.hole = contacts, approach, Vc, bord, hole
        self.f = self.d = self.e_app = self.bu = self.bapp = self.bu2 = self.g = self.gapp = self.gt = self.tapp = 0.0
        self.w = 0
        self.V = 0.0
        self.kap, self.capp = 0.0, 0.0   # courbure aux contacts (1/mm, somme des deux), part deja compensee (mm)
        self.band = None          # cotes des bords : couches de la bande touchee par les machoires
        self.layers = None        # et, par couche : [z, bu1, bu2, pied, haut, deja rentre]
        self.flat = 0.0           # mm perdus a la lecture sur une courbe faite de segments droits
        self.row = None
        self.s2 = 1.0
        self.gain = 0.0
        self.why = []
        self.main = False         # cote principale de la piece (version 0.16)


def _reach(s, ax):
    """(profondeur, cote d'approche, contact cote min, contact cote max) des machoires dans le sens ax."""
    P, o = s.pts, 1 - ax
    lo_pts = P[P[:, ax] <= s.lo[ax] + 0.05]
    hi_pts = P[P[:, ax] >= s.hi[ax] - 0.05]
    best = None
    for side in ("min", "max"):
        dl = (lo_pts[:, o] - s.lo[o]) if side == "min" else (s.hi[o] - lo_pts[:, o])
        dh = (hi_pts[:, o] - s.lo[o]) if side == "min" else (s.hi[o] - hi_pts[:, o])
        il, ih = int(dl.argmin()), int(dh.argmin())
        depth = max(float(dl[il]), float(dh[ih]))
        if best is None or depth < best[0]:
            best = (depth, side, lo_pts[il].copy(), hi_pts[ih].copy())
    return best


def follows(a, b):
    """La coupe b vient juste apres la coupe a dans l'objet. Version 0.16 : par les hauteurs, pas par les
    numeros de couche, car des couches de support seul s'intercalent entre deux couches de la piece."""
    if b.prev_z is not None:
        return abs(b.prev_z - a.z) < 1e-6
    return b.z > a.z and b.zb <= a.z + 0.05


def _band(loops, o, lo, hi):
    """Points des contours dans la bande lo <= coordonnee o <= hi : les sommets dedans et les bouts des
    cotes coupes par la bande (un long cote droit n'a pas de sommet dans la bande mais la traverse)."""
    pts = []
    for P in loops:
        A, B = P, np.roll(P, -1, axis=0)
        a, b = A[:, o], B[:, o]
        d = b - a
        with np.errstate(divide="ignore", invalid="ignore"):
            t0 = np.where(d != 0, (lo - a) / d, -np.inf)
            t1 = np.where(d != 0, (hi - a) / d, np.inf)
        tmin = np.clip(np.minimum(t0, t1), 0.0, 1.0)
        tmax = np.clip(np.maximum(t0, t1), 0.0, 1.0)
        flat = d == 0
        inside = (a >= lo) & (a <= hi)
        tmin = np.where(flat, 0.0, tmin)
        tmax = np.where(flat, 1.0, tmax)
        keep = np.where(flat, inside, tmax > tmin) | ((tmax == tmin) & ~flat & (a + tmin * d >= lo) & (a + tmin * d <= hi))
        if keep.any():
            seg = (B - A)[keep]
            pts.append(A[keep] + tmin[keep, None] * seg)
            pts.append(A[keep] + tmax[keep, None] * seg)
    return np.concatenate(pts) if pts else np.zeros((0, 2))


def _reach_v(secs, k, ax):
    """Machoires amenees par le dessus ou par le dessous, la regle posee en travers de la piece (version
    0.16, pieces plus larges que les machoires) : (profondeur, approche, contact min, contact max) ou None.
    Les deux machoires descendent le long de la piece de part et d'autre de la cote : rien ne doit
    depasser des points de contact dans la bande survolee, et la regle passe au-dessus de tout ce qui se
    trouve entre les machoires."""
    s, o = secs[k], 1 - ax
    P = s.pts
    lo_p = P[P[:, ax] <= s.lo[ax] + 0.05]
    hi_p = P[P[:, ax] >= s.hi[ax] - 0.05]
    a, b = max(lo_p[:, o].min(), hi_p[:, o].min()), min(lo_p[:, o].max(), hi_p[:, o].max())
    if a <= b:
        oc = 0.5 * (a + b)
    elif abs(a - b) <= 1.0:
        oc = 0.5 * (a + b)
    else:
        return None
    c1, c2 = np.zeros(2), np.zeros(2)
    c1[ax], c2[ax], c1[o], c2[o] = s.lo[ax], s.hi[ax], oc, oc
    zm = 0.5 * (s.z + s.zb)
    top, bot, up_ok, down_ok = s.z, s.zb, True, True
    for j, q in enumerate(secs):
        if j == k or len(q.pts) == 0 or q.lo[o] > oc + STRIP or q.hi[o] < oc - STRIP:
            continue
        Q = _band(q.outer, o, oc - STRIP, oc + STRIP)
        if not len(Q):
            continue
        out = bool((Q[:, ax] < s.lo[ax] - 0.1).any() or (Q[:, ax] > s.hi[ax] + 0.1).any())
        if j > k:
            top = max(top, q.z)
            up_ok = up_ok and not out
        else:
            bot = min(bot, q.zb)
            down_ok = down_ok and not out
    best = None
    for ok_, depth, how in ((up_ok, top - zm, FROM_TOP), (down_ok, zm - bot, FROM_BELOW)):
        if ok_ and depth <= JAW_OUT and (best is None or depth < best[0]):
            best = (depth, how, c1, c2)
    return best


def _reach_any(secs, k, ax):
    """Approche horizontale si les machoires atteignent les contacts, sinon par le dessus ou le dessous."""
    r = _reach(secs[k], ax)
    if r[0] <= JAW_OUT:
        return (r[0], APPROACH[(ax, r[1])], r[2], r[3])
    return _reach_v(secs, k, ax)


def _runs(items, key):
    """Groupes de couches consecutives ou key est vrai."""
    out, cur = [], []
    for s in items:
        if key(s) and (not cur or follows(cur[-1], s)):
            cur.append(s)
        else:
            if cur:
                out.append(cur)
            cur = [s] if key(s) else []
    if cur:
        out.append(cur)
    return out


def _zones(secs, ax):
    """Zones droites dans le sens ax : couches consecutives dont la largeur reste a 0,05 mm pres."""
    zones, cur = [], []
    for s in secs:
        if cur and follows(cur[-1], s) and abs(s.lo[ax] - cur[0].lo[ax]) <= FLAT_TOL \
                and abs(s.hi[ax] - cur[0].hi[ax]) <= FLAT_TOL:
            cur.append(s)
        else:
            if cur:
                zones.append(cur)
            cur = [s]
    if cur:
        zones.append(cur)
    return zones


def _hole_tracks(secs):
    """Trous droits : meme centre et meme largeur d'une couche a l'autre."""
    done, active = [], []
    for s in secs:
        found = []
        for P in s.holes:
            lo, hi = P.min(axis=0), P.max(axis=0)
            c, wd = (lo + hi) / 2.0, hi - lo
            if min(wd) < MIN_HOLE or max(wd) > CAPACITY:
                continue
            found.append((P, c, wd))
        nxt = []
        used = set()
        for tr in active:
            P0, c0, w0 = tr[-1][1:]
            hit = None
            for n, (P, c, wd) in enumerate(found):
                if n not in used and np.hypot(*(c - c0)) <= 0.3 and np.all(np.abs(wd - w0) <= FLAT_TOL) \
                        and follows(tr[-1][0], s):
                    hit = n
                    break
            if hit is None:
                done.append(tr)
            else:
                used.add(hit)
                tr.append((s,) + found[hit])
                nxt.append(tr)
        for n, f in enumerate(found):
            if n not in used:
                nxt.append([(s,) + f])
        active = nxt
    return done + active


def _has_island(s, P):
    """De la matiere de la coupe s se trouve a l'interieur du trou P (une colonne dans une boite)."""
    return any(Q is not P and inside(P, Q[0]) for Q in s.outer)


def _shifted(c, ax, off):
    q = np.array(c, dtype=float)
    q[1 - ax] += off
    return q


def _free_offset(s, P, ax, c, wd):
    """Decalage (perpendiculaire a ax) d'une ligne qui traverse tout le trou sans toucher l'ilot et garde
    la pleine largeur (trou a parois droites) : le milieu de l'ecart le plus large, ou None."""
    o = 1 - ax
    half = 0.5 * float(wd[o])
    islands = [Q for Q in s.outer if Q is not P and inside(P, Q[0])]
    ok = []
    for k in range(int(2 * half / 0.5) + 1):
        off = -half + 0.5 * k
        if abs(off) > half - 1.5:
            continue
        ch = chord(P, ax, _shifted(c, ax, off))
        if ch is None or abs((ch[1][ax] - ch[0][ax]) - wd[ax]) > FLAT_TOL:
            continue
        pts = [ch[0] + (ch[1] - ch[0]) * t for t in np.linspace(0.02, 0.98, 60)]
        if any(inside(Q, p) for Q in islands for p in pts):
            continue
        ok.append(off)
    if not ok:
        return None
    runs, cur = [], [ok[0]]
    for v in ok[1:]:
        if v - cur[-1] <= 0.51:
            cur.append(v)
        else:
            runs.append(cur)
            cur = [v]
    runs.append(cur)
    best = max(runs, key=lambda r: (r[-1] - r[0], -abs(0.5 * (r[0] + r[-1]))))
    # il faut de la place pour glisser les becs : 3 mm de positions libres, plus 1,5 mm de marge le long des
    # parois (version 0.17.7 : 5 mm avant ; la boite de 86 mm de la piece test laisse 5 mm entre elle et le
    # rond de 70, ou des becs de 2 a 3 mm d'epaisseur passent)
    if best[-1] - best[0] < 3.0:
        return None
    return 0.5 * (best[0] + best[-1])


def chord(P, ax, c):
    """Points ou la droite parallele a l'axe ax passant par c coupe le contour P : (min, max) ou None."""
    o = 1 - ax
    A, B = P, np.roll(P, -1, axis=0)
    t_den = B[:, o] - A[:, o]
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (c[o] - A[:, o]) / t_den
    hit = (t_den != 0) & (t >= 0) & (t < 1)
    if np.count_nonzero(hit) < 2:
        return None
    v = A[hit, ax] + t[hit] * (B[hit, ax] - A[hit, ax])
    lo, hi = np.zeros(2), np.zeros(2)
    lo[ax], hi[ax] = v.min(), v.max()
    lo[o] = hi[o] = c[o]
    return lo, hi


def _convex(P):
    Q = P[:: max(1, len(P) // 300)]
    hull = convex_hull([tuple(q) for q in Q.tolist()])
    if len(hull) < 3:
        return 0.0
    ha = abs(_area(np.asarray(hull)))
    return abs(_area(Q)) / ha if ha > 0 else 0.0


def candidates(secs, solid_frac, line_w):
    """Toutes les cotes mesurables de l'objet. solid_frac(li) : part des parois touchees par du plein."""
    if not secs:
        return []
    out = []
    first, last = secs[0], secs[-1]
    index = {id(q): i for i, q in enumerate(secs)}
    solid = lambda s: solid_frac(s.li) >= 0.5          # noqa: E731
    touched = lambda s: solid_frac(s.li) >= 0.05       # noqa: E731
    for ax, name in ((0, "X"), (1, "Y")):
        for zone in _zones(secs, ax):
            if zone[-1].z - zone[0].zb < ZONE_MIN:
                continue
            # partie creuse la plus haute de la zone, sans la premiere couche
            runs = [r for r in _runs(zone, lambda s: not touched(s) and s.li != first.li)
                    if r[-1].z - r[0].zb >= ZONE_MIN]
            if runs:
                run = max(runs, key=lambda r: r[-1].z - r[0].zb)
                za, zb = run[0].zb + BAND / 2.0, run[-1].z - BAND / 2.0
                zm = 0.5 * (za + zb)
                s = min(run, key=lambda q: abs(0.5 * (q.z + q.zb) - zm))
                r = _reach_any(secs, index[id(s)], ax)
                if r is not None:
                    out.append(Cand("ext", name, s, round(zm, 2), (round(za, 1), round(zb, 1)), (r[2], r[3]),
                                    r[1], float(s.hi[ax] - s.lo[ax])))
            # bords (version 0.10) : tout en bas (pied a coulisse a plat sur la table) et tout en haut
            # (dessus des machoires au ras du dessus), que des couches pleines touchent la paroi ou non.
            # La premiere couche, que la patte d'elephant d'Orca rentre, ne compte pas dans la zone droite.
            second = secs[1] if len(secs) > 1 else first
            for bord in ("bas", "haut", "bas2", "haut2"):
                if bord in ("bas", "bas2"):
                    if zone[0].li not in (first.li, second.li) or zone[-1].z < BAND + 0.5:
                        continue
                    if bord == "bas":
                        band = [q for q in zone if q.li != first.li and 0.5 * (q.z + q.zb) <= BAND]
                        plage = (0.0, BAND)
                    else:       # bout fin des machoires, 1 a 2 mm au-dessus du plateau
                        band = [q for q in zone if q.li != first.li and THIN[0] <= 0.5 * (q.z + q.zb) <= THIN[1]]
                        plage = THIN
                else:
                    if zone[-1].li != last.li or zone[0].zb > last.z - BAND - 0.5 or last.z < 2.0 * BAND + 1.0:
                        continue
                    if bord == "haut":
                        band = [q for q in zone if q.li != first.li and 0.5 * (q.z + q.zb) >= last.z - BAND]
                        plage = (round(last.z - BAND, 1), round(last.z, 1))
                    else:       # bout fin des machoires, 1 a 2 mm sous le dessus
                        band = [q for q in zone if THIN[0] <= last.z - 0.5 * (q.z + q.zb) <= THIN[1]]
                        plage = (round(last.z - THIN[1], 1), round(last.z - THIN[0], 1))
                if len(band) < 2:
                    continue
                s = band[len(band) // 2]
                r = _reach(s, ax)
                if r[0] <= JAW_OUT:
                    cd = Cand("ext", name, s, round(0.5 * (s.z + s.zb), 2), plage, (r[2], r[3]),
                              APPROACH[(ax, r[1])], float(s.hi[ax] - s.lo[ax]), bord=bord)
                    cd.band = band
                    out.append(cd)
    # trous droits ouverts en haut ou en bas
    tracks = [tr for tr in _hole_tracks(secs) if tr[-1][0].z - tr[0][0].zb >= ZONE_MIN]
    tracks.sort(key=lambda tr: -float(min(tr[0][3])))
    for tr in tracks[:12]:
        s0, s1 = tr[0][0], tr[-1][0]
        if _convex(tr[len(tr) // 2][1]) < 0.9:
            continue
        c, wd = tr[len(tr) // 2][2], tr[len(tr) // 2][3]
        probe = [c] + [c + np.array([dx, dy]) * wd * 0.35 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        # trou qui entoure de la matiere (boite autour d'une colonne, version 0.17) : les becs passent a
        # cote de l'ilot, sur une ligne decalee, et c'est la qu'il faut de la place au-dessus
        sm, Pm = tr[len(tr) // 2][0], tr[len(tr) // 2][1]
        shift = {}
        if _has_island(sm, Pm):
            for ax in (0, 1):
                off = _free_offset(sm, Pm, ax, c, wd)
                if off is not None:
                    shift[ax] = off
            if not shift:
                continue
            probe = []
            for ax, off in shift.items():
                ch = chord(Pm, ax, _shifted(c, ax, off))
                if ch is None:
                    continue
                u = (ch[1] - ch[0]) / max(1e-9, float(np.hypot(*(ch[1] - ch[0]))))
                probe += [ch[0] + 2.0 * u, ch[1] - 2.0 * u]
        free = lambda q: not any(q.material_at(p) for p in probe)      # noqa: E731
        # le pied a coulisse doit pouvoir descendre (ou monter) jusqu'au trou : rien au-dessus (au-dessous)
        top_open = all(free(q) for q in secs if q.li > s1.li)
        bot_open = all(free(q) for q in secs if q.li < s0.li)
        if top_open:
            target = s1.z - min(5.0, max(2.5, 0.5 * (s1.z - s0.zb)))
            depth_of = lambda q: s1.z - 0.5 * (q.z + q.zb)          # noqa: E731
            where = "en haut"
        elif bot_open:
            target = s0.zb + min(5.0, max(2.5, 0.5 * (s1.z - s0.zb)))
            depth_of = lambda q: 0.5 * (q.z + q.zb) - s0.zb         # noqa: E731
            where = "en dessous"
        else:
            continue
        pool = [t for t in tr if not touched(t[0]) and t[0].li != first.li and 2.0 <= depth_of(t[0]) <= JAW_IN - 2.0]
        if not pool:
            continue
        s, P, cc, wd = min(pool, key=lambda t: abs(0.5 * (t[0].z + t[0].zb) - target))
        zm = 0.5 * (s.z + s.zb)
        for ax, name in ((0, "X"), (1, "Y")):
            if shift and ax not in shift:
                continue
            # les becs se placent sur la plus grande largeur : elle doit passer par le centre du trou
            # (trou rond ou rectangulaire), sinon la lecture depend de la facon de tenir le pied a coulisse
            ch = chord(P, ax, _shifted(cc, ax, shift[ax]) if shift else cc)
            if ch is None or abs((ch[1][ax] - ch[0][ax]) - wd[ax]) > FLAT_TOL:
                continue
            cand = Cand("int", name, s, round(zm, 2), (round(zm - 1.0, 1), round(zm + 1.0, 1)),
                        ch, where, float(wd[ax]), hole=P)
            cand.depth = round(depth_of(s), 1)
            out.append(cand)
    # hauteur totale, dessus plat, si les machoires atteignent le dessus et le dessous (version 0.17.7 ; la
    # tige de profondeur a ete essayee par l'utilisateur et jugee pas fiable : 71,05 a 71,2 mm)
    if min(last.hi - last.lo) >= 6.0 and last.z <= CAPACITY and height_reach(secs) <= JAW_OUT:
        out.append(Cand("z", "Z", last, round(last.z, 2), (0.0, round(last.z, 1))))
    return out


def height_reach(secs):
    """Longueur de machoire qu'il faut pour lire la hauteur totale (version 0.17.7, demande de l'utilisateur :
    un pied a coulisse classique n'atteignait pas le haut de la colonne de la piece test). Le pied a coulisse
    est tenu debout a cote de la piece, la regle hors de son empreinte : la machoire du haut s'avance jusqu'au
    dessus, celle du bas jusqu'au dessous. On prend le cote d'approche le plus favorable."""
    full = [s for s in secs if len(s.pts)]
    if not full:
        return float("inf")
    lo = np.min([s.lo for s in full], axis=0)
    hi = np.max([s.hi for s in full], axis=0)
    first, last = full[0], full[-1]
    best = float("inf")
    for ax in (0, 1):
        for side in ("min", "max"):
            if side == "min":
                d = max(last.lo[ax] - lo[ax], first.lo[ax] - lo[ax])
            else:
                d = max(hi[ax] - last.hi[ax], hi[ax] - first.hi[ax])
            best = min(best, float(d))
    return best


def facet_loss(sec, q, ax):
    """Ce que la lecture perd au point de contact q quand la paroi y est une courbe faite de segments
    droits : le pied a coulisse se cale sur un plat, pas sur un sommet. 0 sur une face plate ou un coin.
    Sommet d'angle t entre deux segments de longueur s : fleche = s t / 8."""
    best = None
    for P in sec.outer:
        d = np.hypot(P[:, 0] - q[0], P[:, 1] - q[1])
        i = int(d.argmin())
        if best is None or d[i] < best[0]:
            best = (float(d[i]), P, i)
    if best is None or best[0] > 0.2:
        return 0.0
    _, P, i = best
    n = len(P)

    def step(sign):
        j = i
        for _ in range(n):
            j = (j + sign) % n
            v = P[j] - P[i]
            if math.hypot(v[0], v[1]) >= 0.05:
                return v
        return None
    a, b = step(-1), step(1)
    if a is None or b is None:
        return 0.0
    if min(abs(a[ax]), abs(b[ax])) <= 0.01:      # un segment est deja a plat contre la machoire
        return 0.0
    la, lb = math.hypot(a[0], a[1]), math.hypot(b[0], b[1])
    cosv = max(-1.0, min(1.0, -(a[0] * b[0] + a[1] * b[1]) / (la * lb)))
    turn = math.acos(cosv)
    if turn <= 0.0 or math.degrees(turn) > FACET_MAX:
        return 0.0
    return 0.125 * 0.5 * (la + lb) * turn


# ------------------------------------------------------------------ cote voulue (modele 3D)
def snap(v, step=0.1, tol=0.03):
    """Cote du modele probable : arrondie au dixieme si elle en est a 0,03 mm pres."""
    r = round(v / step) * step
    return round(r, 2) if abs(v - r) <= tol else round(v, 2)


def model_height(z_top, layer_h):
    """Hauteur du modele : le haut de la derniere couche depasse d'au plus une couche."""
    for step in (1.0, 0.5, 0.1):
        r = math.floor(z_top / step + 1e-9) * step
        if z_top - layer_h < r <= z_top + 1e-9:
            return round(r, 2)
    return round(z_top, 2)


# ------------------------------------------------------------------ choix (D-optimal)
def _matvec(C, a):
    return [sum(C[i][j] * a[j] for j in range(len(a))) for i in range(len(a))]


def select(cands, C, sig_read, sig_extra, n=MAX_ITEMS, must=("bas", "haut", "bas2", "haut2"), main=(), extra=()):
    """Choix glouton D-optimal : chaque cote prise reduit le plus le volume d'incertitude restant.
    must : une cote de chacun de ces bords est prise d'abord quand la piece en offre (le bas et le haut
    de la piece se mesurent toujours, version 0.10).
    main : cotes principales de la piece (version 0.16 : plus grande largeur, hauteur totale, plus grand
    trou), prises ensuite d'office ; les places qui restent vont aux cotes qui apprennent le plus.
    extra : autres cotes prises d'office apres les principales (piece test unique, version 0.17)."""
    C = [list(r) for r in C]
    chosen = []
    forced = [b for b in must if any(c.bord == b and c.row is not None for c in cands)]
    forced += [c for c in main if c.row is not None and c in cands]
    forced += [c for c in extra if c.row is not None and c in cands and c not in forced]
    for step_i in range(n):
        want = forced[step_i] if step_i < len(forced) else None
        best = None
        for c in cands:
            if c in chosen or c.row is None:
                continue
            if isinstance(want, Cand):
                if c is not want:
                    continue
            elif want and c.bord != want:
                continue
            # la cote a 1-2 mm du bord se prend dans le meme sens que celle du bord : les deux se comparent
            if want in ("bas2", "haut2"):
                mate = next((q for q in chosen if q.bord == want[:-1]), None)
                if mate is not None and c.axis != mate.axis and any(
                        q.bord == want and q.axis == mate.axis and q.row is not None for q in cands):
                    continue
            # une seule cote par bord : les autres places vont aux zones droites de la piece
            if c.bord and not want and any(q.bord == c.bord for q in chosen):
                continue
            # pas deux fois la meme cote (meme sorte, meme sens, a moins de 2 mm de hauteur)
            if not want and any(q.kind == c.kind and q.axis == c.axis and q.bord == c.bord
                                and abs(q.z - c.z) < 2.0 for q in chosen):
                continue
            Ca = _matvec(C, c.row)
            q = sum(a * b for a, b in zip(c.row, Ca))
            g = math.log1p(max(0.0, q) / c.s2)
            # deux fois la meme cote (meme sens, meme type, meme hauteur) n'apprend presque rien de plus
            if best is None or g > best[0] + 1e-12:
                best = (g, c, Ca, q)
        if best is None or (best[0] < 0.02 and not want):
            break
        g, c, Ca, q = best
        den = c.s2 + q
        red = [(Ca[i] ** 2 / den / C[i][i]) if C[i][i] > 0 else 0.0 for i in range(len(Ca))]
        c.gain = g
        c.why = [PARAMS[i] for i in sorted(range(len(red)), key=lambda i: -red[i]) if red[i] >= 0.08 and c.row[i]][:2]   # seulement ce que cette cote voit elle-meme
        if not c.why and c.bord:                                   # cote de bord prise d'office
            c.why = [{"bas": "pied", "haut": "tete", "bas2": "pied2", "haut2": "tete2"}[c.bord]]
        c.main = c in main
        chosen.append(c)
        C = [[C[i][j] - Ca[i] * Ca[j] / den for j in range(len(Ca))] for i in range(len(Ca))]
    return chosen


def piece_cotes(cands, main=()):
    """Piece test unique (version 0.17) : une cote par taille d'etage (100, 70, 45, 30, 15) et par taille de
    trou (10, 8), en X et en Y tour a tour pour apprendre aussi les deux axes, puis la hauteur totale."""
    ok = [c for c in cands if c.row is not None and not c.bord]
    out = []
    for kind in ("ext", "int"):
        sizes = sorted({round(c.Vc) for c in ok if c.kind == kind}, reverse=True)
        for i, v in enumerate(sizes):
            if any(m.kind == kind and round(m.Vc) == v for m in main):
                continue                   # deja pris comme cote principale
            same = [c for c in ok if c.kind == kind and round(c.Vc) == v]
            ax = "XY"[i % 2]               # le plus grand en X, comme la cote principale : pas de doublon
            pick = [c for c in same if c.axis == ax] or same
            out.append(pick[len(pick) // 2])
    out += [c for c in ok if c.kind == "z"][:1]
    return out


# ------------------------------------------------------------------ dessin
def main_cotes(cands):
    """Cotes principales d'une piece, celles qu'on mesure d'instinct (version 0.16) : la plus grande
    largeur exterieure en X et en Y (une seule si elles sont egales, comme le diametre d'un rond), la
    hauteur totale et le plus grand trou."""
    ok = [c for c in cands if c.row is not None]
    out = []
    ext = {ax: max((c for c in ok if c.kind == "ext" and not c.bord and c.axis == ax), key=lambda c: c.V,
                   default=None) for ax in "XY"}
    if ext["X"] is not None:
        out.append(ext["X"])
    if ext["Y"] is not None and (ext["X"] is None or abs(ext["Y"].V - ext["X"].V) >= 0.5):
        out.append(ext["Y"])
    out += [c for c in ok if c.kind == "z"][:1]
    hole = max((c for c in ok if c.kind == "int"), key=lambda c: (c.V, c.axis == "X"), default=None)
    if hole is not None:
        out.append(hole)
    return out


def _rdp(P, tol):
    """Simplification d'un contour (Douglas-Peucker), pour le dessin."""
    if len(P) <= 4:
        return P
    keep = np.zeros(len(P), dtype=bool)
    keep[0] = keep[-1] = True
    stack = [(0, len(P) - 1)]
    while stack:
        a, b = stack.pop()
        if b <= a + 1:
            continue
        A, B = P[a], P[b]
        d = B - A
        L = math.hypot(d[0], d[1])
        seg = P[a + 1:b]
        if L < 1e-9:
            dist = np.hypot(seg[:, 0] - A[0], seg[:, 1] - A[1])
        else:
            dist = np.abs(d[0] * (seg[:, 1] - A[1]) - d[1] * (seg[:, 0] - A[0])) / L
        i = int(dist.argmax())
        if dist[i] > tol:
            m = a + 1 + i
            keep[m] = True
            stack += [(a, m), (m, b)]
    return P[keep]


def _loop_out(P):
    tol = 0.05
    Q = _rdp(P, tol)
    while len(Q) > LOOP_PTS:
        tol *= 2
        Q = _rdp(P, tol)
    return [[round(float(x), 2), round(float(y), 2)] for x, y in Q]


def _silhouette(secs):
    """Vue de face et de cote : [z bas, z haut, x min, x max, y min, y max] par couche (simplifie)."""
    rows = [[round(s.zb, 2), round(s.z, 2)] + [round(float(v), 2) for v in (s.lo[0], s.hi[0], s.lo[1], s.hi[1])]
            for s in secs]
    if len(rows) <= SIL_MAX:
        return rows
    out = [rows[0]]
    for r in rows[1:]:
        p = out[-1]
        if max(abs(r[i] - p[i]) for i in range(2, 6)) > 0.15:
            out.append(r)
        else:
            p[1] = r[1]           # meme largeur : la ligne precedente monte jusqu'ici
    while len(out) > SIL_MAX:     # encore trop : on fusionne les plus petites marches
        i = min(range(1, len(out)), key=lambda i: max(abs(out[i][j] - out[i - 1][j]) for j in range(2, 6)))
        prev = out[i - 1]
        prev[1] = out[i][1]
        for j, f in ((2, min), (3, max), (4, min), (5, max)):
            prev[j] = f(prev[j], out[i][j])
        del out[i]
    return out


def _profile(secs):
    """Vue de face fidele (version 0.16) : par couche, les intervalles en X occupes par la matiere (un par
    contour exterieur, fusionnes s'ils se chevauchent), [z bas, z haut, [[x min, x max], ...]]. Les morceaux
    separes (pieds, cones) restent separes, au lieu d'une seule enveloppe."""
    rows = []
    for s in secs:
        iv = sorted([float(P[:, 0].min()), float(P[:, 0].max())] for P in s.outer)
        merged = []
        for a, b in iv:
            if merged and a <= merged[-1][1] + 0.3:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        zb = s.prev_z if (s.prev_z is not None and s.z - s.prev_z < 1.0) else s.zb
        rows.append([zb, s.z, merged])

    def diff(r, q):
        if len(r[2]) != len(q[2]):
            return float("inf")
        return max(max(abs(a[0] - b[0]), abs(a[1] - b[1])) for a, b in zip(r[2], q[2]))

    def union(r, q):
        iv = sorted(r[2] + q[2])
        out = []
        for a, b in iv:
            if out and a <= out[-1][1] + 0.3:
                out[-1][1] = max(out[-1][1], b)
            else:
                out.append([a, b])
        return [r[0], q[1], out]

    out = []
    for r in rows:
        if out and diff(out[-1], r) <= 0.15 and abs(r[0] - out[-1][1]) < 1e-6:
            out[-1][1] = r[1]
        else:
            out.append(r)
    while len(out) > SIL_MAX:
        i = min(range(1, len(out)), key=lambda i: (diff(out[i - 1], out[i]), out[i][1] - out[i][0]))
        out[i - 1:i + 1] = [union(out[i - 1], out[i])]
    return [[round(r[0], 2), round(r[1], 2), [[round(a, 2), round(b, 2)] for a, b in r[2]]] for r in out]


def _bands(secs, solid_frac):
    out = []
    for run in _runs(secs, lambda s: solid_frac(s.li) >= 0.5):
        out.append([round(run[0].zb, 2), round(run[-1].z, 2)])
    return out


_WHERE = {"bas": N_("tout en bas"), "haut": N_("tout en haut"), "bas2": N_("près du bas"),
          "haut2": N_("sous le dessus")}


def _conseil(c):
    if c.kind == "z":
        return T("Hauteur totale : jauge de profondeur ou mâchoires, en 4 points du dessus plat ; note la moyenne.")
    if c.kind == "int":
        how = (T("pièce retournée, ") if c.approach == "en dessous" else "")
        return (T("Becs intérieurs dans le trou, %sà environ %s mm de son ouverture (%s), dans le sens %s.")
                % (how, _fr(c.depth, "%.0f"), T(c.approach), c.axis))
    if c.bord == "bas":
        return (T("Tout en bas : pièce et pied à coulisse posés à plat sur la table, mâchoires amenées %s, dans le sens %s.")
                % (T(c.approach), c.axis))
    if c.bord == "bas2":
        return (T("Juste au-dessus du bas : avec le bout fin des mâchoires, 1 à 2 mm au-dessus de la table (au-dessus"
                " du bord du bas, sans le toucher), mâchoires amenées %s, dans le sens %s.") % (T(c.approach), c.axis))
    if c.bord == "haut2":
        return (T("Juste sous le dessus : avec le bout fin des mâchoires, 1 à 2 mm sous le dessus de la pièce (sous"
                " le bord du haut, sans le toucher), mâchoires amenées %s, dans le sens %s.") % (T(c.approach), c.axis))
    if c.bord == "haut":
        return (T("Tout en haut : dessus des mâchoires au ras du dessus de la pièce, mâchoires amenées %s, dans le"
                " sens %s.") % (T(c.approach), c.axis))
    return (T("Mâchoires extérieures entre %s et %s mm du plateau (n'importe où dans cette bande), amenées %s,"
            " dans le sens %s.") % (_fr(c.plage[0], "%.0f"), _fr(c.plage[1], "%.0f"), T(c.approach), c.axis))


def _fr(v, fmt="%.1f"):
    return i18n_num(v, fmt)


def _label(c):
    if c.kind == "z":
        return T("Hauteur totale")
    if c.kind == "int":
        return T("Trou, sens %s, à %s mm") % (c.axis, _fr(c.z))
    if c.bord == "bas2":
        return T("Juste au-dessus du bas (1 à 2 mm de la table), sens %s") % c.axis
    if c.bord == "haut2":
        return T("Juste sous le dessus (1 à 2 mm plus bas), sens %s") % c.axis
    if c.bord:
        return (T("Tout en bas (pied de la pièce), sens %s") if c.bord == "bas"
                else T("Tout en haut (au ras du dessus), sens %s")) % c.axis
    return T("Extérieur, sens %s, à %s mm") % (c.axis, _fr(c.z))


class _View:
    """Une cote du dessin enregistre, vue comme un candidat par _label et _conseil."""

    def __init__(self, d):
        self.kind, self.axis, self.bord = d.get("kind"), d.get("sens"), d.get("bord")
        self.z, self.depth = d.get("z") or 0.0, d.get("depth") or 0.0
        self.approach, self.plage = d.get("approche") or "", d.get("plage") or (0.0, 0.0)


def localize(d):
    """Textes d'une cote d'un plan enregistre, refaits dans la langue courante (un plan garde les textes
    de la langue de son export ; ceux d'avant la 0.13 n'ont pas de quoi les refaire : inchanges)."""
    if not isinstance(d, dict) or d.get("kind") not in ("z", "int", "ext") or not d.get("why"):
        return d
    v = _View(d)
    why = [T(WHY[p]) for p in d["why"] if p in WHY] or [T(WHY["k"])]
    return dict(d, libelle=_label(v), conseil=_conseil(v), ou=T(_WHERE.get(v.bord) or "") or None,
                raison=_reason(d.get("main"), why))


def _reason(main, why):
    txt = T("Apprend surtout ") + T(" et ").join(why) + "."
    return (T("Cote principale de la pièce. ") + txt) if main else txt


# ------------------------------------------------------------------ point d'entree
def plan_object(name, secs, cands, sim, k, c, eps_orca, eta, first_li, written, walls, C, sig_read, sig_extra,
                comp, line_w, layer_h, f_z, e_app_z):
    """Plan d'un objet : (cotes pour le journal, dessin pour l'onglet), ou (None, None)."""
    if not cands:
        return None, None
    pts = []
    for cd in cands:
        if cd.contacts is not None:
            for P in cd.contacts:
                pts.append([P[0], P[1], cd.z])
    u = D = ok = None
    if pts:
        u, D, ok = sim.basis(np.asarray(pts, dtype=float))
    j = 0
    keep = []
    for cd in cands:
        if cd.kind == "z":
            cd.V = model_height(cd.z, layer_h)
            cd.f, cd.d = float(f_z), 0.0
            cd.e_app = float(e_app_z)
            cd.row = [0.0, 0.0, 0.0, 1.0 / cd.V, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -cd.f]
            cd.s2 = (sig_read ** 2 / 3.0 + sig_extra ** 2) / cd.V ** 2
            keep.append(cd)
            continue
        i1, i2 = j, j + 1
        j += 2
        if not (ok[i1] and ok[i2]) or cd.Vc <= 0:
            continue
        ax = 0 if cd.axis == "X" else 1
        e = np.zeros(3)
        e[ax] = 1.0
        cd.f = float(-np.dot(u[i2] - u[i1], e) / cd.Vc)
        cd.d = float(-np.dot(D[i2] - D[i1], e) / cd.Vc)
        cd.w = 1 if cd.sec.li in written else 0
        cd.e_app = (k * cd.f + c * cd.d) if cd.w else eps_orca
        wp = (walls.get(cd.sec.li) or {}).get(name)
        # poussee du plein (contact direct, derriere des parois), pied et haut de la piece a ce point
        eta1, eta2, foot, top, curve, foot2, top2, r_min = ((tuple(eta) + (0.0,) * 7)[:8] if isinstance(eta, tuple)
                                                            else (eta, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0))
        cd.bu, cd.bu2 = wp.unit_near(np.asarray(cd.contacts), r=1.0) if wp is not None else (0.0, 0.0)
        on = bool(cd.w) and cd.sec.li != first_li
        cd.bapp = (eta1 * cd.bu + eta2 * cd.bu2) if on else 0.0
        cd.g = foot_shape(max(0.0, 0.5 * (cd.sec.z + cd.sec.zb))) if cd.sec.li != first_li else 0.0
        cd.gapp = (foot * cd.g + foot2 * under(cd.g)) if on else 0.0
        cd.gt = wp.top_near(np.asarray(cd.contacts), r=1.0) if (wp is not None and cd.sec.li != first_li) else 0.0
        cd.tapp = (top * cd.gt + top2 * under(cd.gt)) if on else 0.0
        if cd.band:
            # cote d'un bord : la lecture est la couche la plus large de la bande ; chaque couche garde ce
            # qui la fait deborder (plein, pied, haut) et ce que le plugin y a deja rentre
            cd.layers = []
            ztop = secs[-1].z
            for q in cd.band:
                wq = (walls.get(q.li) or {}).get(name)
                b1, b2 = wq.unit_near(np.asarray(cd.contacts), r=1.0) if wq is not None else (0.0, 0.0)
                mid = 0.5 * (q.z + q.zb)
                gq = foot_shape(max(0.0, mid))
                tq = wq.top_near(np.asarray(cd.contacts), r=1.0) if wq is not None else 0.0
                if wq is None and cd.bord in ("haut", "haut2"):
                    tq = top_shape(ztop - mid)
                oq = 1.0 if (q.li in written) else 0.0
                cd.layers.append([round(q.z, 3), round(b1, 4), round(b2, 4), round(gq, 4), round(tq, 4),
                                  round(oq * (eta1 * b1 + eta2 * b2 + foot * gq + top * tq + foot2 * under(gq)
                                              + top2 * under(tq)), 4)])
            if cd.bord in ("bas2", "haut2"):   # couche ou la part « juste sous le bord » est la plus forte
                cd.g = max((r_[3] for r_ in cd.layers), key=under)
                cd.gt = max((r_[4] for r_ in cd.layers), key=under)
            else:
                cd.g = max(r_[3] for r_ in cd.layers)
                cd.gt = max(r_[4] for r_ in cd.layers)
        if cd.kind == "ext":
            cd.flat = sum(facet_loss(cd.sec, P, ax) for P in cd.contacts)
        # paroi courbe aux points de contact : la lecture perd courbe x (1/R1 + 1/R2), dehors comme dans un trou
        loops = cd.sec.outer if cd.kind == "ext" else cd.sec.holes
        cd.kap = sum(curves.kappa_at(loops, P) for P in cd.contacts)
        cd.capp = curve * (min(cd.kap, 2.0 / r_min) if r_min else cd.kap) if on else 0.0
        sign = 1.0 if cd.kind == "ext" else -1.0
        surf = cd.Vc + sign * line_w
        cd.V = snap((surf - 2.0 * comp[cd.kind]) / (1.0 + eps_orca))
        if cd.kind == "ext" and not (MIN_DIM <= cd.V <= CAPACITY):
            continue
        if cd.kind == "int" and not (MIN_HOLE <= cd.V <= CAPACITY):
            continue
        cd.row = [sign * 2.0 / cd.V, 1.0 if ax == 0 else 0.0, 1.0 if ax == 1 else 0.0, 0.0,
                  sign * 2.0 * cd.bu / cd.V, sign * 2.0 * cd.g / cd.V, sign * 2.0 * cd.gt / cd.V, -cd.kap / cd.V,
                  sign * 2.0 * under(cd.g) / cd.V, sign * 2.0 * under(cd.gt) / cd.V, -cd.f, -cd.d, 0.0]
        noise = sig_read * (HOLE_NOISE if cd.kind == "int" else 1.0)
        cd.s2 = (noise ** 2 / 3.0 + sig_extra ** 2) / cd.V ** 2
        keep.append(cd)
    n_max = single_piece.MAX_ITEMS if single_piece.is_piece(name) else MAX_ITEMS   # piece test unique : 12 cotes
    main = main_cotes(keep)
    extra = piece_cotes(keep, main) if single_piece.is_piece(name) else ()
    chosen = select(keep, C, sig_read, sig_extra, n=n_max, main=main, extra=extra)
    if not chosen:
        return None, None
    # du bas vers le haut : tout en bas, juste au-dessus, zones droites, juste sous le dessus, tout en haut
    rank = {"bas": -2e6, "bas2": -1e6, "haut2": 1e6, "haut": 2e6}
    chosen.sort(key=lambda q: (q.kind == "z", rank.get(q.bord, 0.0) + q.z))
    items, draw_items = [], []
    for n, cd in enumerate(chosen):
        ident = IDS[n]
        why = [T(WHY[p]) for p in cd.why] or [T(WHY["k"])]
        items.append({"id": ident, "sens": cd.axis, "cote": "int" if cd.kind == "int" else "ext",
                      "z": cd.z if cd.kind != "z" else None, "V": cd.V, "f": round(cd.f, 7), "d": round(cd.d, 7),
                      "e_app": round(cd.e_app, 7), "w": cd.w, "bu": round(cd.bu, 4), "bapp": round(cd.bapp, 4),
                      "bu2": round(cd.bu2, 4), "g": round(cd.g, 4), "gapp": round(cd.gapp, 4),
                      "gt": round(cd.gt, 4), "tapp": round(cd.tapp, 4),
                      "bord": cd.bord})
        if cd.layers:
            items[-1]["couches"] = cd.layers
        if cd.flat >= 0.002:
            items[-1]["plat"] = round(cd.flat, 4)
        if cd.kind != "z":
            items[-1]["kap"] = round(cd.kap, 5)
            items[-1]["capp"] = round(cd.capp, 4)
        d = {"id": ident, "sens": cd.axis, "cote": items[-1]["cote"], "z": cd.z, "plage": list(cd.plage),
             "bord": cd.bord, "ou": T(_WHERE.get(cd.bord) or "") or None, "voulue": cd.V, "libelle": _label(cd), "conseil": _conseil(cd),
             "raison": _reason(cd.main, why), "gain": round(cd.gain, 3), "main": bool(cd.main),
             # de quoi refaire les textes dans une autre langue (localize)
             "kind": cd.kind, "why": list(cd.why) or ["k"], "depth": getattr(cd, "depth", 0.0)}
        if cd.kind != "z":
            s = cd.sec
            d["coupe"] = {"ext": [_loop_out(P) for P in s.outer[:8]], "int": [_loop_out(P) for P in s.holes[:16]]}
            d["contacts"] = [[round(float(P[0]), 2), round(float(P[1]), 2)] for P in cd.contacts]
            d["approche"] = cd.approach
        draw_items.append(d)
    lo = np.min([s.lo for s in secs], axis=0)
    hi = np.max([s.hi for s in secs], axis=0)
    drawing = {"vue": [round(float(lo[0]), 2), round(float(hi[0]), 2), round(float(lo[1]), 2),
                       round(float(hi[1]), 2), round(secs[-1].z, 2)],
               "silhouette": _silhouette(secs), "profil": _profile(secs), "items": draw_items}
    return items, drawing


COPY_TOL = 0.1      # mm : deux copies identiques ont les memes coupes a ce jeu pres (version 0.17.4)


def model_name(raw):
    """Nom du modele tel qu'Orca l'affiche : sans le suffixe _id_0_copy_0 du G-code."""
    return re.sub(r"(_id_\d+)?(_copy_\d+)?$", "", str(raw or "").strip()) or str(raw or "").strip()


def shape_key(secs):
    """Forme d'une piece, independante de sa place sur le plateau : par coupe, hauteur, largeurs en X et Y
    et decalage par rapport au coin de la piece."""
    lo = np.min([s.lo for s in secs], axis=0)
    return np.array([[s.z, s.hi[0] - s.lo[0], s.hi[1] - s.lo[1], s.lo[0] - lo[0], s.lo[1] - lo[1], len(s.holes)]
                     for s in secs], dtype=float)


def same_shape(a, b, tol=COPY_TOL):
    return a.shape == b.shape and bool(np.all(np.abs(a - b) <= tol + 1e-9))


def compute(doc, ana, scan, sim, k, c, eps_orca, eta, written, walls, cal, filament, family, inp, e_app_z=0.0,
            test_key="orca_thermal_tour", skipped=None):
    """Plans de toutes les pieces de l'export (sauf la piece test) : ({objet: cotes}, {objet: dessin}).

    Version 0.17.4 :
      - plusieurs copies identiques du meme modele (meme nom dans Orca, memes coupes a COPY_TOL pres) :
        un seul plan, celui de la premiere ; son dessin note le nombre de copies (« copies ») ;
      - une piece sans aucun endroit mesurable au pied a coulisse n'a pas de plan ; son nom est ajoute a
        skipped (liste) pour le rapport. Elle est corrigee comme les autres."""
    if np is None or sim is None:
        return {}, {}
    pos, nature = scan
    obj_of, type_of = ana.object_of_line, ana.type_of_line
    first_li = next((L.index for L in doc.layers if ana.layers[L.index].objects), None)
    C = cal.reduced(filament, family)
    comp = {"ext": getattr(inp, "xy_contour", 0.0) or 0.0, "int": getattr(inp, "xy_hole", 0.0) or 0.0}
    line_w = doc.setting("outer_wall_line_width", 0.0, float) or doc.setting("line_width", 0.0, float) or 0.42
    if line_w > 3.0 or line_w <= 0:
        line_w = 0.42
    layer_h = doc.setting("layer_height", 0.2, float) or 0.2
    f_z = getattr(sim, "f_z", 0.0)
    journal, drawings = {}, {}
    shapes = []             # (nom du modele, forme, objet dont le plan sert) des pieces deja vues
    for name in sorted(ana.objects):
        if test_key in name.lower():
            continue
        secs = sections(doc, ana, pos, nature, type_of, obj_of, name)
        if not secs:
            if skipped is not None:
                skipped.append(model_name(name))
            continue
        key = shape_key(secs)
        twin = next((o for m, sh, o in shapes if m == model_name(name) and same_shape(sh, key)), None)
        if twin is not None:
            if twin in drawings:
                drawings[twin]["copies"] = drawings[twin].get("copies", 1) + 1
            continue

        def frac(li, name=name):
            wp = (walls.get(li) or {}).get(name)
            return wp.fraction if wp is not None else 0.0
        cands = candidates(secs, frac, line_w)
        items, drawing = plan_object(name, secs, cands, sim, k, c, eps_orca, eta, first_li, written, walls, C,
                                     cal.sigma_read, cal.sigma_extra, comp, line_w, layer_h, f_z, e_app_z)
        shapes.append((model_name(name), key, name))
        if items:
            drawing["pleines"] = _bands(secs, frac)
            journal[name] = items
            drawings[name] = drawing
        elif skipped is not None:
            skipped.append(model_name(name))
    return journal, drawings


# ------------------------------------------------------------------ fichier des dessins
def plans_path(journal_path):
    return os.path.join(os.path.dirname(os.path.abspath(journal_path)), PLANS_NAME) if journal_path else None


def load_plans(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        plans = data.get("plans") if isinstance(data, dict) else None
        return [p for p in plans if isinstance(p, dict)] if isinstance(plans, list) else []
    except (OSError, ValueError):
        return []


def drop_plans(path, entry_id):
    """Retire les dessins d'un export (impression annulee, retiree des listes de l'onglet)."""
    if not path or not os.path.exists(path):
        return False
    plans = load_plans(path)
    keep = [p for p in plans if p.get("id") != entry_id]
    if len(keep) == len(plans):
        return False
    tmp = path + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"version": 1, "plans": keep}, f, ensure_ascii=False, separators=(",", ":"))
        os.replace(tmp, path)
        return True
    except OSError:
        return False


def save_plans(path, entry_id, date, drawings):
    """Ajoute les dessins d'un export (les PLANS_MAX plus recents sont gardes)."""
    if not path or not drawings:
        return
    plans = [p for p in load_plans(path) if p.get("id") != entry_id]
    plans.append({"id": entry_id, "date": date, "objets": drawings})
    plans = plans[-PLANS_MAX:]
    tmp = path + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"version": 1, "plans": plans}, f, ensure_ascii=False, separators=(",", ":"))
        os.replace(tmp, path)
    except OSError:
        pass
