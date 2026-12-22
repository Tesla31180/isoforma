"""Apprentissage a partir des mesures apres impression (sections 9 et 12 du document de conception).

Chaque mesure (cote voulue V, moyenne des lectures M, a la hauteur z) est reliee a l'export exact
dans le journal, qui donne ce que la simulation prevoyait a cette hauteur et ce qui a ete applique :
    f(z)   retrait prevu, piece libre, k = 1
    d(z)   part du champ D (piece collee - piece libre), voir simulation.py
    e_app  agrandissement applique (plugin + Orca)
    f_z    retrait en hauteur prevu (k = 1), e_app_z agrandissement en hauteur applique

Modele de la mesure (ecart relatif r = M / V - 1, premier ordre) :
  largeur (sens X, Y, D...)  r = e_app - ((k + u_i) f + c d) + s_sens
                                 + sigma 2 (delta + eta b_1 + eta2 b_2 + pied g + tete g_t - b_app) / V
  hauteur totale (Z)         r = e_app_z - kz f_z + delta_z / V
    k, c, kz      par filament : ampleur du retrait, maintien du plateau (c = k b), retrait en hauteur
    delta         imprimante : decalage des contours par la largeur du trait (mm, + = vers l'exterieur ;
                  sigma = +1 pour une cote exterieure, -1 pour un trou), hors compensations XY d'Orca
                  (contour et trous, lues dans le journal et comptees dans e_app)
    s_x, s_y      imprimante : etirement des axes (reglage rotation_distance). Il se confond avec
                  l'ampleur du retrait tant qu'une seule matiere est mesuree : le plugin le compense
                  donc aussi, pour que la cote finale soit juste quel que soit le partage.
                  En direction quelconque (sens D) : s_sens = (s_x + s_y) / 2. L'equerre entre X
                  et Y est supposee reglee dans Klipper (version 0.7 : mesures en diagonale retirees).
    delta_z       imprimante : ecart de hauteur fixe (premiere couche, Z offset)
    eta, eta2     imprimante : poussee des couches pleines sur les parois, en part du chevauchement
                  (model/solid_layers.py). eta : plein en contact direct avec la paroi de surface (une
                  seule paroi, b_1 = chevauchement x largeur du trait plein) ; eta2 : plein derriere une
                  paroi interieure ou plus (b_2). b_app = ce que le plugin a deja rentre a cet export.
                  Appris du haut de la piece test et des points du plan de mesure de ses pieces.
    pied          imprimante : debord des premiers millimetres au-dessus du plateau (mm par cote au
                  niveau du plateau), g = foot_shape(z). Appris de la mesure a plat sur la table.
    tete          imprimante : debord des derniers millimetres sous le dessus de la piece (mm par cote
                  au ras du dessus), g_t = top_shape(profondeur sous le dessus). Version 0.9.1 : c'est
                  lui qui explique le haut de la piece test, plus large de 0,05 mm par cote sur trois
                  impressions quelle que soit la couche pleine rentree. Appris de la mesure du haut.
    u_i           ecart d'ampleur propre a l'impression i (a priori 0 +/- PRINT_SD) : deux impressions
                  ne sortent jamais tout a fait pareil ; les reglages qui se lisent par difference dans
                  une meme piece (plein, pied, maintien du plateau) ne prennent ainsi pas la variation
                  d'une impression a l'autre pour un effet.

Lecture au pied a coulisse (version 0.8.2). Machoires a plat, la lecture est la plus grande largeur de
la bande touchee : pour ces cases (piece test : tout en bas, bas, tout en haut), l'observation est
rattachee a la couche que les reglages courants prevoient la plus large (candidats de la bande, choix
refait jusqu'a stabilite). La premiere couche (patte d'elephant d'Orca) n'est pas candidate.
Hauteur totale : seule la derniere impression mesuree compte pour delta_z, le Z offset de
l'imprimante ayant pu etre regle entre deux pieces (rien a effacer dans mesures.csv).

Ecrasement de la premiere couche (version 0.17.2, idee de l'utilisateur) : la hauteur totale de chaque
impression donne aussi son ecrasement, mesure - (hauteur commandee - retrait en hauteur prevu + montee
deja appliquee), en mm (negatif = piece plus basse). Par filament, quand les 2 dernieres impressions
mesurees donnent le meme ecrasement a SQUISH_AGREE pres, le plugin monte d'autant les couches au-dessus
de la premiere, qui reste ecrasee pour l'accroche (actions/scale_z.py). Le Z offset retouche, les deux
hauteurs ne concordent plus : rien n'est compense jusqu'a ce que 2 nouvelles impressions concordent.
Le reste de l'apprentissage (ampleur, maintien du plateau, bords, ronds, retrait en hauteur) ne change pas.

Apprentissage partage : chaque reglage de matiere est la somme de trois niveaux,
    k = k_commun + ecart de la famille (PLA, PETG...) + ecart du filament (nom du profil Orca),
chacun avec son a priori. Un filament jamais mesure part donc de ce que sa famille a appris (un PLA
bois part du PLA normal). Une famille jamais mesuree part de la simulation brute (ampleur 1 +/- 0,3) :
seuls les defauts de l'imprimante, communs a toutes les matieres, lui servent (_estimate).

Tout est lineaire : on resout par moindres carres ponderes avec un a priori gaussien sur chaque
reglage (estimation bayesienne, dite MAP). L'a priori garde les reglages pres de la physique tant
que les mesures ne disent pas autre chose ; il separe aussi ce qui se confond (avec une seule
matiere, l'etirement des axes et l'ampleur du retrait se ressemblent : l'a priori tranche, une
deuxieme matiere les separe). Le bruit de mesure est estime a partir des lectures repetees, puis
ajuste pour que les ecarts restants soient coherents (variance d'imprimante en plus). Les mesures
aberrantes sont ecartees et signalees.

Verification : pour chaque filament mesure sur au moins 2 impressions, chaque impression est
predite par un apprentissage fait sans elle (validation croisee). C'est l'erreur qui compte pour
dire si la prediction est sous 10 %.
"""
import math

from . import test_piece as tp
from .inputs import first_name
from .materials import MATERIALS, family, prop
from .solid_layers import DEFAULT_UNIT, DEFAULT_UNIT_TOP, foot_shape, top_shape, under
from ..i18n import N_, T
from ..i18n import num as i18n_num

PRIORS = {
    "delta": (0.0, 0.05),      # mm
    "s": (0.0, 0.0005),        # 0,05 % : axes regles sur leur valeur theorique (courroie, vis)
    "dz": (0.0, 0.08),         # mm
    "eta": (0.5, 0.5),         # part du chevauchement qui pousse la paroi (0 = rien, 1 = tout), contact direct
    "eta2": (0.15, 0.25),      # idem derriere une paroi interieure : valeur prudente
    "pied": (0.0, 0.10),       # mm par cote : debord du bas de la piece au niveau du plateau
    "tete": (0.0, 0.10),       # mm par cote : debord du haut de la piece au ras du dessus
    "pied2": (0.0, 0.06),      # mm par cote : en plus ou en moins du pied, juste au-dessus du bas (solid_layers.under)
    "tete2": (0.0, 0.06),      # idem juste sous le dessus (positif = deborde plus, negatif = rentre)
    "courbe": (0.0, 0.5),      # mm2 : une paroi courbe de rayon R cede de courbe / R vers son centre (model/curves.py)
}
PICK_DIRECT, PICK_KEEP = 0.010, 0.005   # mm : preferences du choix de la couche lue (voir choose)
PRINT_SD = 0.06               # ecart d'ampleur d'une impression a l'autre (part du retrait)
# reglages de matiere : (moyenne, ecart-type du niveau commun, de la famille, du filament)
MAT_PRIORS = {
    "k": (1.0, 0.15, 0.24, 0.12),
    "c": (0.0, 0.20, 0.20, 0.10),
    "kz": (1.0, 0.30, 0.38, 0.15),
}
QTY = ("k", "c", "kz")
R_MIN_DEFAULT = 7.5           # mm : sans rond mesure plus petit, un rond de moins de 15 mm est corrige comme un 15 mm
NP = 11                       # reglages d'imprimante : delta, s_x, s_y, dz, eta, eta2, pied, tete, courbe
PRINTER_KEYS = ("delta", "s_x", "s_y", "dz", "eta", "eta2", "pied", "tete", "courbe", "pied2", "tete2")
PRINTER_PRIOR = {"delta": "delta", "s_x": "s", "s_y": "s", "dz": "dz", "eta": "eta", "eta2": "eta2", "pied": "pied",
                 "tete": "tete", "courbe": "courbe", "pied2": "pied2", "tete2": "tete2"}
SIGMA_READ_DEFAULT = 0.02     # mm, pied a coulisse au 1/50
SIGMA_EXTRA_MIN = 0.01        # mm, ecart minimal d'une impression a l'autre
SIGMA_HOLE = 0.04             # mm, en plus pour un trou : becs interieurs du pied a coulisse, lecture peu sure
OUTLIER_Z = 5.0
GOAL = 10.0                   # %
SQUISH_AGREE = 0.04           # mm : 2 impressions donnent le meme ecrasement (2 fois la precision du pied a coulisse)
SQUISH_MIN = 0.02             # mm : ecrasement plus petit, rien a compenser
SQUISH_MAX = 0.30             # mm : au-dela, ce n'est plus un ecrasement voulu : regler le Z offset
DEFAULT_ALPHA = MATERIALS["PLA"]["alpha"]


def total_sd(q):
    """Ecart-type a priori d'un reglage de matiere pour un filament jamais mesure."""
    _, s0, sf, sg = MAT_PRIORS[q]
    return math.sqrt(s0 * s0 + sf * sf + sg * sg)


# ------------------------------------------------------------------ algebre (sans NumPy)
def _solve_inv(H):
    """Inverse d'une matrice symetrique definie positive (Gauss-Jordan avec pivot)."""
    n = len(H)
    A = [list(H[i]) + [1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(A[r][col]))
        if abs(A[piv][col]) < 1e-300:
            raise ValueError("systeme singulier")
        A[col], A[piv] = A[piv], A[col]
        p = A[col][col]
        A[col] = [v / p for v in A[col]]
        for r in range(n):
            if r != col and A[r][col]:
                f = A[r][col]
                A[r] = [a - f * b for a, b in zip(A[r], A[col])]
    return [row[n:] for row in A]


# ------------------------------------------------------------------ liaison avec le journal
def fr(v, fmt="%.2f"):
    """Nombre a la francaise (virgule) pour les textes montres a l'utilisateur."""
    return i18n_num(v, fmt)


def _same(a, b):
    return (a or "").strip().lower() == (b or "").strip().lower()


def _entry_by_id(journal, ident):
    for e in journal:
        if e.get("id") == ident:
            return e
    return None


def find_entry(m, journal):
    """Export du journal qui correspond a la mesure : par id_export, sinon par filament ou matiere,
    piece et date (le plus recent avant la date de la mesure)."""
    if m.get("id_export"):
        return _entry_by_id(journal, m["id_export"]), "id"
    piece = (m.get("piece") or "").lower()
    mat = m.get("matiere") or ""
    fil = m.get("filament") or ""
    cands = []
    for e in journal:
        ref = first_name(e.get("reference"))
        if fil and not _same(ref, fil):
            continue
        if mat and not (e.get("matiere") == mat or _same(ref, mat)):
            continue
        if piece and not any(piece in o.lower() for o in e.get("objets", [])):
            continue
        if m.get("date") and e.get("date", 0) > m["date"] + 60:
            continue
        if m.get("compense") is True and not e.get("applique"):
            continue
        cands.append(e)
    if not cands:
        return None, None
    return max(cands, key=lambda e: e.get("date", 0)), "date"


def profile_at(entry, z):
    """(f, e_app, d, w) a la hauteur z, interpole entre les deux hauteurs voisines du profil
    (w = 1 si la couche a ete corrigee par le plugin)."""
    prof = entry.get("profil") or []
    if not prof:
        return None

    def cols(r):
        return (r[1], r[2], r[3] if len(r) > 3 else 0.0, r[4] if len(r) > 4 else (1 if entry.get("applique") else 0))
    prof = sorted(prof, key=lambda r: r[0])
    if z <= prof[0][0]:
        return cols(prof[0]) if prof[0][0] - z <= 1.0 else None
    if z >= prof[-1][0]:
        return cols(prof[-1]) if z - prof[-1][0] <= 1.0 else None
    for ra, rb in zip(prof, prof[1:]):
        if ra[0] <= z <= rb[0]:
            if rb[0] - ra[0] > 5.0:
                return None
            t = (z - ra[0]) / (rb[0] - ra[0]) if rb[0] > ra[0] else 0.0
            ca, cb = cols(ra), cols(rb)
            return (ca[0] + t * (cb[0] - ca[0]), ca[1] + t * (cb[1] - ca[1]), ca[2] + t * (cb[2] - ca[2]),
                    ca[3] if t < 0.5 else cb[3])
    return None


def plan_item(entry, m):
    """Cote du plan de mesure de l'export que la mesure remplit (valeurs prevues a ce point), ou None."""
    ident = (m.get("plan") or "").strip().upper()
    plans = (entry or {}).get("plan") or {}
    if not ident or not plans:
        return None
    piece = (m.get("piece") or "").strip().lower()
    for obj, items in plans.items():
        if piece and piece not in obj.lower():
            continue
        for it in items or []:
            if it.get("id") == ident and it.get("sens") == m.get("sens") and it.get("cote", "ext") == m.get("cote"):
                return it
    return None


def sliced_height(entry, piece, V):
    """Hauteur commandee par le G-code : haut de la derniere couche de la piece. Un modele de 40 mm
    tranche en couches de 0,24 mm finit a 40,08 mm : c'est la reference des mesures de hauteur totale,
    pour ne pas prendre l'arrondi des couches pour un defaut de premiere couche."""
    e = entry or {}
    name = (piece or "").strip().lower()
    hs = e.get("hauteurs") or {}
    for o, h in hs.items():
        if (name and name in o.lower()) or len(hs) == 1:
            if isinstance(h, (int, float)) and abs(h - V) <= 1.0:
                return float(h)
    prof = e.get("profil") or []
    if prof and len(e.get("objets") or []) <= 1:
        top = max(r[0] for r in prof)
        if abs(top - V) <= 1.0:
            return float(top)
    return V


def lift_at(entry, h):
    """Montee des couches du bas deja appliquee a cet export (version 0.17.2), a la hauteur h (mm) :
    leve_z en entier au-dessus de la rampe, en proportion dedans, rien sur la premiere couche."""
    e = entry or {}
    L = float(e.get("leve_z") or 0.0)
    if not L:
        return 0.0
    z1 = float(e.get("z1") or 0.0)
    R = float(e.get("leve_rampe") or 0.0)
    if R <= 0.0:
        return L
    return L * min(1.0, max(0.0, (h - z1) / R))


def squish_state(rows):
    """Etat de l'ecrasement d'un filament a partir de (impression, ecrasement en mm) du plus ancien au
    plus recent : aucune (pas de hauteur), attente (une seule), ecart (les 2 dernieres ne concordent pas),
    rien (elles concordent, ecrasement negligeable), actif (compense de leve mm), trop (au-dela de SQUISH_MAX)."""
    st = {"etat": "aucune", "mm": 0.0, "leve": 0.0, "n": len(rows),
          "valeurs": [round(d, 3) for _, d in rows[-2:]]}
    if not rows:
        return st
    last = rows[-1][1]
    if len(rows) == 1:
        st.update(etat="trop" if abs(last) > SQUISH_MAX else "attente", mm=last)
        return st
    prev = rows[-2][1]
    if abs(last - prev) > SQUISH_AGREE + 1e-9:
        st.update(etat="trop" if abs(last) > SQUISH_MAX else "ecart", mm=last)
        return st
    mean = 0.5 * (last + prev)
    if abs(mean) > SQUISH_MAX:
        st.update(etat="trop", mm=mean)
    elif abs(mean) < SQUISH_MIN:
        st.update(etat="rien", mm=mean)
    else:
        st.update(etat="actif", mm=mean, leve=-mean)
    return st


def squish_lines(st):
    """Phrase du rapport sur l'ecrasement de la premiere couche d'un filament (squish_state), ou []."""
    if not st or st["etat"] == "aucune":
        return []
    val = fr(-st["mm"]) + " mm"
    if st["etat"] == "attente":
        return [T("ecrasement de la premiere couche : %s sur la derniere impression mesuree. Pas encore compense :"
                  " il faut 2 impressions de ce filament qui donnent le meme, a %s mm pres.")
                % (val, fr(SQUISH_AGREE))]
    if st["etat"] == "ecart":
        a, b = st["valeurs"][-2:]
        return [T("ecrasement de la premiere couche : %s puis %s mm sur les 2 dernieres impressions, trop different"
                  " (Z offset retouche ?) : pas compense. La prochaine impression mesuree tranchera.")
                % (fr(-a), fr(-b))]
    if st["etat"] == "rien":
        return [T("ecrasement de la premiere couche : %s, le meme sur les 2 dernieres impressions : negligeable,"
                  " rien a compenser.") % val]
    if st["etat"] == "actif":
        return [T("ecrasement de la premiere couche : %s, le meme sur les 2 dernieres impressions : compense,"
                  " les couches au-dessus de la premiere montent de %s mm (la premiere reste ecrasee pour"
                  " l'accroche).") % (val, fr(st["leve"]))]
    return [T("ecrasement de la premiere couche : %s, trop pour etre compense (au plus %s mm) : regle le Z offset.")
            % (val, fr(SQUISH_MAX))]


def _cand(z=None, bu1=0.0, bu2=0.0, g=0.0, app=0.0, gt=0.0):
    return {"z": z, "bu1": float(bu1), "bu2": float(bu2), "g": float(g), "gt": float(gt), "app": float(app)}


def _width(c, eta, eta2, pied, tete, pied2=0.0, tete2=0.0):
    """Debord prevu du candidat c (mm par cote), compensation deja faite retiree."""
    return (eta * c["bu1"] + eta2 * c["bu2"] + pied * c["g"] + tete * c["gt"] + pied2 * under(c["g"])
            + tete2 * under(c["gt"]) - c["app"])


def _layer_cands(entry, piece=None):
    """Un candidat par couche du profil de l'export : poussee du plein par unite d'eta (contact
    direct) et d'eta2 (derriere des parois), part du pied et du haut, et ce que le plugin a deja rentre (mm).
      profil 0.9.1 (12 colonnes) : valeurs notees a l'export, part du haut comprise ;
      profil 0.8.2 (10 colonnes) : idem sans le haut, dont la part est calculee depuis la derniere couche ;
      profil 0.8 (8 colonnes) : une seule poussee par couche ; la couche du dessus ou du dessous
        (chevauchement des surfaces) est comptee en contact direct, le plein interieur derriere une paroi ;
      profil plus ancien : rien de note ; pour la piece test, valeurs typiques (3 couches pleines en
        bas et en haut, une seule paroi sur le dessus).
    La premiere couche ne porte ni plein ni pied (patte d'elephant d'Orca)."""
    rows = sorted((r for r in ((entry or {}).get("profil") or []) if len(r) >= 3), key=lambda r: r[0])
    out = []
    if not rows:
        return out
    pl = (entry or {}).get("plein") or {}
    half = 0.5 if pl.get("remplissage_avant") else 1.0
    u_tb = pl.get("ov_tb", 0.10) * pl.get("w_top", 0.4) * half
    u_in = pl.get("ov_in", 0.15) * pl.get("w_solid", 0.4) * half
    foot_app = float((entry or {}).get("pied") or 0.0)
    is_test = tp.KEY in (piece or "").lower()
    n = len(rows)
    z_top = rows[-1][0]
    for i, r in enumerate(rows):
        mid = 0.5 * (r[0] + (rows[i - 1][0] if i else 0.0))
        w = r[4] if len(r) > 4 else (1 if (entry or {}).get("applique") else 0)
        c = _cand(r[0], g=foot_shape(mid) if i else 0.0,
                  gt=r[10] if len(r) > 11 else top_shape(z_top - mid))
        if i == 0:
            pass
        elif len(r) >= 9:
            c["bu1"], c["bu2"] = r[5] * r[6], r[5] * r[8]
            c["app"] = r[5] * r[7] + (r[9] if len(r) > 9 else foot_app * c["g"] * (1 if w else 0))
            if len(r) > 11:
                c["app"] += r[11]
        elif len(r) == 8:
            unit = r[5] * r[6]
            surface = abs(r[6] - u_tb) < 5e-4 and (abs(u_tb - u_in) > 5e-4 or i == n - 1)
            c["bu1" if surface else "bu2"] = unit
            c["app"] = r[5] * r[7]
        elif is_test:
            if i == n - 1:
                c["bu1"] = DEFAULT_UNIT_TOP
            elif i >= n - 3 or i <= 2:
                c["bu2"] = DEFAULT_UNIT
        out.append(c)
    return out


def candidates(entry, z, m=None):
    """Candidats de l'observation : couches dont l'une donne la lecture (la plus large).
      1. point du plan de mesure (ses pieces) : valeurs notees a l'export pour ce point ;
      2. case de la piece test lue machoires a plat : couches de la bande touchee, plus la paroi nue ;
      3. sinon : la couche qui contient z."""
    m = m or {}
    if m.get("couches"):
        # cote d'un bord du plan de mesure (version 0.10) : une ligne par couche de la bande
        return [_cand(r[0], r[1], r[2], r[3], r[5], r[4]) for r in m["couches"]]
    if m.get("bu") is not None:
        return [_cand(z, m["bu"], m.get("bu2") or 0.0, m.get("g") or 0.0,
                      (m.get("bapp") or 0.0) + (m.get("gapp") or 0.0) + (m.get("tapp") or 0.0),
                      m.get("gt") or 0.0)]
    layers = _layer_cands(entry, m.get("piece"))
    if not layers:
        return [_cand(z)]
    band = tp.jaw_band(m.get("piece"), z)
    if band is not None:
        lo, hi = band
        prev = 0.0
        inside = []
        for i, c in enumerate(layers):
            mid = 0.5 * (c["z"] + prev)
            prev = c["z"]
            if i and lo - 1e-6 <= mid <= hi + 1e-6:
                inside.append(c)
        return inside + ([_cand(z)] if hi > tp.HEIGHT else []) or [_cand(z)]
    hit = next((c for c in layers if c["z"] >= z - 1e-6), layers[-1])
    if hit["z"] < z - 1.0:
        return [_cand(z)]
    if near_edge(hit):
        # lecture prise a 1-2 mm d'un bord avec le bout fin des machoires (version 0.11) : la plus large
        # des couches a moins de NEAR_HALF de la hauteur donnee
        return [c for c in layers if abs(c["z"] - hit["z"]) <= NEAR_HALF + 1e-6 and near_edge(c)] or [hit]
    return [hit]


NEAR_HALF = 0.5               # mm : demi-hauteur lue par le bout fin des machoires
NEAR_G = (0.15, 0.85)         # part du pied ou du haut entre ces valeurs : couche a 0,7-2,5 mm du bord


def near_edge(c):
    """Vrai si la couche candidate est juste au-dessus du bas ou juste sous un dessus."""
    return NEAR_G[0] < c.get("gt", 0.0) < NEAR_G[1] or NEAR_G[0] < c.get("g", 0.0) < NEAR_G[1]


def widest(entry, z, m=None, eta=0.0, eta2=0.0, pied=0.0, tete=0.0, pied2=0.0, tete2=0.0):
    """Candidat que ces reglages prevoient le plus large pour une lecture a la hauteur z : dict
    (z de la couche lue, bu1, bu2, g, gt, app). Sert aux essais et aux rapports."""
    cs = candidates(entry, z, m)
    return max(cs, key=lambda c: _width(c, eta, eta2, pied, tete, pied2, tete2))


def choose(o, eta, eta2, pied, tete=0.0, pied2=0.0, tete2=0.0):
    """Rattache l'observation au candidat prevu le plus large avec ces reglages ; True si le choix change."""
    cs = o.get("cands")
    if not cs:
        return False
    cur = o.get("pick")

    def width(i):
        # a largeur presque egale : le plein en contact direct d'abord (il pousse le plus), et le choix
        # deja fait ensuite, pour ne pas basculer d'une couche a l'autre sur un centieme
        return (_width(cs[i], eta, eta2, pied, tete, pied2, tete2)
                + (PICK_DIRECT if cs[i]["bu1"] > 0 else 0.0) + (PICK_KEEP if i == cur else 0.0))
    best = max(range(len(cs)), key=lambda i: (width(i), -i))
    changed = cur != best
    c = cs[best]
    o.update(pick=best, bu1=c["bu1"], bu2=c["bu2"], g=c["g"], gt=c["gt"],
             y=o["y0"] + o["sign"] * 2.0 * c["app"] / o["V"])
    return changed


# ------------------------------------------------------------------ place des reglages
class Layout:
    """Place de chaque reglage dans le vecteur : imprimante, niveau commun, familles, filaments."""

    def __init__(self, groups, prints=()):
        self.fam_of = dict(groups)                       # filament -> famille
        self.fams = sorted(set(self.fam_of.values()))
        self.groups = sorted(self.fam_of)
        self.f0 = NP + len(QTY)
        self.g0 = self.f0 + len(QTY) * len(self.fams)
        self.u0 = self.g0 + len(QTY) * len(self.groups)   # ecart d'ampleur de chaque impression
        self.prints = sorted(set(prints))
        self.print_idx = {name: self.u0 + i for i, name in enumerate(self.prints)}
        self.p = self.u0 + len(self.prints)
        self.pin = set()          # reglages tenus a 0 (une poussee ou un debord ne peut pas etre negatif)

    def idx(self, group, q, fam=None):
        """Indices des reglages qui s'additionnent pour la grandeur q (0 k, 1 c, 2 kz) du filament."""
        fam = self.fam_of.get(group, fam)
        out = [NP + q]
        if fam in self.fams:
            out.append(self.f0 + len(QTY) * self.fams.index(fam) + q)
        if group in self.fam_of:
            out.append(self.g0 + len(QTY) * self.groups.index(group) + q)
        return out

    def missing_var(self, group, q, fam=None):
        """Variance a priori des niveaux jamais mesures (famille ou filament)."""
        fam = self.fam_of.get(group, fam)
        _, _, sf, sg = MAT_PRIORS[QTY[q]]
        v = 0.0
        if fam not in self.fams:
            v += sf * sf
        if group not in self.fam_of:
            v += sg * sg
        return v


def _layout(obs):
    return Layout({o["grp"]: o["fam"] for o in obs},
                  {o["print"] for o in obs if o["kind"] == "xy" and o.get("journal")})


# ------------------------------------------------------------------ resultat
class MaterialFit:
    def __init__(self, name, fam=None):
        self.name = name
        self.family = fam or name
        self.k, self.c, self.kz = MAT_PRIORS["k"][0], MAT_PRIORS["c"][0], MAT_PRIORS["kz"][0]
        self.sk, self.sc, self.skz = total_sd("k"), total_sd("c"), total_sd("kz")
        self.base = "physique"    # point de depart : filament (mesure), famille, physique
        self.n_xy = self.n_z = 0
        self.prints = set()
        self.fit_pct = None       # ecart restant sur les mesures utilisees, % du retrait
        self.unc_pct = None       # incertitude de la prediction, % du retrait
        self.cv_pct = None        # erreur sur des impressions non utilisees, % du retrait
        self.cv_n = 0
        self.noise_pct = None     # part due a la precision des mesures, % du retrait

    @property
    def measured(self):
        return bool(self.n_xy or self.n_z)

    @property
    def b(self):
        return self.c / self.k if self.k else 0.0

    def applied(self):
        """(k, c, kz) bornes pour la correction : 0 <= b <= 1."""
        k = min(3.0, max(0.2, self.k))
        c = min(k, max(0.0, self.c))
        kz = min(3.0, max(0.0, self.kz))
        return k, c, kz


def _estimate(lay, theta, cov, name, fam):
    """MaterialFit du filament (mesure ou non) a partir des reglages appris. Matiere jamais mesuree :
    simulation brute (demande de l'utilisateur, 0.18) ; les defauts de l'imprimante servent quand meme."""
    mf = MaterialFit(name, fam)
    f = lay.fam_of.get(name, fam)
    if f not in lay.fams:
        return mf
    vals = []
    for q in range(len(QTY)):
        ii = lay.idx(name, q, fam)
        mean = sum(theta[i] for i in ii)
        var = sum(cov[i][j] for i in ii for j in ii) + lay.missing_var(name, q, fam)
        vals.append((mean, math.sqrt(max(0.0, var))))
    (mf.k, mf.sk), (mf.c, mf.sc), (mf.kz, mf.skz) = vals
    mf.family = f
    mf.base = "filament" if name in lay.fam_of else "famille"
    return mf


class Calibration:
    def __init__(self):
        self.materials = {}       # filaments mesures : nom du profil (ou matiere) -> MaterialFit
        self.printer = {k: PRIORS[PRINTER_PRIOR[k]][0] for k in PRINTER_KEYS}
        self.printer_sd = {k: PRIORS[PRINTER_PRIOR[k]][1] for k in PRINTER_KEYS}
        self.n_solid = 0          # mesures rattachees a du plein en contact direct avec la paroi
        self.n_solid2 = 0         # mesures rattachees a du plein derriere une paroi interieure
        self.n_foot = 0           # mesures dans le pied de la piece
        self.n_near = 0           # mesures a 1-2 mm d'un bord (juste au-dessus du bas, juste sous le dessus)
        self.n_curve = 0          # mesures sur une paroi courbe (rayon de moins de 100 mm)
        self.r_min = R_MIN_DEFAULT  # rayon du plus petit rond mesure (version 0.16) : en dessous, corrige comme lui
        self.n_top = 0            # mesures dans le haut de la piece
        self.details = []         # une entree par mesure lue : dict(..., note=...)
        self.n_used = 0
        self.sigma_read = SIGMA_READ_DEFAULT
        self.sigma_extra = SIGMA_EXTRA_MIN
        self.excluded = []
        self.layout = self.theta = self.cov = None
        self.squish = {}          # ecrasement de la premiere couche par filament (squish_state), version 0.17.2
        self.squish_last = None   # filament de la derniere hauteur mesuree

    def material(self, name, fam=None):
        """Reglages du filament : appris s'il a ete mesure, sinon tires de sa famille ou des autres
        matieres mesurees, sinon physique seule."""
        key = (name or "").strip()
        if key in self.materials:
            return self.materials[key]
        for g, mf in self.materials.items():
            if _same(g, key):
                return mf
        if self.layout is None:
            return MaterialFit(key, fam)
        return _estimate(self.layout, self.theta, self.cov, key, fam or key.upper())

    def squish_for(self, name):
        """Etat de l'ecrasement de la premiere couche de ce filament (dict de squish_state), ou None."""
        key = (name or "").strip()
        if key in self.squish:
            return self.squish[key]
        for g, st in self.squish.items():
            if _same(g, key):
                return st
        return None

    def reduced(self, name, fam=None):
        """Covariance a posteriori de (delta, s_x, s_y, dz, eta, pied, tete, k, c, kz) pour ce filament : sert au
        choix des cotes du plan de mesure (model/measure_plan.py)."""
        keys = ("delta", "s_x", "s_y", "dz", "eta", "pied", "tete", "courbe", "pied2", "tete2")
        if self.layout is None:
            sd = [PRIORS[PRINTER_PRIOR[k]][1] for k in keys] + [total_sd(q) for q in QTY]
            return [[sd[i] ** 2 if i == j else 0.0 for j in range(len(sd))] for i in range(len(sd))]
        lay, cov = self.layout, self.cov
        key = (name or "").strip()
        for g in lay.fam_of:
            if _same(g, key):
                key = g
        groups = [[PRINTER_KEYS.index(k_)] for k_ in keys] + [lay.idx(key, q, fam) for q in range(len(QTY))]
        n = len(groups)
        C = [[sum(cov[i][j] for i in groups[a] for j in groups[b]) for b in range(n)] for a in range(n)]
        for q in range(len(QTY)):
            C[len(keys) + q][len(keys) + q] += lay.missing_var(key, q, fam)
        return C

    def report(self, name, inp=None, fam=None):
        out = []
        mf = self.material(name, fam)
        label = name if (not fam or _same(name, fam)) else T("%s (famille %s)") % (name, fam)
        notes = [d for d in self.details if d.get("note")]
        if not self.n_used:
            out.append(T("Apprentissage : pas encore de mesure exploitable, prediction physique seule"
                       " (ampleur 1,00, maintien du plateau 0, retrait en hauteur 1,00)."))
        else:
            out.append(T("Apprentissage : %d mesure(s) utilisee(s), precision de tes lectures %.3f mm,"
                       " ecart restant d'une mesure a l'autre %.3f mm.") % (self.n_used, self.sigma_read, self.sigma_extra))
        if not mf.measured:
            if self.n_used:
                if mf.base == "famille":
                    where = T("des autres filaments %s mesures") % mf.family
                    out.append(T("  %s : pas encore mesure ; depart tire %s : ampleur %.2f +/- %.2f, maintien du"
                               " plateau %.2f, retrait en hauteur %.2f.") % (label, where, mf.k, mf.sk, mf.b, mf.kz))
                else:
                    out.append(T("  %s : pas encore mesure, valeurs physiques (les defauts de l'imprimante appris"
                               " servent quand meme).") % label)
        else:
            out.append(T("  %s : %d largeur(s), %d hauteur(s), %d impression(s)") % (label, mf.n_xy, mf.n_z, len(mf.prints)))
            out.append(T("    ampleur du retrait   %.2f +/- %.2f   (1 = physique seule)") % (mf.k, mf.sk))
            out.append(T("    maintien du plateau  %.2f +/- %.2f   (0 = aucun, 1 = le bas garde sa forme collee)")
                       % (mf.b, mf.sc / max(mf.k, 0.2)))
            out.append(T("    retrait en hauteur   %.2f +/- %.2f") % (mf.kz, mf.skz))
            if mf.fit_pct is not None:
                out.append(T("    ecart restant sur tes mesures : %.0f %% du retrait (dont %.0f %% de precision de lecture)")
                           % (mf.fit_pct, mf.noise_pct or 0.0))
            if mf.unc_pct is not None:
                out.append(T("    incertitude de la prediction : +/- %.0f %% du retrait") % mf.unc_pct)
            if mf.cv_pct is not None:
                verdict = T("objectif < %.0f %% atteint") % GOAL if mf.cv_pct < GOAL else T("objectif < %.0f %% pas encore atteint") % GOAL
                out.append(T("    verification sur %d impression(s) non utilisee(s) : erreur %.0f %% du retrait -> %s")
                           % (mf.cv_n, mf.cv_pct, verdict))
            else:
                out.append(T("    verification : il faut au moins 2 impressions mesurees de ce filament"))
        out += ["    " + line for line in squish_lines(self.squish_for(name))]
        others = [g for g in sorted(self.materials) if not _same(g, name)]
        if others:
            out.append(T("  autres filaments appris : ") + ", ".join(
                T("%s (ampleur %.2f)") % (g, self.materials[g].k) for g in others))
        no_t = [d for d in self.details if "t_absente" in d and not d.get("note")]
        with_t = [d for d in self.details if "t_corr" in d and not d.get("note")]
        if with_t:
            corr = max(abs(d["t_corr"]) for d in with_t)
            out.append(T("  temperature de mesure prise en compte sur %d ligne(s) (%s)") % (
                len(with_t), T("jusqu'a %.3f mm de correction") % corr if corr >= 0.0005 else
                T("la meme que celle de l'atelier : rien a corriger")))
        if no_t:
            out.append(T("  temperature de mesure non notee sur %d ligne(s) : supposee egale a celle de l'atelier"
                       " de la fiche (%.0f degC). Note-la dans la colonne temp_mesure_c : 1 degC d'ecart"
                       " fausse la mesure d'environ 2 %% du retrait.") % (len(no_t), no_t[0]["t_absente"]))
        out += ["  " + a for a in self.advice(inp)]
        for d in notes:
            where = T("fiche") if d.get("source") == "fiche" else "mesures.csv"
            out.append(T("  %s ligne %s : %s") % (where, d.get("ligne", "?"), d["note"]))
        return out

    def advice(self, inp=None):
        """Reglages a changer (compensations XY d'Orca, premiere couche) et ce que le plugin compense.
        inp : reglages actuels (donnees de l'export, ou entree du journal), pour reperer une compensation
        d'Orca en doublon avec ce que les mesures disent."""
        out = []
        p, sd = self.printer, self.printer_sd
        d, sdd = p["delta"], sd["delta"]
        cur = {"contour": _current(inp, "xy_contour"), "trous": _current(inp, "xy_hole")}
        significant = abs(d) >= 0.02 and abs(d) > 2 * sdd
        rec = {"contour": -d if significant else 0.0, "trous": d if significant else 0.0}
        off = {k: cur[k] is not None and abs(cur[k] - rec[k]) >= max(0.03, 2 * sdd) for k in cur}
        if significant and (any(off.values()) or None in cur.values()):
            line = (T("Imprimante : sans compensation, les contours sortent %s de %s mm par côté (largeur du trait)."
                    " Dans Orca, règle « Compensation XY du contour » à %s mm et « Compensation XY des trous » à %s mm")
                    % (T("plus larges") if d > 0 else T("plus étroits"), fr(abs(d)), fr(-d, "%+.2f"), fr(d, "%+.2f")))
            if None not in cur.values():
                line += T(" (actuellement %s et %s)") % (fr(cur["contour"], "%+.2f"), fr(cur["trous"], "%+.2f"))
            out.append(line + ".")
        elif not significant and self.n_used:
            for key, name, what in (("contour", T("Compensation XY du contour"), T("tes contours")),
                                    ("trous", T("Compensation XY des trous"), T("tes trous"))):
                if off[key]:
                    out.append(T("Imprimante : « %s » est à %s mm dans Orca, alors que tes mesures montrent que %s"
                               " sortent à la bonne taille sans elle (le plugin corrige déjà le retrait). Remets-la"
                               " à 0 : sinon %s sortent %s mm trop %s.") % (
                                   name, fr(cur[key]), what, what, fr(2 * abs(cur[key])),
                                   (T("grands") if cur[key] > 0 else T("petits")) if key == "trous" else
                                   (T("larges") if cur[key] > 0 else T("étroits"))))
        moved = [(ax, p["s_" + ax]) for ax in ("x", "y")
                 if abs(p["s_" + ax]) >= 5e-4 and abs(p["s_" + ax]) > 2 * sd["s_" + ax]]
        if moved:
            out.append(T("Imprimante : étirement des axes appris et compensé par le plugin : ") + ", ".join(
                "%s %s %%" % (ax.upper(), fr(100 * v, "%+.2f")) for ax, v in moved)
                + T(" (si tu changes rotation_distance dans Klipper, retire les anciennes lignes de mesures.csv)."))
        # premiere couche (version 0.17.2) : un ecrasement regulier est compense par le plugin (couches du
        # bas montees) ; on ne conseille de toucher au Z offset que s'il depasse SQUISH_MAX
        sq = self.squish.get(self.squish_last) if self.squish_last else None
        if sq is not None and sq["etat"] == "trop":
            dz = sq["mm"]
            out.append(T("Imprimante : ta dernière pièce mesurée sort %s de %s mm (première couche %s), trop pour"
                       " que le plugin le compense (au plus %s mm). %s la buse %s (Z offset).")
                       % (T("plus haute") if dz > 0 else T("plus basse"), fr(abs(dz)),
                          T("pas assez écrasée") if dz > 0 else T("trop écrasée"), fr(SQUISH_MAX),
                          T("Descends") if dz > 0 else T("Monte"), T("de 0,05 mm à la fois")))
        if self.n_solid or self.n_solid2:
            line = (T("Imprimante : là où le remplissage plein touche directement la paroi extérieure (une seule"
                    " paroi, comme sur la couche du dessus), il la pousse de %s fois son chevauchement (± %s, %s)")
                    % (fr(p["eta"]), fr(sd["eta"]), T("appris sur %d mesure(s) du haut") % self.n_solid
                       if self.n_solid else T("valeur de départ")))
            if self.n_solid2 and p["eta2"] < 0.005:
                line += (T(" ; derrière une paroi intérieure, il ne la pousse pas (d'après %d mesure(s))."
                         " Le plugin rentre d'autant les seules couches concernées.") % self.n_solid2)
            else:
                line += (T(" ; derrière une paroi intérieure, de %s fois (± %s, %s). Le plugin rentre ces couches"
                         " d'autant.") % (fr(p["eta2"]), fr(sd["eta2"]), T("appris sur %d mesure(s)") % self.n_solid2
                                         if self.n_solid2 else T("valeur prudente : la paroi intérieure encaisse"
                                         " l'essentiel")))
            out.append(line)
        if self.n_foot and p["pied"] < 0.01 and sd["pied"] < 0.8 * PRIORS["pied"][1]:
            out.append(T("Imprimante : le bas de la pièce ne déborde pas (d'après %d mesure(s) du bas, pied à"
                       " coulisse à plat) : rien à rentrer.") % self.n_foot)
        elif self.n_foot and p["pied"] >= max(0.01, sd["pied"]):
            out.append(T("Imprimante : le bas de la pièce (premiers millimètres au-dessus du plateau) déborde de"
                       " %s mm par côté (± %s, appris sur %d mesure(s) du bas, pied à coulisse à plat) : le"
                       " plugin le rentre selon une courbe douce qui s'efface vers 3,5 mm de haut. La première"
                       " couche reste réglée par la compensation de patte d'éléphant d'Orca.")
                       % (fr(max(0.0, p["pied"])), fr(sd["pied"]), self.n_foot))
        if self.n_top and p["tete"] < 0.01 and sd["tete"] < 0.8 * PRIORS["tete"][1]:
            out.append(T("Imprimante : le haut de la pièce ne déborde pas (d'après %d mesure(s) du haut) : rien"
                       " à rentrer.") % self.n_top)
        elif self.n_top and p["tete"] >= max(0.01, sd["tete"]):
            out.append(T("Imprimante : le haut de la pièce (derniers millimètres sous le dessus) déborde de"
                       " %s mm par côté (± %s, appris sur %d mesure(s) du haut) : le plugin le rentre selon"
                       " une courbe douce qui s'efface vers 3,5 mm sous le dessus.")
                       % (fr(max(0.0, p["tete"])), fr(sd["tete"]), self.n_top))
        for key, where in (("pied2", T("juste au-dessus du bas (1 à 2 mm du plateau)")),
                           ("tete2", T("juste sous le dessus (1 à 2 mm sous le dessus)"))):
            if self.n_near and abs(p[key]) >= max(0.01, sd[key]):
                out.append(T("Imprimante : %s, la pièce %s de %s mm par côté (± %s, d'après tes mesures à cet"
                           " endroit) : le plugin %s d'autant sur cette zone.")
                           % (where, T("déborde") if p[key] > 0 else T("est rentrée"), fr(abs(p[key])), fr(sd[key]),
                              T("la rentre") if p[key] > 0 else T("la ressort")))
        if self.n_curve and p["courbe"] >= max(0.05, sd["courbe"]):
            out.append(T("Imprimante : les ronds sortent plus petits que voulu, d'autant plus qu'ils sont petits"
                       " (%s mm² ± %s, appris sur %d mesure(s) de paroi courbe) : un rond de 15 mm perd %s mm"
                       " au diamètre, un rond de 40 mm %s mm. Le plugin écarte chaque paroi courbe du centre de"
                       " sa courbe d'autant ; les faces droites ne bougent pas.")
                       % (fr(p["courbe"]), fr(sd["courbe"]), self.n_curve, fr(4.0 * p["courbe"] / 15.0),
                          fr(4.0 * p["courbe"] / 40.0)))
        elif self.n_curve and sd["courbe"] < 0.6 * PRIORS["courbe"][1]:
            out.append(T("Imprimante : les ronds ne sortent pas plus petits que les faces droites (d'après %d"
                       " mesure(s) de paroi courbe) : rien à corriger.") % self.n_curve)
        return out


def _current(inp, key):
    """Reglage actuel d'Orca : attribut des donnees de l'export ou cle d'une entree du journal."""
    if inp is None:
        return None
    v = inp.get(key) if isinstance(inp, dict) else getattr(inp, key, None)
    try:
        return float(v) if v is not None else None
    except (TypeError, ValueError):
        return None


# ------------------------------------------------------------------ observations
def _family_of(text):
    fam, known = family(text)
    return fam if known else (text or "").strip().upper()


def _observations(measures, journal, t_room=22.0, all_z=None):
    """Construit les observations utilisables. Chaque observation : dict avec y, V, n, kind, axe...
    all_z : liste qui recoit toutes les hauteurs totales, anciennes impressions comprises (ecrasement)."""
    obs, details = [], []
    for m in measures:
        d = dict(m)
        details.append(d)
        entry, how = find_entry(m, journal)
        if m.get("id_export") and entry is None:
            d["note"] = T("export %s introuvable dans le journal du plugin : mesure ignorée") % m["id_export"]
            continue
        fam = (entry or {}).get("matiere") or _family_of(m.get("matiere"))
        if not fam and (m.get("filament") or "").strip():
            fam = family(m["filament"])[0]
        if not fam:
            d["note"] = T("matière inconnue (export introuvable dans le journal) : mesure ignorée")
            continue
        # nom du profil de filament note a l'export (le premier s'il y en avait plusieurs : la version 0.5
        # gardait toute la liste)
        grp = (first_name((entry or {}).get("reference")) or m.get("filament") or m.get("matiere") or fam).strip()
        d["matiere"], d["filament"] = fam, grp
        Mbar = sum(m["mesures"]) / len(m["mesures"])
        V = m["voulu"]
        r = Mbar / V - 1.0
        # mesure faite a une autre temperature que la reference de l'export : la piece est plus grande
        # de alpha (T_mesure - T_reference) ; on la ramene a la reference
        t_ref = (entry or {}).get("t_room", t_room)
        tm = m.get("temp_mesure")
        if tm is not None:
            if not (0.0 <= tm <= 45.0):
                d["note"] = T("température de mesure %s °C hors limites (0 à 45) : mesure ignorée") % fr(tm, "%.1f")
                continue
            alpha = (entry or {}).get("alpha") or prop(fam, "alpha", DEFAULT_ALPHA)
            r -= alpha * (tm - t_ref)
            d["t_corr"] = alpha * (tm - t_ref) * V
        else:
            d["t_absente"] = t_ref
        if abs(r) > 0.05:
            d["note"] = T("écart de plus de 5 %% avec la cote voulue (%s / %s) : faute de frappe ?") % (fr(Mbar), fr(V))
            continue
        o = {"grp": grp, "fam": fam, "V": V, "n": len(m["mesures"]), "readings": m["mesures"], "detail": d,
             "print": (entry or {}).get("id") or "%s|%s" % (m.get("piece"), m.get("date")),
             "journal": entry is not None, "date": (entry or {}).get("date") or 0}
        if m["sens"] == "Z":
            if entry is None or entry.get("f_z") is None:
                d["note"] = T("hauteur totale : export introuvable dans le journal, ou fait en calcul rapide : mesure ignorée")
                continue
            e_app_z = entry.get("e_app_z", entry.get("eps_orca_z", 0.0))
            # reference : hauteur commandee par le G-code (40,08 mm pour 40 mm en couches de 0,24 mm)
            h_cmd = sliced_height(entry, m.get("piece"), V)
            lift = lift_at(entry, h_cmd)       # couches du bas deja montees de l'ecrasement (0.17.2)
            if m.get("compense") is False and how != "id":
                e_app_z = entry.get("eps_orca_z", 0.0)
                lift = 0.0
            if h_cmd != V:
                d["hauteur_tranchee"] = h_cmd
            if lift:
                d["montee_appliquee"] = round(lift, 3)
            o.update(kind="z", y=r + V / h_cmd - 1.0 - e_app_z - lift / V, f=entry["f_z"], leve=lift)
            if o["f"] < 1e-5:
                d["note"] = T("retrait en hauteur prévu nul : mesure ignorée")
                continue
        else:
            z = m["hauteur"]
            # piece test : tube rond, courbure connue, dehors comme dans le trou
            kap = 4.0 / V if tp.KEY in (m.get("piece") or "").lower() else 0.0
            item = plan_item(entry, m)
            if item is not None:
                hit = (item["f"], item["e_app"], item["d"], item["w"])
                m = dict(m, bu=item.get("bu", 0.0), bapp=item.get("bapp", 0.0), bu2=item.get("bu2", 0.0),
                         g=item.get("g", 0.0), gapp=item.get("gapp", 0.0), gt=item.get("gt", 0.0),
                         tapp=item.get("tapp", 0.0), couches=item.get("couches"))
                if item.get("bord") in ("bas2", "haut2"):
                    o["near"] = True
                kap = item.get("kap")
                if kap is None and item.get("plat") and m["cote"] == "ext":
                    kap = 4.0 / V              # plan d'avant la 0.11 : lecture sur un rond, diametre = cote voulue
                kap = kap or 0.0
                if item.get("plat") and m["cote"] == "ext":
                    # courbe faite de segments droits : le pied a coulisse se cale sur les plats
                    r += item["plat"] / V
                    d["plat"] = item["plat"]
                d["point_plan"] = item["id"]
            elif entry is not None:
                hit = profile_at(entry, z)
                if not kap and m.get("rond"):
                    kap = 4.0 / V              # lecture libre sur un rond : diametre = cote voulue
                if m["cote"] == "ext" and tp.KEY in (m.get("piece") or "").lower():
                    # piece test : rond tranche en segments droits, lecture sur les plats (version 0.10)
                    r += tp.FACET / V
                    d["plat"] = tp.FACET
            if entry is not None:
                if hit is None:
                    d["note"] = T("hauteur %s mm hors de la pièce exportée : mesure ignorée") % fr(z, "%.1f")
                    continue
                f, e_app, dd, w = hit
                if m.get("compense") is False and how != "id":
                    e_app, w = entry.get("eps_orca", 0.0), 0
                # parois courbes deja ecartees de leur centre par le plugin a cet export
                if kap and w:
                    rmin = entry.get("courbe_rmin")
                    r -= entry.get("courbe", 0.0) * (min(kap, 2.0 / rmin) if rmin else kap) / V
                # etirement des axes deja compense par le plugin a cet export
                sx, sy = entry.get("s_x", 0.0) * w, entry.get("s_y", 0.0) * w
                e_app -= {"X": sx, "Y": sy}.get(m["sens"], 0.5 * (sx + sy))
                # compensations XY d'Orca : contour (cotes exterieures) et trous
                comp = entry.get("xy_contour", 0.0) if m["cote"] == "ext" else entry.get("xy_hole", 0.0)
                e_app += 2.0 * comp / V
            elif m.get("compense") is False:
                alpha = prop(fam, "alpha", DEFAULT_ALPHA)
                t_lock = prop(fam, "t_lock", 60.0)
                f = alpha * (t_lock - t_room) * (1.0 - math.exp(-z / (0.24 * V)))
                e_app, dd = 0.0, 0.0
                d["source_modele"] = T("modele simplifie")
            else:
                d["note"] = T("impression introuvable dans le journal du plugin : mesure ignorée (si elle a été" \
                            " imprimée sans le plugin, choisis « Imprimée sans le plugin » dans l'onglet Mesures," \
                            " ou mets non dans la colonne avec_plugin)")
                continue
            if f < 1e-5:
                d["note"] = T("trop près du plateau pour apprendre")
                continue
            sign = 1.0 if m["cote"] == "ext" else -1.0
            if kap:
                o["kap"] = kap
                d["courbure"] = round(kap, 5)
            cands = candidates(entry, z, m)
            if item is None and entry is not None and tp.KEY not in (m.get("piece") or "").lower() \
                    and all(near_edge(c) for c in cands):
                # sa piece, sans plan : hauteur donnee a 1-2 mm d'un bord = lecture « juste a cote du bord »
                o["near"] = True
                d["pres_du_bord"] = True
            if entry is not None and (m.get("compense") is False and how != "id"):
                cands = [dict(c, app=0.0) for c in cands]
            o.update(kind="xy", y0=r - e_app, f=f, d=dd, axis=m["sens"], sign=sign, cands=cands)
            choose(o, PRIORS["eta"][0], PRIORS["eta2"][0], PRIORS["pied"][0], PRIORS["tete"][0])
        obs.append(o)
    # hauteur totale : seule la derniere impression mesuree renseigne la premiere couche (Z offset)
    zs = [o for o in obs if o["kind"] == "z"]
    if all_z is not None:
        all_z.extend(zs)
    if zs:
        last = max(zs, key=lambda o: o["date"])["print"]
        for o in zs:
            if o["print"] != last:
                o["detail"]["note"] = (T("hauteur d'une impression plus ancienne : seule la dernière pièce mesurée"
                                       " compte pour la première couche (le Z offset a pu être réglé depuis)."
                                       " Rien à effacer."))
        obs = [o for o in obs if not (o["kind"] == "z" and o["print"] != last)]
    return obs, details


def _row(o, lay):
    """Coefficients de l'observation sur le vecteur de reglages."""
    a = [0.0] * lay.p
    if o["kind"] == "z":
        a[3] = 1.0 / o["V"]
        for i in lay.idx(o["grp"], 2, o["fam"]):
            a[i] = -o["f"]
        return a
    a[0] = o["sign"] * 2.0 / o["V"]
    for i, key in ((4, "bu1"), (5, "bu2"), (6, "g"), (7, "gt")):
        if o.get(key):
            a[i] = o["sign"] * 2.0 * o[key] / o["V"]
    # zones juste au-dessus du bas / juste sous le dessus : seules les lectures prises la (bout fin des
    # machoires) les renseignent ; une lecture a plat lit le bord lui-meme, ou cette part est presque nulle,
    # et la laisser jouer ferait deviner la forme du pied a partir de lectures qui ne la voient pas
    for i, key in ((9, "g"), (10, "gt")):
        if o.get("near") and o.get(key):
            a[i] = o["sign"] * 2.0 * under(o[key]) / o["V"]
    if o.get("kap"):
        a[8] = -o["kap"] / o["V"]      # paroi courbe : la lecture perd courbe x (1/R1 + 1/R2), dehors comme dans un trou
    up = lay.print_idx.get(o["print"])
    if up is not None:
        a[up] = -o["f"]
    ax = o["axis"]
    if ax == "X":
        a[1] = 1.0
    elif ax == "Y":
        a[2] = 1.0
    else:
        a[1] = a[2] = 0.5
    for i in lay.idx(o["grp"], 0, o["fam"]):
        a[i] = -o["f"]
    for i in lay.idx(o["grp"], 1, o["fam"]):
        a[i] = -o["d"]
    return a


def _read_var(o, sig_read):
    """Variance de lecture de l'observation (mm2) : moyenne de n lectures ; un trou se lit moins bien
    (becs interieurs, lecture trop petite des qu'ils ne sont pas sur le diametre)."""
    v = sig_read ** 2 / o["n"]
    if o["kind"] == "xy" and o["sign"] < 0:
        v += SIGMA_HOLE ** 2
    return v


def _prior(lay, k_priors=None):
    mu = [PRIORS[PRINTER_PRIOR[k]][0] for k in PRINTER_KEYS]
    sd = [PRIORS[PRINTER_PRIOR[k]][1] for k in PRINTER_KEYS]
    for q in QTY:
        mu.append(MAT_PRIORS[q][0])
        sd.append(MAT_PRIORS[q][1])
    kp = {str(n).strip().lower(): v for n, v in (k_priors or {}).items()}
    k0 = MAT_PRIORS["k"][0]
    for fam in lay.fams:
        for q in QTY:
            mu.append(kp[fam.lower()] - k0 if (q == "k" and fam.lower() in kp) else 0.0)
            sd.append(MAT_PRIORS[q][2])
    for g in lay.groups:
        fam = lay.fam_of[g].lower()
        for q in QTY:
            off = 0.0
            if q == "k" and g.lower() in kp and g.lower() != fam:
                off = kp[g.lower()] - kp.get(fam, k0)
            mu.append(off)
            sd.append(MAT_PRIORS[q][3])
    for _ in lay.prints:
        mu.append(0.0)
        sd.append(PRINT_SD)
    for i in lay.pin:
        mu[i], sd[i] = 0.0, 1e-4
    return mu, sd


def _fit(obs, lay, sig_read, sig_extra, k_priors=None):
    mu, sd = _prior(lay, k_priors)
    p = len(mu)
    H = [[0.0] * p for _ in range(p)]
    g = [0.0] * p
    for i in range(p):
        H[i][i] = 1.0 / sd[i] ** 2
        g[i] = mu[i] / sd[i] ** 2
    rows = []
    for o in obs:
        a = _row(o, lay)
        s2 = (_read_var(o, sig_read) + sig_extra ** 2) / o["V"] ** 2
        w = 1.0 / s2
        nz = [i for i, v in enumerate(a) if v]
        for i in nz:
            g[i] += w * a[i] * o["y"]
            for j in nz:
                H[i][j] += w * a[i] * a[j]
        rows.append((a, s2))
    cov = _solve_inv(H)
    theta = [sum(cov[i][j] * g[j] for j in range(p)) for i in range(p)]
    res = []
    for (a, s2), o in zip(rows, obs):
        pred = sum(ai * ti for ai, ti in zip(a, theta))
        res.append((o["y"] - pred, s2))
    return theta, cov, res, sd


def _p_eff(cov, sd):
    """Nombre de reglages vraiment fixes par les mesures (le reste est tenu par l'a priori)."""
    return sum(max(0.0, 1.0 - cov[i][i] / sd[i] ** 2) for i in range(len(sd)))


def _mat_value(theta, lay, o, q):
    return sum(theta[i] for i in lay.idx(o["grp"], q, o["fam"]))


def _shrink_rel(o, theta, lay):
    """Retrait vrai predit (relatif) pour l'observation, avec les reglages theta."""
    if o["kind"] == "z":
        return _mat_value(theta, lay, o, 2) * o["f"]
    return _mat_value(theta, lay, o, 0) * o["f"] + _mat_value(theta, lay, o, 1) * o["d"]


def _fit_full(obs, lay, sig_read, k_priors=None):
    """Ajuste aussi l'ecart d'une impression a l'autre (sig_extra) pour des ecarts coherents."""
    sig_extra = SIGMA_EXTRA_MIN
    for _ in range(4):
        theta, cov, res, sd = _fit(obs, lay, sig_read, sig_extra, k_priors)
        n = len(obs)
        if n < 3:
            break
        dof = max(1.0, n - _p_eff(cov, sd))
        excess = sum((r * o["V"]) ** 2 - _read_var(o, sig_read) for (r, _), o in zip(res, obs)) / dof
        new = math.sqrt(max(SIGMA_EXTRA_MIN ** 2, excess))
        if abs(new - sig_extra) < 1e-4:
            break
        sig_extra = new
    return theta, cov, res, sig_extra


POSITIVE = (4, 5, 6, 7, 8)    # eta, eta2, pied, tete, courbe : jamais negatifs


def _fit_bounded(obs, lay, sig_read, k_priors=None):
    """_fit_full, puis les poussees et le debord du pied que les mesures tirent sous 0 sont tenus a 0
    et l'ajustement refait. Renvoie aussi les ecarts-types d'avant (ceux des reglages tenus)."""
    lay.pin = set()
    out = _fit_full(obs, lay, sig_read, k_priors)
    free_sd = {}
    for _ in range(len(POSITIVE)):
        neg = [i for i in POSITIVE if i not in lay.pin and out[0][i] < 0.0]
        if not neg:
            break
        worst = min(neg, key=lambda i: out[0][i] / math.sqrt(out[1][i][i]))
        free_sd[worst] = math.sqrt(out[1][worst][worst])
        lay.pin.add(worst)
        out = _fit_full(obs, lay, sig_read, k_priors)
    return out + (free_sd,)


def _refit(obs, lay, sig_read, k_priors=None):
    """Ajustement complet ; les lectures « machoires a plat » sont rattachees a la couche prevue la
    plus large, puis l'ajustement est refait tant que ce choix change (au plus 6 fois)."""
    out = _fit_bounded(obs, lay, sig_read, k_priors)
    for _ in range(6):
        th = out[0]
        eta, eta2, pied, tete = (max(0.0, th[i]) for i in POSITIVE[:4])
        if not any([choose(o, eta, eta2, pied, tete, th[9] if o.get("near") else 0.0,
                           th[10] if o.get("near") else 0.0) for o in obs if o["kind"] == "xy"]):
            break
        out = _fit_bounded(obs, lay, sig_read, k_priors)
    return out


def _worst_outlier(obs, sig_read, k_priors):
    """(indice, t, ecart en mm) de la mesure la plus aberrante si t > OUTLIER_Z, sinon None."""
    best = None
    for i in range(len(obs)):
        train = obs[:i] + obs[i + 1:]
        lay_t = _layout(train)
        if obs[i]["grp"] not in lay_t.fam_of:
            continue
        th, cov, res, sd = _fit(train, lay_t, sig_read, SIGMA_EXTRA_MIN, k_priors)
        dof = len(train) - _p_eff(cov, sd)
        if dof < 2:
            continue
        s2 = sum((r * o["V"]) ** 2 for (r, _), o in zip(res, train)) / dof
        a = _row(obs[i], lay_t)
        nz = [j for j, v in enumerate(a) if v]
        pvar = sum(a[j] * a[k] * cov[j][k] for j in nz for k in nz)
        d = (obs[i]["y"] - sum(a[j] * th[j] for j in nz)) * obs[i]["V"]
        t = abs(d) / math.sqrt(s2 + _read_var(obs[i], sig_read) + pvar * obs[i]["V"] ** 2)
        if best is None or t > best[1]:
            best = (i, t, d)
    if best is not None and best[1] > OUTLIER_Z:
        return best
    return None


def _r_min(obs):
    """Rayon du plus petit rond EXTERIEUR mesure (version 0.17.8) : en dessous, un rond ou un trou est
    corrige comme lui. Un trou mesure ne fait pas descendre la limite : sur la piece test, le trou de 8 mm
    s'est resserre comme un rond de 15 mm, et non comme la loi des ronds le dit pour 8 mm (la paroi d'un
    trou est tenue par la matiere autour d'elle)."""
    kmax = max([o["kap"] for o in obs if o.get("kap", 0.0) >= 0.02 and o.get("sign", 1.0) > 0] or [0.0])
    return min(R_MIN_DEFAULT, 2.0 / kmax) if kmax else R_MIN_DEFAULT


def _clip_small_holes(obs):
    """Un trou plus serre que la limite des ronds compte pour l'apprentissage comme un rond a la limite
    (version 0.17.8), comme il est corrige : sinon il tire la loi des ronds vers le bas pour tous."""
    klim = 2.0 / _r_min(obs)
    for o in obs:
        if o.get("kap") and o.get("sign", 1.0) < 0 and o["kap"] > klim:
            o["kap"] = klim


def fit(measures, journal, t_room=22.0, k_priors=None):
    """Renvoie une Calibration a partir des mesures normalisees (measures_file) et du journal."""
    cal = Calibration()
    all_z = []
    obs, details = _observations(measures, journal, t_room, all_z)
    cal.details = details
    # precision des lectures (lectures repetees)
    num = den = 0.0
    for o in obs:
        n = len(o["readings"])
        if n >= 2:
            mean = sum(o["readings"]) / n
            num += sum((x - mean) ** 2 for x in o["readings"])
            den += n - 1
    if den >= 3:
        cal.sigma_read = max(0.005, math.sqrt(num / den))
    if not obs:
        return cal
    _clip_small_holes(obs)
    lay = _layout(obs)
    theta, cov, res, sig_extra, free_sd = _refit(obs, lay, cal.sigma_read, k_priors)
    # mesures aberrantes : chaque mesure est predite par un ajustement fait sans elle, et comparee a
    # l'ecart typique des autres (residu studentise externe) ; la pire est ecartee si elle depasse
    # OUTLIER_Z, puis on recommence (au plus 20 % des mesures)
    for _ in range(max(0, len(obs) // 5)):
        if len(obs) < 5:
            break
        worst = _worst_outlier(obs, cal.sigma_read, k_priors)
        if worst is None:
            break
        i, tval, dmm = worst
        o = obs.pop(i)
        o["detail"]["note"] = (T("mesure aberrante (écart de %s mm avec la prédiction faite sans elle) :"
                               " signalée, pas prise en compte") % fr(abs(dmm)))
        cal.excluded.append(o["detail"])
        lay = _layout(obs)
        theta, cov, res, sig_extra, free_sd = _refit(obs, lay, cal.sigma_read, k_priors)
    cal.sigma_extra = sig_extra
    cal.n_used = len(obs)
    cal.n_solid = sum(1 for o in obs if o.get("bu1"))
    cal.n_solid2 = sum(1 for o in obs if o.get("bu2"))
    cal.n_foot = sum(1 for o in obs if o.get("g", 0.0) >= 0.3)
    cal.n_top = sum(1 for o in obs if o.get("gt", 0.0) >= 0.3)
    cal.n_near = sum(1 for o in obs if o.get("near"))
    cal.n_curve = sum(1 for o in obs if o.get("kap", 0.0) >= 0.02)
    cal.r_min = _r_min(obs)
    for o in obs:
        if o.get("cands") and len(o["cands"]) > 1:
            o["detail"]["couche_lue"] = o["cands"][o["pick"]]["z"]
    cal.layout, cal.theta, cal.cov = lay, theta, cov
    for i, key in enumerate(PRINTER_KEYS):
        cal.printer[key] = 0.0 if i in lay.pin else theta[i]
        cal.printer_sd[key] = free_sd.get(i, math.sqrt(cov[i][i]))
    for g in lay.groups:
        mf = _estimate(lay, theta, cov, g, lay.fam_of[g])
        mine = [(o, r) for o, (r, _) in zip(obs, res) if o["grp"] == g]
        xy = [(o, r) for o, r in mine if o["kind"] == "xy"]
        mf.n_xy = len(xy)
        mf.n_z = len(mine) - len(xy)
        mf.prints = {o["print"] for o, _ in mine}
        if xy:
            sh2 = sum((_shrink_rel(o, theta, lay) * o["V"]) ** 2 for o, _ in xy) / len(xy)
            if sh2 > 0:
                rms = math.sqrt(sum((r * o["V"]) ** 2 for o, r in xy) / len(xy))
                mf.fit_pct = 100.0 * rms / math.sqrt(sh2)
                noise = math.sqrt(sum(cal.sigma_read ** 2 / o["n"] for o, _ in xy) / len(xy))
                mf.noise_pct = 100.0 * noise / math.sqrt(sh2)
                # incertitude sur la cote finale : retrait (k, c) moins l'etirement des axes (compense aussi)
                fb = sum(o["f"] for o, _ in xy) / len(xy)
                db = sum(o["d"] for o, _ in xy) / len(xy)
                grad = {1: -0.5, 2: -0.5}
                for i in lay.idx(g, 0):
                    grad[i] = grad.get(i, 0.0) + fb
                for i in lay.idx(g, 1):
                    grad[i] = grad.get(i, 0.0) + db
                var = sum(grad[a] * grad[b] * cov[a][b] for a in grad for b in grad)
                var += (PRINT_SD * fb) ** 2          # la prochaine impression a son propre ecart d'ampleur
                e = mf.k * fb + mf.c * db
                if e > 0:
                    mf.unc_pct = 100.0 * math.sqrt(max(0.0, var)) / e
        # validation croisee : chaque impression predite sans elle
        prints = sorted({o["print"] for o, _ in xy})
        if len(prints) >= 2:
            err2 = sh2 = 0.0
            n = 0
            for pname in prints:
                train = [o for o in obs if o["print"] != pname]
                test = [o for o, _ in xy if o["print"] == pname]
                lay_t = _layout(train)
                if g not in lay_t.fam_of:
                    continue
                th_t = _fit_bounded(train, lay_t, cal.sigma_read, k_priors)[0]
                for o in test:
                    pred = sum(ai * ti for ai, ti in zip(_row(o, lay_t), th_t))
                    err2 += ((o["y"] - pred) * o["V"]) ** 2
                    sh2 += (_shrink_rel(o, theta, lay) * o["V"]) ** 2
                    n += 1
            if n and sh2 > 0:
                mf.cv_pct = 100.0 * math.sqrt(err2 / sh2)
                mf.cv_n = len(prints)
        cal.materials[g] = mf
    for o, (r, s2) in zip(obs, res):
        o["detail"]["ecart_mm"] = r * o["V"]
    _squish(cal, all_z)
    return cal


def _squish(cal, all_z):
    """Ecrasement de la premiere couche, par filament et par impression (version 0.17.2) : hauteur
    mesuree moins hauteur commandee, retrait en hauteur prevu (kz appris) et montee deja appliquee
    retires. Les hauteurs ecartees comme aberrantes ne comptent pas."""
    excluded = {id(d) for d in cal.excluded}
    per = {}
    for o in all_z:
        if id(o["detail"]) in excluded:
            continue
        kz = cal.material(o["grp"], o["fam"]).applied()[2]
        d_mm = o["V"] * (o["y"] + kz * o["f"])
        o["detail"]["ecrasement_mm"] = round(d_mm, 3)
        per.setdefault(o["grp"], {}).setdefault(o["print"], []).append((o["date"], d_mm))
    last = None
    for g, prints in per.items():
        rows = sorted((max(x[0] for x in v), sum(x[1] for x in v) / len(v), p) for p, v in prints.items())
        cal.squish[g] = squish_state([(p, d_mm) for _, d_mm, p in rows])
        if last is None or rows[-1][0] > last[0]:
            last = (rows[-1][0], g)
    cal.squish_last = last[1] if last else None
