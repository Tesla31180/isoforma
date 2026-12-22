"""Proprietes matiere de depart (section 2.7 du document de conception).

alpha    : coefficient de dilatation lineaire, 1/K
t_lock   : temperature de figeage, degC (Tg si publiee, sinon point Vicat)
rho, cp  : masse volumique (kg/m3) et chaleur specifique (J/kg.K), pour le refroidissement
k_th     : conductivite thermique (W/m.K), pour la simulation (PLA 0,13 [6] ; autres : estimee 0,2)
calibrer : True si alpha (ou t_lock) n'a pas de source ouverte : valeur estimee, a recaler par les mesures
source   : d'ou viennent les valeurs (numeros des sources du document)

Version 0.9 :
flow     : (dans cryst) acceleration de la cristallisation a l'impression par rapport a la mesure au repos
cryst    : matiere semi-cristalline (nylon, polypropylene). Elle ne se fige pas a Tg mais en cristallisant,
           et la cristallisation ajoute son propre retrait. dict(k_max 1/s, t_max degC, d degC : vitesse de
           cristallisation de Ziabicki K(T) = k_max exp(-4 ln2 (T - t_max)^2 / d^2) ; n : exposant
           d'Avrami ; x_inf : taux de cristallinite atteint ; rho_a, rho_c : masses volumiques des phases
           amorphe et cristalline (g/cm3) ; dh : chaleur de fusion du cristal pur (J/kg) ; tg : transition
           vitreuse de la part restee amorphe, degC)
aniso    : matiere chargee de fibres courtes. Les fibres se couchent dans le sens du trait : la matiere
           retrecit peu le long du trait et beaucoup en travers. (dilatation le long du trait, en
           travers dans la couche, a travers les couches), 1/K. alpha reste la moyenne dans la couche.
"""
import re

# Vitesses de cristallisation : table de Ziabicki (Fundamentals of Fibre Formation, 1976), reprise par
# Zieminski 1986 [14] : cristallisabilite G = 1,064 k_max d = 35 K/s (PP), 6,8 K/s (PA6), 139 K/s (PA66).
# k_max, t_max et d du PP et du PA6 : valeurs de cette table citees de memoire, coherentes avec ces G ;
# a relire dans le livre.
# PP mesure a part par La Carrubba 2007 [13] : k_max 1,6 a 2,4, t_max 66 a 82, d 28 a 40, n 2 a 3,
# x_inf 0,54 a 0,55. Masses volumiques des phases et chaleurs de fusion : valeurs usuelles des manuels.
_PP = dict(k_max=0.55, t_max=65.0, d=60.0, n=3.0, x_inf=0.50, rho_a=0.855, rho_c=0.946, dh=207e3, tg=-10.0)
# Nylon : avec la vitesse au repos de la table, le calcul laisse le nylon imprime presque sans cristal,
# alors que les pieces imprimees en nylon sont bien cristallisees. L'ecoulement dans la buse accelere la
# cristallisation, et la grille (cellules d'un millimetre) lisse les rechauffements par les couches
# suivantes. flow = 10 est une estimation, choisie pour que la piece cristallise presque partout ; le
# retrait calcule y est tres sensible entre 1 et 10, peu au-dela : a recaler par les mesures.
_PA6 = dict(k_max=0.14, t_max=146.0, d=46.0, n=3.0, x_inf=0.30, rho_a=1.084, rho_c=1.23, dh=230e3, tg=50.0,
            flow=10.0)
# PA12 : n 2,24 a 2,90 et chaleur de fusion mesures [15] ; vitesse estimee (celle du PA6, decalee vers
# le point de fusion plus bas du PA12)
_PA12 = dict(k_max=0.14, t_max=110.0, d=46.0, n=2.5, x_inf=0.25, rho_a=0.99, rho_c=1.06, dh=209e3, tg=40.0,
             flow=10.0)


def _filled(c, part=0.8):
    """Matiere chargee : seule la matrice (environ 80 % de la masse) cristallise."""
    out = dict(c)
    out["x_inf"] = c["x_inf"] * part
    return out


MATERIALS = {
    "PLA":    dict(alpha=97e-6, t_lock=60.0, rho=1240, cp=1800, k_th=0.13, calibrer=False,
                   source="Tg 60 [6][7], Vicat 63 [5], cp 1800 [6], alpha 96 a 99e-6 mesure dans des pieces"
                          " imprimees [11]"),
    "PLA-CF": dict(alpha=40e-6, t_lock=54.0, rho=1290, cp=1500, calibrer=True,
                   aniso=(18e-6, 62e-6, 97e-6),
                   source="Vicat 54 [5] ; fibres : alpha reduit, estime ; rapport travers/long 3,4 mesure"
                          " sur de l'ABS carbone imprime [16]"),
    "PETG":   dict(alpha=65e-6, t_lock=77.5, rho=1270, cp=1500, calibrer=False,
                   source="Tg 77,5 DSC [9], Vicat 84 [5], alpha 65e-6 a 30 degC [9]"),
    "PCTG":   dict(alpha=65e-6, t_lock=80.0, rho=1230, cp=1500, calibrer=True,
                   source="proche du PETG [9], estime"),
    "PETG-CF": dict(alpha=35e-6, t_lock=78.0, rho=1300, cp=1400, calibrer=True,
                    aniso=(16e-6, 54e-6, 65e-6),
                    source="PETG [9] ; fibres : alpha reduit, estime ; rapport travers/long 3,4 [16]"),
    "ABS":    dict(alpha=90e-6, t_lock=105.0, rho=1040, cp=1500, calibrer=False,
                   source="Tg 105 [1] (104 [9]), alpha 90e-6 [1] (86 a 89e-6 dans des pieces imprimees [11],"
                          " 82e-6 a 30 degC [9])"),
    "ABS-CF": dict(alpha=46e-6, t_lock=105.0, rho=1100, cp=1400, calibrer=True,
                   aniso=(21e-6, 72e-6, 90e-6),
                   source="ABS [1] ; rapport travers/long 3,41 mesure sur de l'ABS a 20 % de carbone imprime"
                          " [16] ; a travers les couches : comme la matiere seule [17] ; niveau estime"),
    "ASA":    dict(alpha=95e-6, t_lock=103.0, rho=1070, cp=1500, calibrer=True,
                   source="Vicat 103 [5], alpha ~95e-6 estime"),
    "HIPS":   dict(alpha=80e-6, t_lock=95.0, rho=1040, cp=1500, calibrer=True,
                   source="estime"),
    "PC":     dict(alpha=75e-6, t_lock=149.0, rho=1190, cp=1250, calibrer=False,
                   source="Tg 149 DSC [9], alpha 62e-6 a 30 degC et 86e-6 a 130 degC [9] : moyenne"
                          " jusqu'au figeage"),
    "PC-CF":  dict(alpha=39e-6, t_lock=147.0, rho=1250, cp=1200, calibrer=True,
                   aniso=(18e-6, 60e-6, 75e-6),
                   source="PC [9] ; rapport travers/long 3,4 [16] ; niveau estime"),
    "PA":     dict(alpha=114e-6, t_lock=180.0, rho=1020, cp=1600, calibrer=True, cryst=_PA6,
                   source="alpha 114 a 175e-6 [10] (118 a 119e-6 dans des pieces imprimees [11]), Vicat 180 [5] ;"
                          " humidite : gonflement 0,5 a 1,5 % [10] ; cristallisation du PA6 [14]"),
    "PA12":   dict(alpha=120e-6, t_lock=150.0, rho=1010, cp=1700, calibrer=True, cryst=_PA12,
                   source="alpha estime (fiches : 100 a 150e-6) ; exposant d'Avrami et chaleur de fusion [15] ;"
                          " vitesse de cristallisation estimee"),
    "PA-CF":  dict(alpha=58e-6, t_lock=215.0, rho=1170, cp=1400, calibrer=True, cryst=_filled(_PA6),
                   aniso=(22e-6, 95e-6, 114e-6),
                   source="Vicat 215 [5] ; alpha 22 le long des fibres, 95 en travers [10] (14 et 86 dans des"
                          " pieces imprimees [11] ; 22 le long pour un PA6 a 30 % de verre [18])"),
    "PP":     dict(alpha=150e-6, t_lock=104.0, rho=900, cp=1920, k_th=0.2, calibrer=True, cryst=_PP,
                   source="alpha 150e-6, cp 1920, conductivite 0,2, cristallisation vers 104 degC [12] ;"
                          " vitesse de cristallisation [13][14]"),
    "PP-CF":  dict(alpha=66e-6, t_lock=104.0, rho=1120, cp=1700, k_th=0.25, calibrer=True,
                   cryst=_filled(_PP, 0.7), aniso=(30e-6, 102e-6, 150e-6),
                   source="PP [12] ; alpha 20 a 40e-6 pour un PP a 30 % de verre [19] ; rapport travers/long"
                          " 3,4 [16]"),
    "TPU":    dict(alpha=0.0, t_lock=22.0, rho=1210, cp=1800, calibrer=True,
                   source="souple, Tg sous l'ambiante : pas de compensation"),
}

# noms d'Orca (filament_type) -> famille
ALIASES = {
    "PLA": "PLA", "PLA+": "PLA", "PLA-S": "PLA", "PLA-AERO": "PLA", "PLA SILK": "PLA",
    "WOOD": "PLA", "PLA-WOOD": "PLA", "PLA WOOD": "PLA", "PLA-MATTE": "PLA", "PLA MATTE": "PLA",
    "PLA-CF": "PLA-CF", "PLA-GF": "PLA-CF",
    "PETG": "PETG", "PET": "PETG", "PETG-HF": "PETG", "PCTG": "PCTG",
    "PETG-CF": "PETG-CF", "PET-CF": "PETG-CF", "PETG-GF": "PETG-CF",
    "PCTG-CF": "PETG-CF", "PCTG-GF": "PETG-CF",
    "ABS": "ABS", "ABS-GF": "ABS-CF", "ABS-CF": "ABS-CF", "ASA": "ASA", "ASA-CF": "ABS-CF",
    "ASA-GF": "ABS-CF", "HIPS": "HIPS",
    "PC": "PC", "PC-ABS": "PC", "PC-CF": "PC-CF", "PC-GF": "PC-CF",
    "PA": "PA", "PA6": "PA", "PA66": "PA", "PA12": "PA12", "PA11": "PA12", "NYLON": "PA", "COPA": "PA",
    "PAHT": "PA",
    "PA-CF": "PA-CF", "PA6-CF": "PA-CF", "PA12-CF": "PA-CF", "PA11-CF": "PA-CF", "PAHT-CF": "PA-CF",
    "PA-GF": "PA-CF", "PA6-GF": "PA-CF", "PA12-GF": "PA-CF", "PPA-CF": "PA-CF", "PPA-GF": "PA-CF",
    "PP": "PP", "PP-CF": "PP-CF", "PP-GF": "PP-CF",
    "TPU": "TPU", "TPE": "TPU", "FLEX": "TPU",
}


def cryst_strain(c):
    """Retrait lineaire de cristallisation complete : un tiers du retrait de volume x_inf (1 - rho_a / rho_c)."""
    return c["x_inf"] * (1.0 - c["rho_a"] / c["rho_c"]) / 3.0


def prop(mat, key, default):
    return MATERIALS.get(mat, {}).get(key, default)


# noms reconnus n'importe ou dans le texte (PLABOIS, PLANATURAL) ; PA, PC, PP et PET, trop courts, non
INSIDE = ("PETG", "PCTG", "NYLON", "HIPS", "PLA", "ABS", "ASA", "TPU", "WOOD", "BOIS")
# fibres : une matiere a part, qui se retracte bien moins (PLACF, PETG CF10, PLA carbone)
FIBRES = re.compile(r"[ _-]*(?:(?:CF|GF)\d*(?![A-Z0-9])|CARBON\w*|FIB(?:RE|ER)\w*)")


def _plain(t):
    """Famille d'un nom sans fibres, ou None."""
    if t in ALIASES:
        return ALIASES[t]
    for k in sorted(ALIASES, key=len, reverse=True):
        # le nom doit s'arreter la ("PLA Basic", "PETG-XY") : "PPS" n'est pas du "PP"
        if t.startswith(k) and not t[len(k):len(k) + 1].isalnum():
            return ALIASES[k]
    for k in INSIDE:
        if k in t.replace("PLASTI", ""):             # "PLASTIC" n'est pas du PLA
            return ALIASES.get(k, "PLA")
    return None


def family(filament_type):
    """Famille de matiere a partir du filament_type d'Orca ; (famille, connue)."""
    t = (filament_type or "").strip().strip('"').upper()
    if t in ALIASES:
        return ALIASES[t], True
    base = FIBRES.sub("", t).strip(" _-")
    fam = _plain(base)
    if base != t:                                    # chargee de fibres : PA6CF comme PA6-CF
        fam = ALIASES.get(base + "-CF") or ALIASES.get("%s-CF" % fam, fam)
    return (fam, True) if fam else ("PLA", False)
