"""Piece test unique (version 0.17) : une seule impression par filament au lieu de la tour puis de l'etalon.

Demande de l'utilisateur : quelqu'un qui part de zero imprime une seule piece, la mesure, et le plugin en
apprend assez pour reussir un premier essai sur ses propres pieces ; des mesures de temps en temps sur ses
pieces affinent ensuite. Elle reunit ce que la tour et l'etalon apprenaient :

    fond         carre 86 x 2 mm, sur le plateau
    paroi fine   boite carree de 86 mm, paroi de 3 mm, de 0 a 10 mm, ouverte en haut
    colonne      rond 70 (de 0 a 20), carre 45 (20-28), rond 30 (28-36), rond 15 (36-44), posee sur le fond
    trou de 8 mm au centre, traversant toute la piece

  - paroi fine, mesuree dehors et dedans comme le tube de 120 mm : appris sur une piece pleine seule, le
    plugin prevoyait trop de retrait sur le tube (verifie sur les mesures de l'utilisateur, 7 dec 2026) ;
  - grandes cotes (boite 86, rond 70) : l'ampleur du retrait se lit nettement au pied a coulisse ;
  - faces droites (boite, carre 45) a cote de ronds de 70, 30 et 15 mm et d'un trou de 8 mm : le
    resserrement des ronds selon leur taille, et la largeur du trait (elle decale l'exterieur et les trous
    en sens inverse) ;
  - le bas sur le plateau et plusieurs dessus : le pied, le haut et la poussee des couches pleines ;
  - le rond de 70 mm depasse de 10 mm au-dessus du bord de la boite pour y poser les becs ; 5 mm entre
    la boite et le rond pour glisser les becs interieurs ; rien n'est imprime dans le vide.
  - boite de 86 mm et non 100 (version 0.17.7, demande de l'utilisateur) : le haut de la colonne est a
    35,5 mm du bord, a portee des machoires de 40 mm d'un pied a coulisse classique, qui en couvrent 4,5 mm
    (hauteur totale mesurable ; a 90 mm, seulement 2,5 mm) ;
  - 44 mm de haut et non 71 (version 0.18, demande de l'utilisateur) : 48 g au lieu de 80 et 1 h 20 au lieu
    de 2 h 13, pour une precision d'apprentissage egale (400 tirages simules : 11,3 % contre 12,4 %).
    Raccourcir la largeur a 60 mm ferait 33 g, mais l'ampleur du retrait s'y lirait moins bien.

Elle se mesure par son plan de mesure (onglet, partie « Tes propres pieces »), avec jusqu'a 12 cotes au
lieu de 8. Le plugin ecrit le fichier STL dans son dossier (STL_NAME). Les mesures deja faites sur la tour
et l'etalon restent comptees.
"""
import math
import struct

KEY = "isoforma_piece_test"
STL_NAME = "isoforma_piece_test.stl"
MAX_ITEMS = 12                       # cotes du plan de mesure de cette piece (8 pour les autres)
BOX, WALL, BOX_TOP, FLOOR = 86.0, 3.0, 10.0, 2.0     # boite a paroi fine et son fond
STAGES = (("rond", 70.0, 0.0, 20.0), ("carre", 45.0, 20.0, 28.0), ("rond", 30.0, 28.0, 36.0),
          ("rond", 15.0, 36.0, 44.0))      # colonne : (forme, taille, de z, a z), posee sur le fond
HEIGHT = STAGES[-1][3]
CENTER_HOLE = 8.0
SEGMENTS = {70.0: 180, 30.0: 120, 15.0: 90, 8.0: 64}


def is_piece(name):
    return KEY in (name or "").lower()


def circle(d, cx=0.0, cy=0.0, ccw=True):
    n = SEGMENTS.get(d, 96)
    pts = [(cx + d / 2.0 * math.cos(2 * math.pi * i / n), cy + d / 2.0 * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return pts if ccw else pts[::-1]


def square(w, ccw=True):
    h = w / 2.0
    pts = [(-h, -h), (h, -h), (h, h), (-h, h)]
    return pts if ccw else pts[::-1]


def outline(shape, size, ccw=True):
    return square(size, ccw) if shape == "carre" else circle(size, ccw=ccw)


# ------------------------------------------------------------------ triangulation (polygone a trous)
def _area(P):
    return 0.5 * sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))


def _cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def _inside_tri(p, a, b, c):
    return _cross(a, b, p) >= 0 and _cross(b, c, p) >= 0 and _cross(c, a, p) >= 0


def _bridge(poly, hole):
    """Relie le trou (sens horaire) au contour (sens direct) par un pont depuis son point le plus a droite."""
    m = max(range(len(hole)), key=lambda i: hole[i][0])
    M = hole[m]
    best, bx = None, float("inf")
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        if (a[1] - M[1]) * (b[1] - M[1]) > 0 or a[1] == b[1]:
            continue
        t = (M[1] - a[1]) / (b[1] - a[1])
        x = a[0] + t * (b[0] - a[0])
        if M[0] <= x < bx:
            bx, best = x, (i if a[0] > b[0] else (i + 1) % len(poly))
    I = (bx, M[1])
    P = poly[best]
    # sommet du contour dans le triangle (M, I, P) le plus proche en angle : le pont doit rester dans la matiere
    cand = best
    tri = (M, I, P) if _cross(M, I, P) > 0 else (M, P, I)
    ang = None
    for j, q in enumerate(poly):
        if q == P or q[0] < M[0]:
            continue
        if _inside_tri(q, *tri):
            a = abs(math.atan2(q[1] - M[1], q[0] - M[0]))
            if ang is None or a < ang:
                ang, cand = a, j
    j = cand
    return poly[:j + 1] + hole[m:] + hole[:m + 1] + poly[j:]


def triangulate(outer, holes=()):
    """Triangles (indices de points) d'un polygone en sens direct avec des trous en sens horaire."""
    poly = list(outer)
    for h in sorted(holes, key=lambda h: -max(p[0] for p in h)):
        poly = _bridge(poly, list(h))
    idx = list(range(len(poly)))
    tris = []
    guard = 0
    i = 0
    while len(idx) > 3 and guard < 10 * len(poly) ** 2:
        guard += 1
        n = len(idx)
        a, b, c = idx[(i - 1) % n], idx[i % n], idx[(i + 1) % n]
        A, B, C = poly[a], poly[b], poly[c]
        if _cross(A, B, C) > 1e-12:
            ok = True
            for k in idx:
                Q = poly[k]
                if Q in (A, B, C):
                    continue
                if _inside_tri(Q, A, B, C):
                    ok = False
                    break
            if ok:
                tris.append((A, B, C))
                idx.pop(i % n)
                i = max(0, i - 1)
                continue
        i = (i + 1) % n
    if len(idx) == 3:
        tris.append(tuple(poly[k] for k in idx))
    return tris


# ------------------------------------------------------------------ maillage
def _wall(loop, z0, z1, inward=False):
    out = []
    n = len(loop)
    for i in range(n):
        a, b = loop[i], loop[(i + 1) % n]
        if inward:
            a, b = b, a
        out.append(((a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1)))
        out.append(((a[0], a[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)))
    return out


def _cap(outer, holes, z, up):
    out = []
    for A, B, C in triangulate(outer, holes):
        tri = ((A[0], A[1], z), (B[0], B[1], z), (C[0], C[1], z))
        out.append(tri if up else (tri[0], tri[2], tri[1]))
    return out


def mesh():
    """Triangles d'un solide ferme, normales vers l'exterieur."""
    tris = []
    hole_c = circle(CENTER_HOLE, ccw=False)
    box_out, box_in = square(BOX), square(BOX - 2 * WALL)
    loops = [outline(shape, size) for shape, size, _, _ in STAGES]
    tris += _cap(box_out, [hole_c], 0.0, up=False)                                 # dessous
    tris += _wall(box_out, 0.0, BOX_TOP)                                           # boite : dehors
    tris += _wall(box_in, FLOOR, BOX_TOP, inward=True)                             # boite : dedans
    tris += _cap(box_out, [box_in[::-1]], BOX_TOP, up=True)                        # bord de la boite
    tris += _cap(box_in, [loops[0][::-1]], FLOOR, up=True)                         # fond, dans la boite
    for k, (shape, size, z0, z1) in enumerate(STAGES):
        tris += _wall(loops[k], max(z0, FLOOR), z1)
        if k + 1 < len(STAGES):                                                    # marche
            tris += _cap(loops[k], [loops[k + 1][::-1]], z1, up=True)
    tris += _cap(loops[-1], [hole_c], HEIGHT, up=True)                             # dessus
    tris += _wall(circle(CENTER_HOLE), 0.0, HEIGHT, inward=True)
    return tris


def _normal(a, b, c):
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    L = math.sqrt(sum(x * x for x in n)) or 1.0
    return tuple(x / L for x in n)


def stl_bytes():
    tris = mesh()
    out = [b"IsoForma - piece test unique".ljust(80, b" "), struct.pack("<I", len(tris))]
    for a, b, c in tris:
        out.append(struct.pack("<3f", *_normal(a, b, c)))
        for p in (a, b, c):
            out.append(struct.pack("<3f", *p))
        out.append(b"\0\0")
    return b"".join(out)


def write_stl(path):
    with open(path, "wb") as f:
        f.write(stl_bytes())
    return path


def ensure_stl(path):
    """Ecrit la piece test si elle manque ou n'est plus la bonne (version changee depuis). True si le fichier a ete (re)ecrit. Les mesures des pieces deja imprimees ne dependent pas de ce
    fichier : leurs cotes viennent de leur G-code."""
    want = stl_bytes()
    try:
        with open(path, "rb") as f:
            if f.read() == want:
                return False
    except OSError:
        pass
    with open(path, "wb") as f:
        f.write(want)
    return True


def check(tris):
    """(aretes en defaut, volume) : 0 arete en defaut = maillage ferme et bien oriente."""
    edges = {}
    vol = 0.0
    for a, b, c in tris:
        for p, q in ((a, b), (b, c), (c, a)):
            edges[(p, q)] = edges.get((p, q), 0) + 1
        vol += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6.0
    bad = sum(1 for (p, q), n in edges.items() if n != 1 or edges.get((q, p), 0) != 1)
    return bad, vol


def expected_volume():
    """Volume du maillage (polygones), pour la verification."""
    v = abs(_area(square(BOX))) * FLOOR + (abs(_area(square(BOX))) - abs(_area(square(BOX - 2 * WALL)))) * (BOX_TOP - FLOOR)
    for shape, size, z0, z1 in STAGES:
        v += abs(_area(outline(shape, size))) * (z1 - max(z0, FLOOR))
    v -= abs(_area(circle(CENTER_HOLE))) * HEIGHT
    return v
