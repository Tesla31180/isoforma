"""Parois courbes : un rond imprime sort plus petit que voulu (version 0.11, section 19 du doc).

Constat (piece etalon du 2026-12-06, PLA, parois exterieures a 70 mm/s) : les carres de 80 et 40 mm
sortent justes, les ronds sortent trop petits, d'autant plus qu'ils sont petits :
    rayon 60 mm (tube test) ~ 0 ; 19,75 mm -0,03 mm par cote ; 15 mm -0,05 ; 7,5 mm -0,075.
Le retrait thermique (proportionnel a la taille) ne peut pas faire cela. Explication retenue : le fil
chaud est pose tendu ; sur un trajet courbe de rayon R, un fil tendu tire vers le centre de courbure
avec un effort par unite de longueur T / R (un fil tendu autour d'un cylindre le serre de la meme
facon). La paroi fraiche cede donc vers l'interieur de la courbe de
    deplacement = courbe / R        (courbe en mm2, reglage appris des mesures ; ~0,5 sur ces pieces)
Sur un trou, le centre de courbure est le centre du trou : le trou sort plus petit lui aussi, ce qui
est l'observation courante en impression 3D.

Compensation : chaque point d'une paroi courbe est ecarte de son centre de courbure de courbe / R.
Une face droite ne bouge pas. Un coin n'est pas une courbe : il est laisse tel quel (voir curvature).

Limites : la loi vient de cinq points de mesure au pied a coulisse sur un seul filament et une seule
vitesse ; le rond de 60 mm de l'etalon ne la suit pas (lu +0,015 mm par cote au lieu de -0,02).
"""
import math

try:
    import numpy as np
except ImportError:                      # pragma: no cover
    np = None

WALL_TYPES = {"Outer wall", "Inner wall", "Overhang wall"}
WIN_MAX = 3.0          # mm : demi-fenetre de mesure de la courbure, le long de la paroi
WIN_MIN = 0.8
MIN_LEN = 6.0          # mm : pas de correction sur un contour plus court (rayon < 1 mm)
SEAM = 0.3             # mm : jeu de couture en dessous duquel le dernier sommet vaut le premier
CLOSE_GAP = 1.0        # mm : un contour dont les bouts sont plus proches que cela est ferme (couture)
CORNER = 20.0          # degres : au-dela, un sommet est un coin et non un morceau de courbe
SHIFT_MAX = 0.12       # mm : plafond du deplacement d'un point
NEAR, FAR = 1.0, 2.0   # mm : le remplissage a moins de NEAR d'une paroi la suit, plus rien au-dela de FAR


def curvature(P):
    """Courbure en chaque sommet d'un contour (1/mm, >= 0) et vecteur unitaire vers le centre de
    courbure. P : tableau (N, 2), contour ouvert ou ferme (ferme = bouts a moins de CLOSE_GAP).

    Un rond imprime est fait de petits segments droits : a chaque sommet le trajet tourne d'un petit
    angle. La courbure en un point est la somme des angles tournes autour de lui, ponderee par une
    fenetre en triangle de demi-largeur w (jusqu'a 3 mm, ou 2,5 segments), divisee par w : elle ne
    depend donc pas du decoupage. Un sommet ou le trajet tourne de plus de CORNER degres est un coin,
    pas une courbe : son angle n'est pas compte, une face droite et ses coins gardent une courbure 0.
    La fenetre fait aussi passer sans marche d'une face droite a un arc."""
    P = np.asarray(P, dtype=float)
    if len(P) >= 5 and math.hypot(P[0, 0] - P[-1, 0], P[0, 1] - P[-1, 1]) <= SEAM:
        Pu, dup = P[:-1], True                       # dernier sommet = premier, a la couture pres
    else:
        Pu, dup = P, False
    n = len(Pu)
    zero = np.zeros(len(P)), np.zeros((len(P), 2))
    if n < 4:
        return zero
    closed = dup or math.hypot(Pu[0, 0] - Pu[-1, 0], Pu[0, 1] - Pu[-1, 1]) <= CLOSE_GAP
    if closed:
        nxt = np.roll(Pu, -1, axis=0) - Pu           # segment qui part du sommet
    else:
        nxt = np.vstack([Pu[1:] - Pu[:-1], Pu[-1:] - Pu[-2:-1]])
    seg = np.hypot(nxt[:, 0], nxt[:, 1])
    total = float(seg.sum() if closed else seg[:-1].sum())
    if total < MIN_LEN:
        return zero
    s = np.concatenate([[0.0], np.cumsum(seg)[:-1]])
    prv = np.roll(nxt, 1, axis=0)                    # segment qui arrive au sommet
    turn = np.arctan2(prv[:, 0] * nxt[:, 1] - prv[:, 1] * nxt[:, 0], prv[:, 0] * nxt[:, 0] + prv[:, 1] * nxt[:, 1])
    lp, ln = np.roll(seg, 1), seg
    turn[(lp < 1e-9) | (ln < 1e-9)] = 0.0
    if not closed:
        turn[0] = turn[-1] = 0.0
    turn[np.abs(turn) > math.radians(CORNER)] = 0.0
    live = seg[seg > 1e-6]
    w = max(WIN_MIN, min(WIN_MAX, total / 8.0))
    w = min(max(w, 2.5 * float(np.median(live))), max(WIN_MAX, total / 8.0), 2.0 * WIN_MAX)
    ds = s[None, :] - s[:, None]
    if closed:
        ds = (ds + 0.5 * total) % total - 0.5 * total
    kern = np.clip(1.0 - np.abs(ds) / w, 0.0, None) / w
    kap_signed = kern @ turn
    # tangente au sommet : moyenne des deux segments ; normale a gauche = vers le centre si on tourne a gauche
    def unit(v):
        L = np.hypot(v[:, 0], v[:, 1])
        return v / np.maximum(L, 1e-12)[:, None]
    tan = unit(unit(prv) + unit(nxt))
    left = np.column_stack([-tan[:, 1], tan[:, 0]])
    kap = np.abs(kap_signed)
    direction = np.sign(kap_signed)[:, None] * left
    direction[kap < 1e-9] = 0.0
    if dup:
        kap = np.concatenate([kap, kap[:1]])
        direction = np.vstack([direction, direction[:1]])
    return kap, direction


def shift(P, coef, r_min=None):
    """Deplacement (N, 2) qui ecarte chaque sommet du contour de son centre de courbure de coef / R,
    plafonne a SHIFT_MAX. r_min (version 0.16) : rayon du plus petit rond mesure ; une courbe plus serree
    est corrigee comme lui (la loi n'est pas verifiee en dessous)."""
    kap, direction = curvature(P)
    if r_min:
        kap = np.minimum(kap, 1.0 / r_min)
    mag = np.minimum(SHIFT_MAX, coef * kap)
    return -mag[:, None] * direction


def kappa_at(loops, q, tol=0.3):
    """Courbure (1/mm) de la paroi au point de contact q : sommet le plus proche parmi les contours.
    0 si aucun contour ne passe a moins de tol."""
    best = None
    for P in loops:
        d = np.hypot(P[:, 0] - q[0], P[:, 1] - q[1])
        i = int(d.argmin())
        if best is None or d[i] < best[0]:
            best = (float(d[i]), P, i)
    if best is None or best[0] > tol:
        return 0.0
    return float(curvature(best[1])[0][best[2]])


def wall_paths(lo, hi, pos, nature, type_of, obj_of):
    """Trajets de paroi d'une couche : listes d'indices de lignes ; la premiere ligne de chaque liste
    est le deplacement qui amene au debut du trajet (son point d'arrivee en est le premier sommet)."""
    out, cur = [], None
    for i in range(max(lo, 1), hi):
        kd = nature[i]
        if kd is None:
            continue
        if kd == "e" and type_of[i] in WALL_TYPES and obj_of[i] is not None:
            if cur is None or obj_of[i] != obj_of[cur[-1]] or type_of[i] != type_of[cur[-1]]:
                if cur:
                    out.append(cur)
                j = i - 1                              # dernier mouvement avant le trajet : son arrivee
                while j > 0 and nature[j] is None:     # est le premier sommet (lignes sans mouvement sautees)
                    j -= 1
                cur = [j] if (nature[j] in ("e", "t") and pos[j] is not None) else []
            cur.append(i)
        elif cur:
            out.append(cur)
            cur = None
    if cur:
        out.append(cur)
    return [p for p in out if len(p) >= 4]


def layer_shifts(lo, hi, pos, nature, type_of, obj_of, coef, r_min=None):
    """{indice de ligne: (dx, dy)} pour les points de paroi d'une couche, et (sommets, deplacements)
    des parois qui bougent, pour entrainer le remplissage voisin."""
    out, W, D = {}, [], []
    if coef <= 0:
        return out, None
    for path in wall_paths(lo, hi, pos, nature, type_of, obj_of):
        P = np.array([pos[i] for i in path], dtype=float)
        d = shift(P, coef, r_min)
        if float(np.abs(d).max()) < 1e-4:
            continue
        for j, i in enumerate(path):
            out[i] = (float(d[j, 0]), float(d[j, 1]))
        W.append(P)
        D.append(d)
    if not W:
        return out, None
    return out, (np.vstack(W), np.vstack(D))


def follow(Q, moved):
    """Deplacement des points Q (remplissage, bouts de traits) qui suivent la paroi courbe voisine :
    celui du sommet de paroi le plus proche, entier a moins de NEAR, nul au-dela de FAR."""
    W, D = moved
    out = np.zeros((len(Q), 2))
    for a in range(0, len(Q), 512):
        q = Q[a:a + 512]
        d2 = (q[:, None, 0] - W[None, :, 0]) ** 2 + (q[:, None, 1] - W[None, :, 1]) ** 2
        j = d2.argmin(axis=1)
        dist = np.sqrt(d2[np.arange(len(q)), j])
        wgt = np.clip((FAR - dist) / (FAR - NEAR), 0.0, 1.0)
        out[a:a + 512] = wgt[:, None] * D[j]
    return out
