"""Analyse du G-code par couche et par objet : temps, ventilateur, sections.

Ce que le modele de retrait a besoin de savoir pour chaque couche :
- son temps d'impression (refroidissement entre deux couches) ;
- la vitesse du ventilateur pendant la couche (lue, jamais modifiee) ;
- pour chaque objet : la plus petite largeur de sa section (longueur de maintien)
  et la plus grande distance d'un point du contour au centre de l'objet.

Les objets viennent des marqueurs EXCLUDE_OBJECT (Klipper) ou des commentaires
'; printing object' d'Orca ; sans marqueur, toute la piece est un seul objet.

Version 0.15 : les supports (;TYPE:Support, Support interface, Support transition...) ne font pas
partie de la piece. Leurs traits gardent leur chaleur dans la simulation (segments marques support),
mais ne comptent ni dans la section, ni dans le centre, ni dans le volume de l'objet.
"""
import math
import re

from ..core.lexer import parse_move, parse_params

RE_DEFINE = re.compile(r"^EXCLUDE_OBJECT_DEFINE\s+NAME=(\S+)(.*)$", re.I)
RE_CENTER = re.compile(r"CENTER=(-?[\d.]+),(-?[\d.]+)", re.I)
RE_START = re.compile(r"^EXCLUDE_OBJECT_START\s+NAME=(\S+)", re.I)
RE_END = re.compile(r"^EXCLUDE_OBJECT_END\b", re.I)
RE_TIME = re.compile(r"(?:(\d+)d\s*)?(?:(\d+)h\s*)?(?:(\d+)m\s*)?(?:(\d+)s)?")
OUTER_TYPES = {"Outer wall", "Overhang wall"}
IGNORED_TYPES = {"Skirt", "Brim", "Prime tower", "Wipe tower", "Custom"}
SINGLE = "piece"


def is_support(t):
    """Trait de support (support, interface, transition, radeau) : il chauffe la piece et la tient la
    ou il la touche, mais n'en fait pas partie."""
    return bool(t) and t.lower().startswith(("support", "raft"))


def _orca_seconds(text):
    m = RE_TIME.fullmatch(text.strip())
    if not m or not any(m.groups()):
        return None
    d, h, mi, s = (int(g) if g else 0 for g in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def convex_hull(pts):
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def min_width(pts):
    """Plus petite largeur (pied a coulisse) d'un nuage de points : largeur minimale de son enveloppe."""
    h = convex_hull(pts)
    n = len(h)
    if n < 3:
        if n == 2:
            return 0.0
        return 0.0
    best = float("inf")
    for i in range(n):
        a, b = h[i], h[(i + 1) % n]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 1e-9:
            continue
        w = max(abs((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / L for p in h)
        best = min(best, w)
    return best if best < float("inf") else 0.0


class ObjectLayer:
    __slots__ = ("pts", "outer", "rmax", "width", "has_arc", "volume", "center", "acc")

    def __init__(self):
        self.pts, self.outer, self.rmax, self.width, self.has_arc, self.volume = [], [], 0.0, 0.0, False, 0.0
        self.center = None
        self.acc = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]   # longueur, sx, sy du mur exterieur ; puis de tout


class LayerInfo:
    __slots__ = ("index", "z", "height", "time", "fan", "objects", "unsafe", "support_arc")

    def __init__(self, index, z, height):
        self.index, self.z, self.height = index, z, height
        self.time, self.fan, self.objects, self.unsafe = 0.0, 0.0, {}, False
        self.support_arc = False     # un support de la couche est fait d'arcs G2/G3


class Analysis:
    """Resultat de analyse(doc)."""

    def __init__(self):
        self.objects = {}            # nom -> centre (x, y)
        self.object_of_line = None   # liste : nom d'objet de chaque ligne, ou None
        self.type_of_line = None     # liste : ;TYPE: en cours a chaque ligne
        self.layer_of_line = None    # liste : couche de chaque ligne (-1 : hors des couches)
        self.layers = []             # LayerInfo
        self.time_scale = 1.0        # recalage sur l'estimation d'Orca
        self.orca_total = None
        self.labelled = False
        self.segments = []           # extrusions des objets : (x0, y0, x1, y1, couche, volume mm3, t0, duree,
        #                              support 0/1) en temps brut
        self.support_volume = 0.0    # mm3 de supports
        self.fan_events = [(0.0, 0.0)]   # (temps brut, ventilateur 0..1)
        self.t_print_end = 0.0       # temps brut a la fin de la derniere couche


def analyse(doc, accel=3000.0):
    lines = doc.lines
    res = Analysis()
    n = len(lines)
    # objets declares
    for l in lines[:doc.layers[0].start if doc.layers else n]:
        m = RE_DEFINE.match(l)
        if m:
            c = RE_CENTER.search(m.group(2))
            res.objects[m.group(1)] = (float(c.group(1)), float(c.group(2))) if c else None
    use_exclude = any(RE_START.match(l) for l in lines)
    use_comment = not use_exclude and any(l.startswith("; printing object ") for l in lines)
    res.labelled = use_exclude or use_comment

    obj_of = [None] * n
    type_of = [None] * n
    layer_of = [-1] * n
    for L in doc.layers:
        for i in range(L.start, L.end):
            layer_of[i] = L.index
    res.layers = [LayerInfo(L.index, L.z, L.height) for L in doc.layers]

    x = y = z = 0.0
    f = 3000.0
    fan = 0.0
    rel = False
    cur_obj = None if res.labelled else SINGLE
    cur_type = None
    t_total = 0.0
    filament_d = doc.setting("filament_diameter", 1.75, float)
    fil_area = math.pi * filament_d ** 2 / 4
    ex = doc.block("EXECUTABLE_BLOCK")
    first, last = (ex[0], ex[1]) if ex else (0, n)
    for i in range(first, min(last + 1, n)):
        l = lines[i]
        if l.startswith(";"):
            if l.startswith(";TYPE:"):
                cur_type = l[6:].strip()
            elif use_comment and l.startswith("; printing object "):
                cur_obj = l[len("; printing object "):].strip()
                res.objects.setdefault(cur_obj, None)
            elif use_comment and l.startswith("; stop printing object"):
                cur_obj = None
            type_of[i] = cur_type
            obj_of[i] = cur_obj
            continue
        if use_exclude:
            m = RE_START.match(l)
            if m:
                cur_obj = m.group(1)
                res.objects.setdefault(cur_obj, None)
            elif RE_END.match(l):
                obj_of[i] = cur_obj
                cur_obj = None
                type_of[i] = cur_type
                continue
        obj_of[i] = cur_obj
        type_of[i] = cur_type
        c, p = parse_move(l)
        li = layer_of[i]
        if c is None:
            code = l.split(";", 1)[0].strip().upper()
            if code.startswith("M106"):
                q = re.search(r"S(\d*\.?\d+)", code)
                fan = min(1.0, float(q.group(1)) / 255.0) if q else 1.0
                res.fan_events.append((t_total, fan))
            elif code.startswith("M107"):
                fan = 0.0
                res.fan_events.append((t_total, fan))
            elif code.startswith("G91"):
                rel = True
            elif code.startswith("G90"):
                rel = False
            elif code.startswith("G92"):
                q = parse_params(code[3:])
                x, y, z = q.get("X", x), q.get("Y", y), q.get("Z", z)
            continue
        if "F" in p:
            f = p["F"]
        if rel:
            nx, ny, nz = x + p.get("X", 0.0), y + p.get("Y", 0.0), z + p.get("Z", 0.0)
            if li >= 0 and ("X" in p or "Y" in p):
                res.layers[li].unsafe = True
        else:
            nx, ny, nz = p.get("X", x), p.get("Y", y), p.get("Z", z)
        d = math.sqrt((nx - x) ** 2 + (ny - y) ** 2 + (nz - z) ** 2)
        if c in ("G2", "G3"):
            d = d * 1.2
        dt = 0.0
        if d > 0 and f > 0:
            v = f / 60.0
            v = min(v, math.sqrt(accel * d))
            dt = d / v
            t_total += dt
            if li >= 0:
                info = res.layers[li]
                info.time += dt
                info.fan += fan * dt
        e = p.get("E", 0.0)
        if (li >= 0 and cur_obj is not None and e > 0 and cur_type not in IGNORED_TYPES and ("X" in p or "Y" in p)
                and is_support(cur_type)):
            seg = math.hypot(nx - x, ny - y)
            res.support_volume += e * fil_area
            if seg > 1e-6:
                res.segments.append((x, y, nx, ny, li, e * fil_area, t_total - dt, dt, 1.0))
            if c in ("G2", "G3"):
                res.layers[li].support_arc = True
        elif li >= 0 and cur_obj is not None and e > 0 and cur_type not in IGNORED_TYPES and ("X" in p or "Y" in p):
            info = res.layers[li]
            ol = info.objects.get(cur_obj)
            if ol is None:
                ol = info.objects[cur_obj] = ObjectLayer()
            ol.pts.append((nx, ny))
            seg = math.hypot(nx - x, ny - y)
            mx, my = (nx + x) / 2, (ny + y) / 2
            a = ol.acc
            a[3] += seg; a[4] += seg * mx; a[5] += seg * my
            if cur_type in OUTER_TYPES:
                ol.outer.append((nx, ny))
                a[0] += seg; a[1] += seg * mx; a[2] += seg * my
            ol.volume += e * fil_area
            if seg > 1e-6:
                res.segments.append((x, y, nx, ny, li, e * fil_area, t_total - dt, dt, 0.0))
            if c in ("G2", "G3"):
                ol.has_arc = True
        x, y, z = nx, ny, nz

    if doc.layers:
        res.t_print_end = t_total
    res.object_of_line = obj_of
    res.type_of_line = type_of
    res.layer_of_line = layer_of

    # centres manquants : centre du rectangle englobant de l'objet sur toutes les couches
    for name, c in list(res.objects.items()) + ([(SINGLE, None)] if not res.labelled else []):
        if c is not None:
            continue
        xs, ys = [], []
        for info in res.layers:
            ol = info.objects.get(name)
            if ol:
                xs += [q[0] for q in ol.pts]
                ys += [q[1] for q in ol.pts]
        res.objects[name] = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2) if xs else (0.0, 0.0)

    # largeur et rayon par couche
    for info in res.layers:
        if info.time > 0:
            info.fan /= info.time
        for name, ol in info.objects.items():
            a = ol.acc
            if a[0] > 1.0:
                ol.center = (a[1] / a[0], a[2] / a[0])
            elif a[3] > 1e-6:
                ol.center = (a[4] / a[3], a[5] / a[3])
            else:
                ol.center = res.objects[name]
            cx, cy = ol.center
            ref = ol.outer if len(ol.outer) >= 3 else ol.pts
            ol.width = min_width(ref)
            ol.rmax = max(math.hypot(q[0] - cx, q[1] - cy) for q in ol.pts) if ol.pts else 0.0
            ol.pts = None      # libere la memoire
            ol.outer = None

    # recalage des temps sur l'estimation d'Orca (fin de fichier)
    for l in reversed(lines[-400:]):
        if l.startswith("; estimated printing time"):
            s = _orca_seconds(l.split("=", 1)[1]) if "=" in l else None
            if s:
                res.orca_total = s
            break
    if res.orca_total and t_total > 0:
        res.time_scale = res.orca_total / t_total
        for info in res.layers:
            info.time *= res.time_scale
    return res
