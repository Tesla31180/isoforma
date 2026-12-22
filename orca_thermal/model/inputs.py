"""Donnees d'entree du modele : lues dans le G-code, sinon dans la fiche, sinon valeurs par defaut.

Chaque valeur garde sa provenance ('G-code', 'fiche', 'defaut', 'matiere') pour le rapport.
La fiche (reglages du plugin) l'emporte toujours sur le G-code quand elle est remplie.
"""
import re

from .materials import MATERIALS, cryst_strain, family
from ..i18n import N_, T


class Inputs:
    def __init__(self):
        self.source = {}

    def set(self, key, value, source):
        setattr(self, key, value)
        self.source[key] = source

    def describe(self):
        rows = [
            ("matiere", T("Matiere"), "%s", ""),
            ("t_nozzle", T("Buse"), "%.0f", " degC"),
            ("t_bed", T("Plateau"), "%.0f", " degC"),
            ("enclosure", T("Imprimante"), "%s", ""),
            ("t_env", T("Air autour de la piece"), "%.0f", " degC"),
            ("t_room", T("Piece (atelier)"), "%.0f", " degC"),
            ("t_lock", T("Figeage (Tg/Vicat)"), "%.1f", " degC"),
            ("cryst_txt", T("Cristallisation"), "%s", ""),
            ("aniso_txt", T("Fibres"), "%s", ""),
            ("alpha", T("Dilatation"), "%.0f", " e-6/K"),
            ("eps_orca", T("Retrait deja compense par Orca"), "%.2f", " %"),
            ("eps_orca_z", T("Retrait en hauteur deja compense par Orca"), "%.2f", " %"),
        ]
        out = []
        for k, label, f, unit in rows:
            v = getattr(self, k, None)
            if v is None:
                continue
            if k == "alpha":
                v = v * 1e6
            if k == "eps_orca_z" and not v:
                continue
            if k in ("eps_orca", "eps_orca_z"):
                v = v * 100
            if k == "enclosure":
                v = T(v)
            out.append(T("%s : %s%s (%s)") % (label, f % v, unit, T(self.source.get(k, "?"))))
        return out


def _num(v):
    if v is None or v == "":
        return None
    try:
        return float(str(v).replace(",", "."))
    except ValueError:
        return None


def _last_m_value(doc, codes, stop):
    """Derniere valeur S d'une commande (M140/M190, M104/M109) avant la ligne stop."""
    val = None
    rx = re.compile(r"^(%s)\b.*?S(\d*\.?\d+)" % "|".join(codes), re.I)
    for l in doc.lines[:stop]:
        if l[:1] == "M":
            m = rx.match(l)
            if m:
                val = float(m.group(2))
    return val


def first_name(raw):
    """Nom du premier profil de filament ('"A";"B"' quand il y en a plusieurs)."""
    s = (raw or "").strip()
    if '";"' in s:
        s = s.split('";"')[0]
    return s.strip().strip('"').strip()


def gather(doc, fiche=None):
    """Inputs a partir du G-code et de la fiche (dict des reglages du plugin)."""
    fiche = fiche or {}
    inp = Inputs()
    # matiere
    ftype = doc.setting("filament_type", "")
    forced = (fiche.get("matiere") or "auto").strip()
    if forced and forced.lower() != "auto" and forced.upper() in MATERIALS:
        inp.set("matiere", forced.upper(), "fiche")
        known = True
    else:
        fam, known = family(ftype)
        if not known:                    # type inconnu : la matiere est peut-etre dans le nom du profil
            fam, known = family(first_name(doc.setting("filament_settings_id", "") or ""))
        inp.set("matiere", fam, "G-code (%s)" % (ftype or "?") if known else T("inconnue (%s), PLA par defaut") % ftype)
    inp.known_material = known
    # famille pour l'apprentissage : une matiere inconnue ne prend pas ce que le PLA a appris
    inp.famille = inp.matiere if known else (ftype or "?").upper()
    mat = MATERIALS[inp.matiere]
    inp.reference = first_name(doc.setting("filament_settings_id", "") or "")

    # temperatures de buse et de plateau (celles des couches courantes)
    second = doc.layers[1].start if len(doc.layers) > 1 else len(doc.lines)
    tn = doc.setting("nozzle_temperature", None, float) or _last_m_value(doc, ["M104", "M109"], second)
    inp.set("t_nozzle", tn or 210.0, "G-code" if tn else "defaut")
    third = doc.layers[2].start if len(doc.layers) > 2 else len(doc.lines)
    tb = _last_m_value(doc, ["M140", "M190"], third)
    inp.set("t_bed", tb if tb is not None else 60.0, "G-code" if tb is not None else "defaut")

    # environnement
    t_room = _num(fiche.get("temp_atelier"))
    inp.set("t_room", t_room if t_room is not None else 22.0, "fiche" if t_room is not None else "defaut")
    chamber = doc.setting("chamber_temperature", 0.0, float) or 0.0
    mode = (fiche.get("enceinte") or "auto").lower()
    if mode == "auto":
        closed = chamber > 0
        inp.set("enclosure", "fermee" if closed else "ouverte", "G-code")
    else:
        closed = mode.startswith("ferm")
        inp.set("enclosure", "fermee" if closed else "ouverte", "fiche")
    if closed:
        tc = _num(fiche.get("temp_caisson"))
        if tc is not None and mode != "auto":
            inp.set("t_env", tc, "fiche")
        elif chamber > 0:
            inp.set("t_env", chamber, "G-code")
        else:
            inp.set("t_env", tc if tc is not None else 35.0, "fiche" if tc is not None else "defaut")
    else:
        inp.set("t_env", inp.t_room, inp.source["t_room"])

    # matiere : valeurs physiques (forcables)
    a = _num(fiche.get("dilatation"))
    inp.set("alpha", a * 1e-6 if a else mat["alpha"], "fiche" if a else "matiere")
    tl = _num(fiche.get("temp_figeage"))
    inp.set("t_lock", tl if tl else mat["t_lock"], "fiche" if tl else "matiere")
    inp.rho, inp.cp = mat["rho"], mat["cp"]
    # version 0.9 : cristallisation (nylon, PP) et sens des fibres (matieres chargees)
    inp.cryst = mat.get("cryst")
    inp.aniso = mat.get("aniso")
    inp.t_env = min(inp.t_env, inp.t_lock + 50)
    if inp.cryst:
        c = inp.cryst
        inp.set("cryst_txt", T("la plus rapide vers %.0f degC, %.0f %% de cristal au plus, retrait propre"
                " jusqu'a %.2f %%") % (c["t_max"], 100 * c["x_inf"], 100 * cryst_strain(c)), "matiere")
    if inp.aniso:
        al, at, az = inp.aniso
        inp.set("aniso_txt", T("dilatation %.0f le long du trait, %.0f en travers, %.0f a travers les couches"
                " (e-6/K)") % (al * 1e6, at * 1e6, az * 1e6), "matiere")

    # ce qu'Orca compense deja
    shrink = doc.setting("filament_shrink", 100.0, float) or 100.0
    inp.set("eps_orca", 1.0 - shrink / 100.0, "G-code")
    shrink_z = doc.setting("filament_shrinkage_compensation_z", 100.0, float) or 100.0
    inp.set("eps_orca_z", 1.0 - shrink_z / 100.0, "G-code")
    inp.xy_contour = doc.setting("xy_contour_compensation", 0.0, float) or 0.0
    inp.xy_hole = doc.setting("xy_hole_compensation", 0.0, float) or 0.0
    inp.layer_height = doc.setting("layer_height", 0.2, float) or 0.2
    inp.arc_fitting = doc.setting("enable_arc_fitting", False, bool)
    return inp
