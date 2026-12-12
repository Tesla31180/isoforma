"""Couches pleines : le remplissage plein pousse les parois (section 14 du document de conception).

Constat sur la premiere piece test (2026-12-05) : les 3 couches pleines du bas et les 3 du haut
sortent plus larges que la partie creuse, d'environ 0,05 mm par cote. Dans une couche pleine, le
remplissage est pose apres les parois et les chevauche (reglages infill_wall_overlap et
top_bottom_infill_wall_overlap d'Orca) : la matiere en trop pousse la paroi vers le dehors de la
matiere (vers l'exterieur pour un contour, vers le centre pour un trou).

Poussee prevue en un point de paroi : eta x chevauchement x largeur du trait plein voisin. eta (part
du chevauchement qui pousse vraiment la paroi) est un reglage d'imprimante appris des mesures des
bords de la piece test (a priori 0,5 +/- 0,5, model/calibration.py). Si le remplissage est imprime
avant les parois (is_infill_first), la poussee prevue est divisee par deux.

Correction (actions/displace_layers.py) : chaque point de la couche proche d'une paroi touchee par du
remplissage plein est deplace vers l'interieur de la matiere de la poussee prevue. Les bouts des
traits de remplissage suivent leur paroi : le chevauchement reste celui d'Orca. La premiere couche
est laissee a la compensation de patte d'elephant d'Orca.

Version 0.8.2 (deuxieme piece test, section 15 du document de conception) :
  * Nombre de parois. La poussee depend de ce qui separe le remplissage plein de la surface. Avec une
    seule paroi (couche du dessus quand Orca n'y met qu'une paroi), le plein pousse directement la
    paroi de surface : reglage eta. Derriere une paroi interieure (2 parois), celle-ci encaisse
    l'essentiel : reglage a part eta2, a priori faible. Derriere 2 parois interieures ou plus, il ne
    reste presque rien (eta2 x WALL_DAMP par paroi en plus). Le nombre de parois est compte a chaque
    point de la paroi de surface, a partir des traits « Inner wall » du G-code.
  * Pied de la piece. Les premiers millimetres au-dessus du plateau sortent plus larges (la matiere
    reste chaude et tenue par le plateau) : debord beta x foot_shape(z), courbe douce qui s'efface en
    FOOT_LEN, appris de la mesure a plat sur la table. La premiere couche reste a Orca.
"""
import math

from .analysis import is_support

try:                      # NumPy sert a la correction ; les reglages et l'apprentissage s'en passent
    import numpy as np
except ImportError:       # pragma: no cover
    np = None

SOLID_TYPES = {"Internal solid infill", "Solid infill", "Top surface", "Bottom surface",
               "Bridge", "Internal Bridge", "Internal bridge"}
SURFACE_TYPES = {"Top surface", "Bottom surface"}
SKIN_TYPES = {"Outer wall", "Overhang wall"}      # paroi qui fait la surface (contours et trous)
INNER_TYPES = {"Inner wall"}                      # parois interieures : elles encaissent la poussee
WALL_DAMP = 0.3           # part de la poussee qui passe chaque paroi interieure au-dela de la premiere
FOOT_LEN = 1.8            # mm : hauteur sur laquelle le debord du pied s'efface (2e piece test)
TOP_LEN = 1.8             # mm : profondeur sur laquelle le debord du haut s'efface (3 pieces test)
COVER_R = 0.8             # mm : une paroi continue au-dessus si de la matiere s'y trouve a moins de ca
TOP_DEEP = 4.0            # mm : au-dela de cette epaisseur de matiere au-dessus, plus aucun debord du haut
FOOT_MIN = 0.02           # en dessous de cette part du debord, la couche n'est plus touchee
STEP_MM = 0.4             # pas d'echantillonnage des traits
FADE_MM = 1.0             # au-dela de la bande des parois, la correction s'eteint sur cette distance
DEFAULT_UNIT = 0.06       # mm par unite de reglage, plein interieur des anciens exports (15 % d'un trait de 0,4 mm)
DEFAULT_UNIT_TOP = 0.04   # idem pour la couche du dessus (10 % d'un trait de 0,4 mm)


def _width(doc, key, nozzle, default):
    """Largeur de trait d'un reglage : en mm, ou en % du diametre de buse ; defaut si vide ou 0."""
    raw = (doc.settings.get(key) or "").strip().strip('"').split(",")[0].strip()
    if not raw:
        return default
    try:
        v = float(raw[:-1]) / 100.0 * nozzle if raw.endswith("%") else float(raw)
    except ValueError:
        return default
    return v if 0.05 < v < 3.0 else default


def _fraction(doc, key, default):
    v = doc.setting(key, None, float)
    if v is None:
        return default
    return max(0.0, min(1.0, v / 100.0 if v > 1.0 else v))


class SolidSettings:
    """Reglages d'Orca utiles a la poussee des couches pleines, lus dans le G-code."""

    def __init__(self, doc=None):
        get = (lambda k, d, c=float: doc.setting(k, d, c)) if doc is not None else (lambda k, d, c=float: d)
        nozzle = get("nozzle_diameter", 0.4) or 0.4
        if doc is not None:
            line = _width(doc, "line_width", nozzle, nozzle)
            self.ov_in = _fraction(doc, "infill_wall_overlap", 0.15)
            self.ov_tb = _fraction(doc, "top_bottom_infill_wall_overlap", self.ov_in)
            self.w_solid = _width(doc, "internal_solid_infill_line_width", nozzle, line)
            self.w_top = _width(doc, "top_surface_line_width", nozzle, line)
            self.w_wall = max(_width(doc, "outer_wall_line_width", nozzle, line),
                              _width(doc, "inner_wall_line_width", nozzle, line))
        else:
            self.ov_in, self.ov_tb = 0.15, 0.10
            self.w_solid = self.w_top = self.w_wall = 0.4
        self.loops = max(1, int(get("wall_loops", 2) or 2))
        self.infill_first = bool(get("is_infill_first", False, bool))
        self.band = self.loops * self.w_wall + 0.5 * max(self.w_solid, self.w_top) + 0.3
        # distance (axe de la paroi de surface -> trait plein le plus proche) attendue derriere une
        # paroi interieure, et pas entre deux parois interieures : servent a compter les parois
        self.d_two = self.w_wall + 0.25
        self.wall_step = max(0.2, self.w_wall - 0.05)

    def unit(self, typ):
        """Poussee (mm) par unite d'eta d'un trait plein de ce type contre une paroi."""
        u = self.ov_tb * self.w_top if typ in SURFACE_TYPES else self.ov_in * self.w_solid
        return u * (0.5 if self.infill_first else 1.0)


def foot_shape(z):
    """Part du debord du pied a la hauteur z (milieu de la couche, mm) : 1 au plateau, courbe douce."""
    g = math.exp(-(max(0.0, z) / FOOT_LEN) ** 2)
    return g if g >= FOOT_MIN else 0.0


def under(g):
    """Part « juste sous le bord » d'une courbe de pied ou de haut (version 0.11) : g est la valeur de
    foot_shape ou de top_shape ; g ** 4 est la meme courbe deux fois plus courte (0,9 mm : les couches
    pleines du bord). La difference est nulle au ras du bord, maximale vers 1,1 mm (0,47) et s'efface
    comme la courbe longue : c'est la zone que le reglage pied2 ou tete2 corrige en plus ou en moins."""
    return g - g ** 4


def top_shape(d):
    """Part du debord du haut a la profondeur d sous le dessus de la piece (milieu de la couche, mm) :
    1 au ras du dessus, courbe douce (la meme que le pied, retournee)."""
    g = math.exp(-(max(0.0, d) / TOP_LEN) ** 2)
    return g if g >= FOOT_MIN else 0.0


# ------------------------------------------------------------------ geometrie
def sample(segs, step=STEP_MM):
    """segs : [(x0, y0, x1, y1, valeur)] -> points (N, 2) et valeurs (N,), un point tous les step mm."""
    if not segs:
        return np.zeros((0, 2)), np.zeros(0)
    a = np.asarray(segs, dtype=float)
    L = np.hypot(a[:, 2] - a[:, 0], a[:, 3] - a[:, 1])
    n = np.maximum(1, np.ceil(L / step).astype(int))
    idx = np.repeat(np.arange(len(a)), n)
    k = np.arange(int(n.sum())) - np.repeat(np.cumsum(n) - n, n)
    t = (k + 0.5) / n[idx]
    pts = a[idx, :2] + (a[idx, 2:4] - a[idx, :2]) * t[:, None]
    return pts, a[idx, 4]


def pairs(P, Q, r):
    """Indices (i, j) des couples |P_i - Q_j| <= r (grille de pas r, sans boucle sur les points)."""
    empty = (np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64))
    if len(P) == 0 or len(Q) == 0 or r <= 0:
        return empty
    pk = np.floor(P / r).astype(np.int64)
    qk = np.floor(Q / r).astype(np.int64)
    lo = np.minimum(pk.min(axis=0), qk.min(axis=0)) - 2
    pk -= lo
    qk -= lo
    width = int(max(pk[:, 1].max(), qk[:, 1].max())) + 3
    keyq = qk[:, 0] * width + qk[:, 1]
    order = np.argsort(keyq, kind="stable")
    ks = keyq[order]
    I, J = [], []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            kp = (pk[:, 0] + dx) * width + (pk[:, 1] + dy)
            a = np.searchsorted(ks, kp, "left")
            cnt = np.searchsorted(ks, kp, "right") - a
            tot = int(cnt.sum())
            if tot == 0:
                continue
            ii = np.repeat(np.arange(len(P)), cnt)
            within = np.arange(tot) - np.repeat(np.cumsum(cnt) - cnt, cnt)
            jj = order[np.repeat(a, cnt) + within]
            d = P[ii] - Q[jj]
            keep = (d * d).sum(axis=1) <= r * r
            I.append(ii[keep])
            J.append(jj[keep])
    if not I:
        return empty
    return np.concatenate(I), np.concatenate(J)


def nearest(P, Q, r):
    """Pour chaque point de P : (indice du plus proche de Q a moins de r, distance), -1 si aucun."""
    idx = np.full(len(P), -1, dtype=np.int64)
    dist = np.full(len(P), np.inf)
    i, j = pairs(P, Q, r)
    if len(i):
        d = np.hypot(P[i, 0] - Q[j, 0], P[i, 1] - Q[j, 1])
        o = np.lexsort((d, i))
        i, j, d = i[o], j[o], d[o]
        first = np.r_[True, i[1:] != i[:-1]]
        idx[i[first]] = j[first]
        dist[i[first]] = d[first]
    return idx, dist


class WallPush:
    """Parois de surface d'une couche d'un objet : points, direction vers le dehors de la matiere,
    poussee par unite de reglage (0 la ou aucun remplissage plein ne touche la paroi).
      bu1 : plein en contact direct avec la paroi de surface (1 paroi), par unite d'eta ;
      bu2 : plein derriere une ou plusieurs parois interieures, par unite d'eta2 ;
      bu  : bu1 + bu2 (sert a savoir quelles parois sont touchees) ;
      nw  : nombre de parois comptees (0 = pas de plein).
    inside : tous les autres traits de matiere de la couche (parois interieures, remplissages) ; ils
    donnent la direction du dehors partout, y compris sans plein (pied de la piece).
    Haut de la piece (version 0.9.1), rempli par set_top :
      above : epaisseur de matiere au-dessus de la couche, a l'aplomb de chaque point (mm) ;
      top   : part du debord du haut, top_shape(profondeur du milieu de la couche sous le dessus)."""

    def __init__(self, walls, solids, settings, inner=None, inside=None):
        self.settings = settings
        self.W, _ = sample(walls)
        S, U = sample(solids)
        m = len(self.W)
        self.n = np.zeros_like(self.W)
        self.bu = np.zeros(m)
        self.bu1 = np.zeros(m)
        self.bu2 = np.zeros(m)
        self.nw = np.zeros(m, dtype=int)
        self.above = np.full(m, TOP_DEEP)
        self.top = np.zeros(m)
        self._matter = None
        self._inside = inside
        if m == 0:
            return
        if len(S):
            wi, si = pairs(self.W, S, settings.band)
            if len(wi):
                cnt = np.bincount(wi, minlength=m).astype(float)
                c = np.maximum(cnt, 1.0)
                cen = np.column_stack([np.bincount(wi, weights=S[si, 0], minlength=m) / c,
                                       np.bincount(wi, weights=S[si, 1], minlength=m) / c])
                v = self.W - cen
                nv = np.hypot(v[:, 0], v[:, 1])
                ok = (cnt > 0) & (nv > 0.05)
                self.n[ok] = v[ok] / nv[ok, None]
                unit = np.zeros(m)
                unit[ok] = (np.bincount(wi, weights=U[si], minlength=m) / c)[ok]
                # nombre de parois entre la surface et le plein : une paroi interieure plus proche que
                # le plein -> au moins 2 ; ensuite une de plus par pas de paroi
                _, ds = nearest(self.W, S, settings.band)
                nw = np.ones(m, dtype=int)
                I, _ = sample(inner or [])
                if len(I):
                    _, di = nearest(self.W, I, settings.band)
                    behind = di < ds - 0.05
                    extra = np.rint((ds - settings.d_two) / settings.wall_step)
                    extra = np.clip(np.where(np.isfinite(extra), extra, 0.0), 0.0, 8.0).astype(int)
                    nw = np.where(behind, 2 + extra, 1)
                self.nw = np.where(ok, nw, 0)
                self.bu1 = np.where(self.nw == 1, unit, 0.0)
                self.bu2 = np.where(self.nw >= 2, unit * WALL_DAMP ** np.maximum(self.nw - 2, 0), 0.0)
                self.bu = self.bu1 + self.bu2
        # direction du dehors la ou aucun plein ne la donne : a l'oppose de la matiere voisine
        if inside:
            miss = np.flatnonzero((self.n[:, 0] == 0) & (self.n[:, 1] == 0))
            Q, _ = sample(inside)
            if len(miss) and len(Q):
                wi, qi = pairs(self.W[miss], Q, settings.band)
                if len(wi):
                    k = len(miss)
                    cnt = np.bincount(wi, minlength=k).astype(float)
                    c = np.maximum(cnt, 1.0)
                    cen = np.column_stack([np.bincount(wi, weights=Q[qi, 0], minlength=k) / c,
                                           np.bincount(wi, weights=Q[qi, 1], minlength=k) / c])
                    v = self.W[miss] - cen
                    nv = np.hypot(v[:, 0], v[:, 1])
                    ok = (cnt > 0) & (nv > 0.05)
                    self.n[miss[ok]] = v[ok] / nv[ok, None]

    def matter(self):
        """Points de toute la matiere de la couche hors parois de surface (calcules une fois)."""
        if self._matter is None:
            self._matter = sample(self._inside or [])[0]
            self._inside = None
        return self._matter

    def release(self):
        """Oublie la matiere de la couche, qui ne sert qu'a la couche du dessous."""
        self._matter = np.zeros((0, 2))
        self._inside = None

    def set_top(self, height, over=None, over_height=0.0):
        """Profondeur de chaque point sous le dessus de la piece. over : WallPush du meme objet sur la
        couche juste au-dessus (None = rien au-dessus), over_height son epaisseur. Une paroi continue
        la ou la couche du dessus a une paroi de surface a moins de COVER_R (l'epaisseur de matiere
        s'ajoute alors de couche en couche) ; sous une autre matiere (la piece s'elargit), elle est
        comptee loin du dessus ; sinon elle s'arrete ici : c'est un dessus."""
        m = len(self.W)
        if m == 0:
            return
        self.above = np.zeros(m)
        if over is not None:
            if len(over.W):
                j, _ = nearest(self.W, over.W, COVER_R)
                hit = j >= 0
                self.above[hit] = np.minimum(TOP_DEEP, over.above[j[hit]] + over_height)
            else:
                hit = np.zeros(m, dtype=bool)
            rest = np.flatnonzero(~hit)
            Q = over.matter()
            if len(rest) and len(Q):
                j, _ = nearest(self.W[rest], Q, COVER_R)
                self.above[rest[j >= 0]] = TOP_DEEP
        g = np.exp(-((self.above + 0.5 * height) / TOP_LEN) ** 2)
        has_n = (self.n[:, 0] != 0) | (self.n[:, 1] != 0)
        self.top = np.where((g >= FOOT_MIN) & has_n, g, 0.0)

    @property
    def top_mean(self):
        """Part moyenne du debord du haut sur les parois de la couche."""
        return float(self.top.mean()) if len(self.top) else 0.0

    @property
    def fraction(self):
        """Part des parois touchees par du remplissage plein."""
        return float((self.bu > 0).mean()) if len(self.bu) else 0.0

    @property
    def mean_unit(self):
        """Poussee moyenne par unite de reglage (mm) sur les parois touchees."""
        on = self.bu > 0
        return float(self.bu[on].mean()) if on.any() else 0.0

    def means(self):
        """(bu1, bu2) moyens sur les parois touchees par du plein."""
        on = self.bu > 0
        if not on.any():
            return 0.0, 0.0
        return float(self.bu1[on].mean()), float(self.bu2[on].mean())

    def amount(self, eta, eta2=0.0, foot=0.0, top=0.0, top2=0.0):
        """Deplacement vers l'interieur de la matiere (mm) de chaque point de paroi."""
        has_n = (self.n[:, 0] != 0) | (self.n[:, 1] != 0)
        return (max(0.0, eta) * self.bu1 + max(0.0, eta2) * self.bu2 + np.where(has_n, foot, 0.0)
                + max(0.0, top) * self.top + top2 * under(self.top))

    def displacement(self, P, eta, eta2=0.0, foot=0.0, top=0.0, top2=0.0):
        """Deplacement (N, 2) qui compense la poussee du plein, le debord du pied (foot, mm au plateau,
        deja multiplie par sa courbe) et celui du haut (top, mm au ras du dessus)."""
        out = np.zeros((len(P), 2))
        if len(P) == 0 or len(self.W) == 0:
            return out
        amt = self.amount(eta, eta2, foot, top, top2)
        on = np.flatnonzero(np.abs(amt) > 1e-6)
        if len(on) == 0:
            return out
        reach = self.settings.band + FADE_MM
        j, d = nearest(np.asarray(P, dtype=float), self.W[on], reach)
        hit = j >= 0
        if not hit.any():
            return out
        jj = on[j[hit]]
        w = np.clip((reach - d[hit]) / FADE_MM, 0.0, 1.0)
        out[hit] = -(amt[jj] * w)[:, None] * self.n[jj]
        return out

    def unit_near(self, pts, r=1.0):
        """(bu1, bu2) : poussee par unite de reglage (mm) des parois les plus proches de ces points."""
        if len(self.W) == 0 or not len(pts):
            return 0.0, 0.0
        j, _ = nearest(np.asarray(pts, dtype=float), self.W, r)
        j = j[j >= 0]
        if not len(j):
            return 0.0, 0.0
        return float(self.bu1[j].mean()), float(self.bu2[j].mean())

    def top_near(self, pts, r=1.0):
        """Part du debord du haut des parois les plus proches de ces points."""
        if len(self.W) == 0 or not len(pts):
            return 0.0
        j, _ = nearest(np.asarray(pts, dtype=float), self.W, r)
        j = j[j >= 0]
        return float(self.top[j].mean()) if len(j) else 0.0


def layer_segments(lines_range, pos, nature, type_of, obj_of, obj, settings):
    """Segments d'un objet sur une couche : (parois de surface, remplissage plein avec sa poussee
    unitaire, parois interieures, toute la matiere hors parois de surface)."""
    walls, solids, inner, inside = [], [], [], []
    for i in lines_range:
        if nature[i] != "e" or obj_of[i] != obj or i == 0:
            continue
        t = type_of[i]
        a, b = pos[i - 1], pos[i]
        if a is None or b is None or a == b or is_support(t):     # un support ne fait pas la piece
            continue
        if t in SKIN_TYPES:
            walls.append((a[0], a[1], b[0], b[1], 0.0))
            continue
        inside.append((a[0], a[1], b[0], b[1], 0.0))
        if t in SOLID_TYPES:
            solids.append((a[0], a[1], b[0], b[1], settings.unit(t)))
        elif t in INNER_TYPES:
            inner.append((a[0], a[1], b[0], b[1], 0.0))
    return walls, solids, inner, inside
