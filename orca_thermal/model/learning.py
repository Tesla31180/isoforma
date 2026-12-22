"""Journal des exports : a chaque export, le plugin note ce qu'il a prevu et applique, hauteur par
hauteur. Les mesures faites apres impression y sont reliees (model/calibration.py).

Entree du journal :
  id, date, matiere, objets, methode, applique, eps_orca, eps_orca_z,
  xy_contour, xy_hole   compensations XY d'Orca (contour, trous) a cet export, en mm
  t_room, alpha         temperature d'atelier visee et dilatation utilisees (reference des mesures)
  s_x, s_y              etirement des axes compense par le plugin (deja compte dans e_app)
  k_r, c, kz            reglages utilises a cet export
  profil                [[z, f, e_app, d], ...] : retrait prevu piece libre (k = 1), agrandissement
                        applique (plugin + Orca), part du champ D (adherence ; 0 en calcul rapide)
  f_z, e_app_z          retrait en hauteur prevu (k = 1) et agrandissement en hauteur applique
"""
import json
import os
import time

JOURNAL_MAX = 200


def parse_list(v):
    if isinstance(v, list):
        return v
    if isinstance(v, str) and v.strip():
        try:
            out = json.loads(v)
            return out if isinstance(out, list) else []
        except ValueError:
            return []
    return []


def load_journal(path):
    if not path or not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def save_journal(path, journal):
    if not path:
        return False
    try:
        d = os.path.dirname(os.path.abspath(path))
        os.makedirs(d, exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(journal[-JOURNAL_MAX:], f, separators=(",", ":"))
        os.replace(tmp, path)
        return True
    except OSError:
        return False


def new_id(journal, now=None):
    base = time.strftime("exp-%Y%m%d-%H%M%S", time.localtime(now if now is not None else time.time()))
    ids = {e.get("id") for e in journal}
    ident, n = base, 2
    while ident in ids:
        ident, n = "%s-%d" % (base, n), n + 1
    return ident


def journal_entry(inp, plans, params, applied, objects, now=None):
    """Calcul rapide. Profil : pour chaque couche, [z, f (k=1), e applique, 0] de l'objet le plus large."""
    prof = []
    for lp in plans:
        if not lp.objects:
            continue
        name, o = max(lp.objects.items(), key=lambda kv: kv[1]["rmax"])
        f = lp.eps_free * (1.0 - o["beta"])
        e_app = (1.0 - 1.0 / (1.0 + o["s"]) if applied else 0.0) + inp.eps_orca
        prof.append([round(lp.z or 0.0, 3), round(f, 7), round(e_app, 7), 0.0])
    return {
        "date": now if now is not None else time.time(),
        "matiere": getattr(inp, "famille", inp.matiere),
        "reference": getattr(inp, "reference", ""),
        "objets": sorted(objects),
        "k_r": params.get("k_r", 1.0),
        "applique": bool(applied),
        "methode": "rapide",
        "eps_orca": inp.eps_orca,
        "eps_orca_z": getattr(inp, "eps_orca_z", 0.0),
        "xy_contour": getattr(inp, "xy_contour", 0.0),
        "xy_hole": getattr(inp, "xy_hole", 0.0),
        "t_room": inp.t_room, "alpha": inp.alpha,
        "f_z": None,
        "profil": prof,
    }
