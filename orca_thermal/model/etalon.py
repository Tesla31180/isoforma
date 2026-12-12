"""Deuxieme piece test : l'etalon a etages (version 0.14 ; forme mise au point en 0.10).

Carres et ronds de tailles differentes, empiles sur le meme axe. Il apprend ce que le tube de 120 mm
ne voit pas : le resserrement des ronds selon leur taille (Ø60, Ø30, Ø15) a cote de faces droites
(carres de 80 et 40), et le haut et le bas de plusieurs etages. Il se mesure par le plan de mesure
de l'onglet (partie « Tes propres pieces »), comme n'importe quelle piece : le plugin y choisit les
cotes qui lui apprennent le plus. Ordre conseille : la tour d'abord, l'etalon ensuite.

    etage   forme        taille   de z   a z
      1     carre         80       0     12
      2     rond          60      12     24
      3     carre         40      24     36
      4     rond          30      36     48
      5     rond          15      48     58

Le plugin ecrit le fichier STL dans son dossier (STL_NAME), comme pour la tour.
"""
import math
import struct

STL_NAME = "orca_thermal_etalon.stl"
N = 360                                    # points par contour (les memes angles a chaque etage)
STAGES = (("carre", 80.0, 12.0), ("rond", 60.0, 24.0), ("carre", 40.0, 36.0), ("rond", 30.0, 48.0),
          ("rond", 15.0, 58.0))            # (forme, taille en mm, hauteur du dessus de l'etage)


def loop(shape, size):
    """N points du contour, dans le sens direct, aux angles 2 pi i / N."""
    out = []
    for i in range(N):
        a = 2.0 * math.pi * i / N
        c, s = math.cos(a), math.sin(a)
        r = size / 2.0 if shape == "rond" else size / 2.0 / max(abs(c), abs(s))
        out.append((r * c, r * s))
    return out


def mesh():
    """Triangles d'un solide ferme, normales vers l'exterieur."""
    tris = []
    z0 = 0.0
    prev = None
    for shape, size, z1 in STAGES:
        cur = loop(shape, size)
        if prev is None:                   # dessous : eventail autour de l'axe, normale vers le bas
            for i in range(N):
                a, b = cur[i], cur[(i + 1) % N]
                tris.append(((0.0, 0.0, z0), (b[0], b[1], z0), (a[0], a[1], z0)))
        else:                              # marche : couronne entre l'etage du dessous et celui-ci
            for i in range(N):
                j = (i + 1) % N
                o0, o1, i0, i1 = prev[i], prev[j], cur[i], cur[j]
                tris.append(((o0[0], o0[1], z0), (o1[0], o1[1], z0), (i1[0], i1[1], z0)))
                tris.append(((o0[0], o0[1], z0), (i1[0], i1[1], z0), (i0[0], i0[1], z0)))
        for i in range(N):                 # paroi de l'etage
            a, b = cur[i], cur[(i + 1) % N]
            tris.append(((a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1)))
            tris.append(((a[0], a[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)))
        prev, z0 = cur, z1
    for i in range(N):                     # dessus
        a, b = prev[i], prev[(i + 1) % N]
        tris.append(((0.0, 0.0, z0), (a[0], a[1], z0), (b[0], b[1], z0)))
    return tris


def _normal(a, b, c):
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    L = math.sqrt(sum(x * x for x in n)) or 1.0
    return tuple(x / L for x in n)


def write_stl(path):
    tris = mesh()
    with open(path, "wb") as f:
        f.write(b"IsoForma - piece etalon a etages".ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        for a, b, c in tris:
            f.write(struct.pack("<3f", *_normal(a, b, c)))
            for p in (a, b, c):
                f.write(struct.pack("<3f", *p))
            f.write(b"\0\0")
    return path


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
    want, z0 = 0.0, 0.0
    for shape, size, z1 in STAGES:
        want += (size * size if shape == "carre" else math.pi * size * size / 4.0) * (z1 - z0)
        z0 = z1
    return want
