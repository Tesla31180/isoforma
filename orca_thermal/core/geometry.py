"""Geometrie 2D en Python pur : polygones, grille spatiale, decalage de boucles.

Fonctions reprises de top_efc_layers (area2, inside, seg_dist, Grid, loop_vertices,
material_left, offset_loop, fix_inversions, densify, taper). Si Shapely est
disponible, d'autres actions pourront l'utiliser ; ce module n'en depend pas.
"""
import math


def area2(pts):
    """Deux fois l'aire signee (positive = sens trigonometrique)."""
    s = 0.0
    m = len(pts)
    for i in range(m):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % m]
        s += x1 * y2 - x2 * y1
    return s


def perimeter(pts, closed=True):
    m = len(pts)
    n = m if closed else m - 1
    return sum(math.hypot(pts[(i + 1) % m][0] - pts[i][0], pts[(i + 1) % m][1] - pts[i][1]) for i in range(n))


def centroid(pts):
    """Centroide d'un polygone (moyenne des sommets si aire nulle)."""
    a = area2(pts)
    m = len(pts)
    if abs(a) < 1e-12:
        return (sum(p[0] for p in pts) / m, sum(p[1] for p in pts) / m)
    cx = cy = 0.0
    for i in range(m):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % m]
        c = x1 * y2 - x2 * y1
        cx += (x1 + x2) * c
        cy += (y1 + y2) * c
    return (cx / (3 * a), cy / (3 * a))


def bbox(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def inside(pt, poly):
    x, y = pt
    c = False
    m = len(poly)
    for i in range(m):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % m]
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if xi > x:
                c = not c
    return c


def seg_dist(q, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    t = 0.0 if l2 < 1e-18 else max(0.0, min(1.0, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / l2))
    return math.hypot(q[0] - a[0] - t * dx, q[1] - a[1] - t * dy)


class Grid:
    """Grille simple de segments (a, b, donnees)."""

    def __init__(self, cell):
        self.cell = cell
        self.g = {}
        self.items = []

    def _cells(self, a, b):
        c = self.cell
        x0, x1 = sorted((a[0], b[0]))
        y0, y1 = sorted((a[1], b[1]))
        for gx in range(int(math.floor(x0 / c)), int(math.floor(x1 / c)) + 1):
            for gy in range(int(math.floor(y0 / c)), int(math.floor(y1 / c)) + 1):
                yield gx, gy

    def add(self, a, b, data=None):
        k = len(self.items)
        self.items.append((a, b, data))
        for cell in self._cells(a, b):
            self.g.setdefault(cell, []).append(k)

    def near(self, q, r):
        c = self.cell
        seen = set()
        for gx in range(int(math.floor((q[0] - r) / c)), int(math.floor((q[0] + r) / c)) + 1):
            for gy in range(int(math.floor((q[1] - r) / c)), int(math.floor((q[1] + r) / c)) + 1):
                for k in self.g.get((gx, gy), ()):
                    if k not in seen:
                        seen.add(k)
                        yield k

    def nearest(self, q, r):
        best, bk = r, None
        for k in self.near(q, r):
            a, b, _ = self.items[k]
            d = seg_dist(q, a, b)
            if d < best:
                best, bk = d, k
        return best, bk

    def any_within(self, q, r):
        for k in self.near(q, r):
            a, b, _ = self.items[k]
            if seg_dist(q, a, b) <= r:
                return True
        return False


def loop_vertices(pts):
    """Sommets uniques d'une boucle (fermee ou non), et correspondance sommet -> positions dans pts."""
    closing = math.hypot(pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]) < 1e-3
    body = pts[:-1] if closing else pts[:]
    uniq, owner = [], []
    for j, q in enumerate(body):
        if uniq and math.hypot(q[0] - uniq[-1][0], q[1] - uniq[-1][1]) < 1e-4:
            owner[-1].append(j)
            continue
        uniq.append(q)
        owner.append([j])
    if closing:
        owner[0].append(len(pts) - 1)
    return uniq, owner


def material_left(poly, outer_polys, is_outer, outer_grid, width, max_inner=50.0):
    """True si la matiere est a gauche du sens de parcours de la boucle.
    'loin' pour un mur interieur qui ne longe aucun mur exterieur."""
    m = len(poly)
    k = max(range(m), key=lambda i: math.hypot(poly[(i + 1) % m][0] - poly[i][0], poly[(i + 1) % m][1] - poly[i][1]))
    a, b = poly[k], poly[(k + 1) % m]
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    if L < 1e-6:
        return None
    nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    if is_outer:
        eps = 0.25 * width
        q = (mx + nx * eps, my + ny * eps)
        n_in = sum(1 for op in outer_polys if inside(q, op))
        return n_in % 2 == 1
    d, kk = outer_grid.nearest((mx, my), max_inner)
    if kk is None:
        return "loin"
    oa, ob, _ = outer_grid.items[kk]
    dx, dy = ob[0] - oa[0], ob[1] - oa[1]
    l2 = dx * dx + dy * dy
    t = 0.0 if l2 < 1e-18 else max(0.0, min(1.0, ((mx - oa[0]) * dx + (my - oa[1]) * dy) / l2))
    px, py = oa[0] + t * dx, oa[1] + t * dy
    side = (px - mx) * nx + (py - my) * ny
    if abs(side) < 1e-6:
        return None
    return side < 0


def offset_loop(poly, dist, left):
    """Deplace chaque sommet vers la matiere (gauche si left) de dist (nombre, ou liste par sommet),
    perpendiculairement au contour, jointure en onglet bornee a 4x."""
    m = len(poly)
    s = 1.0 if left else -1.0
    dists = dist if isinstance(dist, (list, tuple)) else [dist] * m
    out = []
    for i in range(m):
        d = dists[i]
        p0, p1, p2 = poly[i - 1], poly[i], poly[(i + 1) % m]
        n = []
        for a, b in ((p0, p1), (p1, p2)):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            n.append(None if L < 1e-9 else (-s * (b[1] - a[1]) / L, s * (b[0] - a[0]) / L))
        if n[0] and n[1]:
            bx, by = n[0][0] + n[1][0], n[0][1] + n[1][1]
            bl = math.hypot(bx, by)
            if bl < 1e-6:
                bx, by, bl = n[0][0], n[0][1], 1.0
            bx, by = bx / bl, by / bl
            cos_half = max(n[0][0] * bx + n[0][1] * by, 0.25)
            mv = d / cos_half
        else:
            bx, by = n[0] or n[1] or (0.0, 0.0)
            mv = d
        out.append((p1[0] + bx * mv, p1[1] + by * mv))
    return fix_inversions(poly, out)


def fix_inversions(old, new):
    """Fusionne les extremites d'une arete decalee qui s'est retournee (petits details)."""
    m = len(new)
    new = list(new)
    for _ in range(4):
        changed = False
        for i in range(m):
            j = (i + 1) % m
            ox, oy = old[j][0] - old[i][0], old[j][1] - old[i][1]
            nx, ny = new[j][0] - new[i][0], new[j][1] - new[i][1]
            if ox * nx + oy * ny < 0:
                mid = ((new[i][0] + new[j][0]) / 2, (new[i][1] + new[j][1]) / 2)
                new[i] = new[j] = mid
                changed = True
        if not changed:
            break
    return new


def densify(poly, step):
    """Ajoute des sommets sur les aretes plus longues que step.
    Renvoie [(point, etiquette)] : ('v', i) sommet d'origine, ('e', i) point ajoute sur l'arete i -> i+1."""
    m = len(poly)
    out = []
    for i in range(m):
        a, b = poly[i], poly[(i + 1) % m]
        out.append((a, ("v", i)))
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = int(L // step)
        for k in range(1, n + 1):
            u = k / (n + 1)
            out.append(((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u), ("e", i)))
    return out


def taper(pts, cs, cmax, length):
    """Limite la pente d'une valeur le long d'une boucle : variation max cmax sur length mm."""
    m = len(pts)
    if length <= 0 or m < 2:
        return cs
    k = cmax / length
    seg = [math.hypot(pts[(i + 1) % m][0] - pts[i][0], pts[(i + 1) % m][1] - pts[i][1]) for i in range(m)]
    c = list(cs)
    for _ in range(2):
        for i in range(1, m + 1):
            j, jp = i % m, (i - 1) % m
            c[j] = min(c[j], c[jp] + seg[jp] * k)
        for i in range(m - 2, -2, -1):
            j, jn = i % m, (i + 1) % m
            c[j] = min(c[j], c[jn] + seg[j] * k)
    return c
