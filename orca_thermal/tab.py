"""Onglet "IsoForma Mesures" de la fenetre principale d'Orca (capacite Pages d'Orca 2.5).

On y tape les mesures faites apres impression, sans ouvrir mesures.csv :
  - en haut, la piece test (isoforma_piece_test.stl) : son plan de 12 cotes, pour chaque export qui l'a
    imprimee (version 0.17.3 ; avant, elle se mesurait dans « Tes propres pieces »). L'ancien tube de
    120 mm (orca_thermal_tour_120.stl, 13 cotes) reste mesurable, replie en bas de cette partie ;
  - ses propres pieces, reliees a l'export qui les a imprimees.
Les mesures restent rangees dans mesures.csv (toujours lisible dans LibreOffice Calc). Apres chaque
enregistrement, l'apprentissage est refait et affiche (model/calibration.py).

Messages JSON entre la page (tab_page.py) et le plugin :
  page -> plugin   {"action": ..., "req": n, ...}
    etat              etat complet : pieces test, exports recents, ses mesures, apprentissage (filament)
    signature         empreinte des fichiers, pour savoir s'il faut rafraichir la page
    enregistrer_test  mesures de la piece test d'un export : id_export, temp, cotes {cle: [l1, l2, l3]}
    ajouter_piece     une cote d'une de ses pieces : id_export (ou date et matiere), piece, sens, cote,
                      hauteur, voulue, mesures, temp, remarque
    enregistrer_plan  cotes du plan de mesure d'une de ses pieces : id_export, piece, temp,
                      cotes {lettre: {voulue, mesures [l1, l2, l3]}}
    supprimer         une ligne de ses pieces : ligne (numero), texte (contenu attendu, garde-fou)
    oublier           retire une impression des listes (impression annulee) : id_export. Ses lignes de
                      mesures.csv et son plan de mesure sont effaces ; l'export reste dans le journal,
                      marque « oubliee », et n'est plus propose
    repartir_de_zero  mesures.csv mis de cote sous un nom date (mesures_avant_...csv), un fichier vide le
                      remplace : l'apprentissage repart de la physique seule (gros changement d'imprimante)
    apprendre         etat avec l'apprentissage d'un autre filament : vue
    reprendre         le calcul demande est pret : suite (recue dans « calcul »), a renvoyer telle quelle
    vue               (avec toutes les actions) filament dont la page montre l'apprentissage
    force             (avec les trois actions qui ecrivent) ecrire meme si Calc a ouvert le fichier
    charger_piece     envoie isoforma_piece_test.stl a l'Orca ouverte (opener.py, version 0.17.1)
    verifier_piece    la piece est-elle arrivee ? avant : nombre de pieces sur le plateau avant l'envoi ;
                      le dossier du plugin n'est ouvert que si l'envoi a echoue
    ouvrir_dossier    ouvre le dossier du plugin dans l'explorateur de fichiers
  plugin -> page   {"type": "etat" | "signature" | "verrou" | "erreur" | "info", "req": n, "action": ..., ...}
    calcul            l'apprentissage est a refaire : il se fait dans un fil a part, pour ne pas figer Orca
                      (version 0.18) ; « pret » arrive quand il est fini, et la page demande « reprendre »
"""
import json
import math
import os
import re
import threading
import time

from . import __version__, opener
from .model import single_piece
from .model import calibration, learning, measure_plan, measures_file as mf, test_piece as tp
from .model.inputs import first_name
from .model.materials import MATERIALS, family
from . import i18n
from .i18n import N_, T

TAB_NAME = "IsoForma Mesures"
JOURNAL_NAME = "orca_thermal_journal.json"
MAX_EXPORTS = 40
MAX_OWN = 200
MAX_PLANS = 12          # exports recents dont la page recoit les plans de mesure
TYPO_MM = 1.5          # ecart a la cote voulue au-dela duquel la page demande s'il y a une faute de frappe
SPREAD_MM = 0.1        # lectures d'une meme cote plus ecartees : la page le signale
LOCK_TEXT = (N_("mesures.csv est ouvert dans LibreOffice Calc. Ferme-le avant d'enregistrer ici : sinon, quand tu"
             " l'enregistreras dans Calc, il effacera ce que tu as tapé ici."))


# ------------------------------------------------------------------ cotes de la piece test
def _key(h, sens, cote):
    if sens == "Z" or h is None or h == "":
        hs = ""
    else:
        hs = "%g" % float(h)
    return "%s|%s|%s" % (hs, sens, cote)


def _label(h, sens, cote):
    if sens == "Z":
        return T("Hauteur totale")
    h = float(h)
    edge = tp.edge_side(tp.STL_NAME, h)
    if edge:
        return (T("Tout en bas (pied de la pièce), sens %s") if edge == "bas"
                else T("Tout en haut (couche du dessus), sens %s")) % sens
    where = "bas" if h <= 0.2 * tp.HEIGHT else ("haut" if h >= 0.8 * tp.HEIGHT else "milieu")
    if cote == "int":
        return T("Trou en %s (%g mm), sens %s") % (T(where), h, sens)
    return T("%s (%g mm), sens %s") % (T(where).capitalize(), h, sens)


def _cotes():
    out = []
    for r in tp.template_rows("", "", "", tp.STL_NAME):
        h, s, c = r["hauteur_mm"], r["sens"], r["cote"]
        out.append({"cle": _key(h, s, c), "hauteur": h, "sens": s, "cote": c, "voulue": r["cote_voulue_mm"],
                    "libelle": _label(h, s, c), "conseil": r.get("remarque", "")})
    return out


COTES = _cotes()


def _row_key(row):
    return _key(mf.num(row.get("hauteur_mm")), mf._sens(row.get("sens")), mf._cote(row.get("cote")))


def _is_test_row(row):
    return bool((row.get("id_export") or "").strip()) and tp.KEY in (row.get("piece") or "").lower()


def _readings(row):
    return [(row.get(k) or "").strip() for k in mf.READINGS]


# ------------------------------------------------------------------ petites aides
def _paths(folder):
    return {"dossier": folder,
            "mesures": os.path.join(folder, mf.FILE_NAME),
            "journal": os.path.join(folder, JOURNAL_NAME),
            "plans": os.path.join(folder, measure_plan.PLANS_NAME),
            "verrou": os.path.join(folder, ".~lock.%s#" % mf.FILE_NAME)}


def _date_label(ts):
    if not ts:
        return ""
    try:
        return time.strftime("%d/%m/%Y %H:%M", time.localtime(float(ts)))
    except (TypeError, ValueError, OverflowError, OSError):
        return ""


def _id_time(ident):
    try:
        return time.mktime(time.strptime(ident[4:19], "%Y%m%d-%H%M%S"))
    except (TypeError, ValueError, OverflowError):
        return None


def _r(v, n=3):
    if v is None:
        return None
    v = float(v)
    return round(v, n) if math.isfinite(v) else None


def _clean_reading(x):
    """(texte a ecrire, None) ou (None, texte illisible)."""
    s = "" if x is None else str(x).strip()
    if not s:
        return "", None
    v = mf.num(s)
    if v is None or not (0.0 < v < 5000.0):
        return None, s
    return mf.format_number(v), None


def _clean_temp(x):
    s = "" if x is None else str(x).strip()
    if not s:
        return "", None
    v = mf.num(s)
    if v is None or not (0.0 <= v <= 45.0):
        return None, T("Température illisible ou hors limites (0 à 45 °C) : « %s ».") % s
    return mf.format_number(v), None


def _err(text):
    return {"type": "erreur", "message": text}


def _safe(obj):
    """Uniquement des types JSON (listes, dicts, textes, nombres finis)."""
    if isinstance(obj, dict):
        return {str(k): _safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return [_safe(v) for v in obj]
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if obj is None or isinstance(obj, (str, bool, int)):
        return obj
    return str(obj)


def object_name(raw):
    """Nom d'objet tel qu'Orca l'affiche : sans le suffixe _id_0_copy_0 ajoute dans le G-code."""
    return re.sub(r"(_id_\d+)?(_copy_\d+)?$", "", str(raw or "").strip()) or str(raw or "").strip()


def _newest_first(journal):
    return sorted((e for e in journal if isinstance(e, dict)), key=lambda e: e.get("date") or 0, reverse=True)


def _filament_of(entry):
    return first_name((entry or {}).get("reference")) or (entry or {}).get("matiere") or ""


# ------------------------------------------------------------------ lecture de l'etat
def signature(paths):
    out = []
    for key in ("mesures", "journal", "verrou"):
        try:
            st = os.stat(paths[key])
            out.append("%d:%d" % (st.st_mtime_ns, st.st_size))
        except OSError:
            out.append("-")
    return "|".join(out)


_CAL = {}             # dernier apprentissage : {empreinte des fichiers: Calibration ou exception}
_BUSY = set()         # empreintes en cours de calcul dans un fil
_LOCK = threading.Lock()


def _cal_key(paths):
    """Ce dont depend l'apprentissage : les fichiers (pas le verrou de Calc) et la langue des remarques."""
    return (paths["mesures"], signature(paths).rsplit("|", 1)[0], i18n.lang())


def _compute(key, measures, journal):
    t_room = next((e.get("t_room") for e in reversed(journal)
                   if isinstance(e, dict) and isinstance(e.get("t_room"), (int, float))), 22.0)
    try:
        cal = calibration.fit(measures, journal, t_room=t_room)
    except Exception as e:          # gardee : sinon la page redemanderait le meme calcul sans fin
        cal = e
    with _LOCK:
        _CAL.clear()
        _CAL[key] = cal
        _BUSY.discard(key)
    return cal


def _fit(paths, journal):
    """Apprentissage des fichiers actuels, garde tant qu'ils ne changent pas."""
    key = _cal_key(paths)
    with _LOCK:
        cal = _CAL.get(key)
    if cal is None:
        cal = _compute(key, mf.read(paths["mesures"]), journal)
    if isinstance(cal, Exception):
        raise cal
    return cal


def _fit_later(paths, post):
    """Lance l'apprentissage dans un fil s'il n'est pas deja connu. False : rien a attendre (deja fait, ou
    fil refuse par Orca : _fit le fera alors tout de suite). Les fichiers sont lus ici, pas dans le fil."""
    key = _cal_key(paths)
    with _LOCK:
        if key in _CAL:
            return False
        if key in _BUSY:
            return True
        _BUSY.add(key)

    def work():
        _compute(key, measures, journal)
        try:
            post({"type": "pret"})
        except Exception:           # onglet ferme entre-temps
            pass
    try:
        measures, journal = mf.read(paths["mesures"]), learning.load_journal(paths["journal"])
        threading.Thread(target=work, daemon=True).start()
    except Exception:
        with _LOCK:
            _BUSY.discard(key)
        return False
    return True


def _notes(cal):
    """{numero de ligne: raison} des mesures mises de cote, et numeros des mesures utilisees."""
    notes, used = {}, set()
    for d in cal.details:
        if d.get("source") != "fichier" or not d.get("ligne"):
            continue
        i = d["ligne"] - 1
        if d.get("note"):
            notes[i] = d["note"]
        else:
            used.add(i)
    return notes, used


def _status(i, notes, used):
    if i in notes:
        return "ignoree"
    return "utilisee" if i in used else ""


def _groups(table, journal, notes, used):
    by_id = {}
    for i, row in table.rows():
        if _is_test_row(row):
            by_id.setdefault(row["id_export"].strip(), []).append((i, row))
    entries = {e.get("id"): e for e in journal if isinstance(e, dict) and e.get("id")}
    out = []
    for ident in sorted(by_id, key=lambda x: (_id_time(x) or 0, x), reverse=True):
        rows = by_id[ident]
        e = entries.get(ident)
        first = rows[0][1]
        found = {}
        for i, row in rows:
            found.setdefault(_row_key(row), (i, row))
        cotes = []
        for c in COTES:
            i, row = found.get(c["cle"], (None, {}))
            cote = {"cle": c["cle"], "ligne": i, "mesures": _readings(row),
                    "etat": _status(i, notes, used) if i is not None else "", "note": notes.get(i, "")}
            if c["sens"] == "Z" and e is not None:
                # hauteur totale : comparee a la hauteur tranchee par Orca (40,08 mm en couches de 0,24),
                # comme le fait l'apprentissage
                V = float(c["voulue"])
                h = calibration.sliced_height(e, tp.STL_NAME, V)
                if abs(h - V) >= 0.005:
                    cote["tranchee"] = round(h, 3)
            cotes.append(cote)
        temp = next(((row.get("temp_mesure_c") or "").strip() for _, row in rows
                     if (row.get("temp_mesure_c") or "").strip()), "")
        when = (e or {}).get("date") or _id_time(ident) or mf.parse_date(first.get("date"))
        out.append({
            "id_export": ident,
            "date": _date_label(when),
            "filament": (first.get("filament") or "").strip() or _filament_of(e),
            "matiere": (first.get("matiere") or "").strip() or (e or {}).get("matiere", ""),
            "temp": temp,
            "n_mesurees": sum(1 for c in cotes if any(c["mesures"])),
            "dans_journal": e is not None,
            "avec_plugin": bool((e or {}).get("applique")),
            "cotes": cotes,
        })
    return out


def _exports(journal):
    out = []
    for e in _newest_first(journal):
        if not e.get("id") or e.get("oubliee"):
            continue
        objs = []
        for o in (e.get("objets") or []):
            name = object_name(o)
            if name and name not in objs:
                objs.append(name)
        out.append({"id": e["id"], "date": _date_label(e.get("date")), "filament": _filament_of(e),
                    "matiere": e.get("matiere") or "", "objets": objs, "applique": bool(e.get("applique")),
                    "piece_test": any(tp.KEY in o.lower() for o in objs), "proches": e.get("proches")})
        if len(out) >= MAX_EXPORTS:
            break
    return out


def _own(table, notes, used):
    out = []
    for i, row in table.rows():
        if _is_test_row(row):
            continue
        m = mf.normalize(row, i + 1)
        mean = sum(m["mesures"]) / len(m["mesures"]) if m else None
        V = m["voulu"] if m else mf.num(row.get("cote_voulue_mm"))
        sens_txt = (row.get("sens") or "").strip()
        out.append({
            "ligne": i, "texte": table.lines[i],
            "date": (row.get("date") or "").strip(),
            "piece": (row.get("piece") or "").strip(),
            "hauteur": (row.get("hauteur_mm") or "").strip(),
            "sens": mf._sens(sens_txt) if sens_txt else "",
            "cote": mf._cote(row.get("cote")),
            "voulue": _r(V), "moyenne": _r(mean, 4), "n": len(m["mesures"]) if m else 0,
            "ecart": _r(mean - V, 4) if (m and V) else None,
            "temp": (row.get("temp_mesure_c") or "").strip(),
            "filament": (row.get("filament") or "").strip(),
            "matiere": (row.get("matiere") or "").strip(),
            "id_export": (row.get("id_export") or "").strip(),
            "remarque": (row.get("remarque") or "").strip(),
            "plan": (row.get("plan") or "").strip().upper(),
            "etat": "incomplete" if m is None else _status(i, notes, used),
            "note": notes.get(i, ""),
        })
    out.reverse()                 # les plus recentes (en bas du fichier) d'abord
    return out[:MAX_OWN]


def _plan_rows(table):
    """Lignes deja remplies depuis un plan : (id_export, piece en minuscules, lettre) -> (numero, ligne)."""
    out = {}
    for i, row in table.rows():
        letter = (row.get("plan") or "").strip().upper()
        if letter and not _is_test_row(row):
            out[((row.get("id_export") or "").strip(), object_name(row.get("piece")).lower(), letter)] = (i, row)
    return out


def _plans(paths, journal, table, notes, used):
    """Plans de mesure des exports recents, avec ce qui a deja ete saisi :
    {id_export: [{nom, objet, vue, silhouette, pleines, temp, cotes: [...]}]}"""
    entries = {e.get("id"): e for e in journal if isinstance(e, dict) and e.get("id")}
    filled = _plan_rows(table)
    out = {}
    stored = measure_plan.load_plans(paths["plans"])
    # 0.17.3 : la piece test a sa partie en haut de l'onglet ; ses plans plus anciens y restent proposes
    older = [p for p in stored[:-MAX_PLANS] if isinstance(p.get("objets"), dict)
             and any(single_piece.is_piece(object_name(o)) for o in p["objets"])][-MAX_PLANS:]
    for p in reversed(older + stored[-MAX_PLANS:]):
        e = entries.get(p.get("id"))
        if e is None or e.get("oubliee") or not isinstance(p.get("objets"), dict):
            continue
        pieces = []
        for raw, dr in sorted(p["objets"].items()):
            if not isinstance(dr, dict):
                continue
            name = object_name(raw)
            if any(x["nom"] == name for x in pieces):
                continue        # copie du meme modele (plans d'avant la 0.17.4) : un seul plan, le premier
            cotes, temp = [], ""
            for d in dr.get("items") or []:
                d = measure_plan.localize(d)
                i, row = filled.get((p["id"], name.lower(), d.get("id")), (None, {}))
                temp = temp or (row.get("temp_mesure_c") or "").strip()
                cotes.append(dict(d, ligne=i, texte=table.lines[i] if i is not None else "", mesures=_readings(row),
                                  voulue=mf.num(row.get("cote_voulue_mm")) or d.get("voulue"),
                                  voulue_plan=d.get("voulue"),
                                  etat=_status(i, notes, used) if i is not None else "", note=notes.get(i, "")))
            pieces.append({"nom": name, "objet": raw, "vue": dr.get("vue"), "silhouette": dr.get("silhouette") or [], "profil": dr.get("profil") or [],
                           "pleines": dr.get("pleines") or [], "temp": temp, "cotes": cotes,
                           "test": single_piece.is_piece(name), "copies": int(dr.get("copies") or 1)})
        if pieces:
            out[p["id"]] = pieces
    return out


def _filaments(cal, journal):
    seen, out = set(), []
    for e in _newest_first(journal):
        f = _filament_of(e)
        if f and f.lower() not in seen:
            seen.add(f.lower())
            out.append(f)
    for g in sorted(cal.materials):
        if g.lower() not in seen:
            seen.add(g.lower())
            out.append(g)
    return out


def _family_for(fil, cal, journal):
    for e in _newest_first(journal):
        if calibration._same(_filament_of(e), fil) and e.get("matiere"):
            return e["matiere"]
    for g, m in cal.materials.items():
        if calibration._same(g, fil):
            return m.family
    return family(fil)[0]


def _latest(journal):
    """Dernier export : reglages actuels d'Orca (compensations XY), pour les conseils."""
    new = _newest_first(journal)
    return new[0] if new else None


def _summary(cal, journal, fil):
    if not fil:
        return None
    fam = _family_for(fil, cal, journal)
    m = cal.material(fil, fam)
    sq = cal.squish_for(fil)
    squish = None
    if sq and sq["etat"] != "aucune":
        # ecrasement de la premiere couche (version 0.17.2) : positif = piece plus basse que prevu
        squish = {"etat": sq["etat"], "mm": _r(-sq["mm"]), "leve": _r(sq["leve"]), "n": sq["n"]}
    return {
        "filament": fil, "famille": m.family, "mesure": m.measured, "base": m.base,
        "k": _r(m.k), "sk": _r(m.sk), "b": _r(m.b), "sb": _r(m.sc / max(m.k, 0.2)), "kz": _r(m.kz), "skz": _r(m.skz),
        "n_xy": m.n_xy, "n_z": m.n_z, "impressions": len(m.prints),
        "fit_pct": _r(m.fit_pct, 1), "noise_pct": _r(m.noise_pct, 1), "unc_pct": _r(m.unc_pct, 1),
        "cv_pct": _r(m.cv_pct, 1), "cv_n": m.cv_n, "objectif": calibration.GOAL, "retrait_100": _shrink_100(m),
        "ecrasement": squish,
        "rapport": cal.report(fil, _latest(journal), fam),
    }


def _starting_point(cal, journal, fil):
    """Une ligne du tableau « Tes filaments » : d'ou part la correction de ce filament."""
    m = cal.material(fil, _family_for(fil, cal, journal))
    return {"filament": fil, "famille": m.family, "base": m.base, "k": _r(m.k), "n": m.n_xy + m.n_z,
            "impressions": len(m.prints), "cv_pct": _r(m.cv_pct, 1)}


def _shrink_100(m):
    """Retrait habituel en mm sur 100 mm (pour dire l'erreur en mm), None pour une matiere qui cristallise."""
    p = MATERIALS.get(m.family)
    if not p or p.get("cryst") or not p["alpha"]:
        return None
    return _r(100.0 * m.k * p["alpha"] * (p["t_lock"] - 22.0))


def state(paths, filament=None, prefer=None):
    """Tout ce que la page affiche. filament : choisi dans la page ; prefer : a montrer en priorite
    (filament de la piece qu'on vient d'enregistrer)."""
    table = mf.Table(paths["mesures"])
    journal = learning.load_journal(paths["journal"])
    cal = _fit(paths, journal)
    notes, used = _notes(cal)
    groups = _groups(table, journal, notes, used)
    exports = _exports(journal)
    fils = _filaments(cal, journal)
    sel = None
    for want in (prefer, filament):
        sel = next((f for f in fils if want and calibration._same(f, want)), None)
        if sel:
            break
    if sel is None:
        default = (groups[0]["filament"] if groups else "") or (exports[0]["filament"] if exports else "")
        sel = next((f for f in fils if default and calibration._same(f, default)), fils[0] if fils else None)
    return {
        "version": __version__,
        "dossier": paths["dossier"],
        "fichier": paths["mesures"],
        "langue": i18n.lang(), "langue_choix": i18n.read_choice(os.path.dirname(paths["mesures"])),
        "langue_auto": i18n.auto_label(), "langue_orca": list(i18n.detected()), "langue_info": i18n.info(),
        "verrou": mf.locked(paths["mesures"]),
        "signature": signature(paths),
        "piece_test": tp.STL_NAME,
        "cotes": _cotes(),
        "seuil_faute_mm": TYPO_MM,
        "seuil_ecart_mm": SPREAD_MM,
        "pieces_test": groups,
        "exports": exports,
        "lectures_par_export": _readings_by_export(table),
        "n_lignes_mesurees": sum(1 for _, row in table.rows() if any(_readings(row))),
        "mes_pieces": _own(table, notes, used),
        "plans": _plans(paths, journal, table, notes, used),
        "matieres": sorted(MATERIALS),
        "filaments": fils,
        "filament": sel,
        "apprentissage": {
            "n_utilisees": cal.n_used,
            "n_ignorees": len(notes),
            "ignorees": [{"ligne": i + 1, "note": n} for i, n in sorted(notes.items())],
            "precision_mm": _r(cal.sigma_read),
            "dispersion_mm": _r(cal.sigma_extra),
            "conseils": cal.advice(_latest(journal)),
            "filaments": [_starting_point(cal, journal, f) for f in fils],
            "filament": _summary(cal, journal, sel),
        },
    }


def _readings_by_export(table):
    """{id_export: nombre de lignes de mesures.csv deja remplies} (pour la confirmation « Retirer »)."""
    out = {}
    for _, row in table.rows():
        ident = (row.get("id_export") or "").strip()
        if ident and any(_readings(row)):
            out[ident] = out.get(ident, 0) + 1
    return out


# ------------------------------------------------------------------ ecriture
def save_test(paths, msg):
    """Mesures de la piece test d'un export : ecrites dans ses lignes de mesures.csv."""
    ident = str(msg.get("id_export") or "").strip()
    if not ident:
        return _err(T("Choisis l'impression de la pièce test."))
    tval, terr = _clean_temp(msg.get("temp"))
    if terr:
        return _err(terr)
    given = msg.get("cotes") or {}
    if not isinstance(given, dict):
        return _err(T("Mesures illisibles."))
    clean, bad = {}, []
    for c in COTES:
        vals = given.get(c["cle"]) or []
        vals = list(vals)[:3] if isinstance(vals, (list, tuple)) else [vals]
        row = []
        for x in vals:
            v, wrong = _clean_reading(x)
            if wrong is not None:
                bad.append("%s : « %s »" % (c["libelle"], wrong))
                v = ""
            row.append(v)
        clean[c["cle"]] = row + [""] * (3 - len(row))
    if bad:
        return _err(T("Valeur illisible (%s). Tape un nombre, avec une virgule ou un point.") % ", ".join(bad))
    table = mf.Table(paths["mesures"])
    rows = [(i, r) for i, r in table.rows() if _is_test_row(r) and r["id_export"].strip() == ident]
    if not rows:
        return _err(T("Cette impression n'est plus dans mesures.csv. Rafraîchis la page."))
    found, drop = {}, []
    for i, r in rows:
        if (r.get("sens") or "").strip().upper() in ("D45", "D135") and not any(_readings(r)):
            drop.append(i)        # diagonales facultatives de la version 0.6, jamais remplies
            continue
        found.setdefault(_row_key(r), i)
    base = rows[0][1]
    template = {_key(t["hauteur_mm"], t["sens"], t["cote"]): t for t in tp.template_rows(
        ident, base.get("date", ""), base.get("matiere", ""), base.get("piece") or tp.STL_NAME,
        base.get("filament", ""))}
    n = 0
    for c in COTES:
        vals = clean[c["cle"]]
        filled = any(vals)
        n += 1 if filled else 0
        upd = dict(zip(mf.READINGS, vals))
        upd["temp_mesure_c"] = tval if filled else ""
        if c["cle"] in found:
            table.set(found[c["cle"]], upd)
        elif filled:              # ligne effacee a la main : recreee
            new = dict(template[c["cle"]])
            new.update(upd)
            table.append(new)
    table.delete(drop)
    table.save()
    fil = (base.get("filament") or "").strip()
    if not fil:
        e = next((x for x in learning.load_journal(paths["journal"]) if x.get("id") == ident), None)
        fil = _filament_of(e)
    return {"type": "ok", "n": n, "filament": fil}


SENS = ("X", "Y", "D", "Z")


def add_piece(paths, msg):
    """Une cote mesuree sur une de ses pieces : nouvelle ligne de mesures.csv."""
    journal = learning.load_journal(paths["journal"])
    ident = str(msg.get("id_export") or "").strip()
    e = next((x for x in journal if isinstance(x, dict) and x.get("id") == ident), None) if ident else None
    if ident and e is None:
        return _err(T("Impression introuvable dans le journal du plugin. Rafraîchis la page."))
    piece = str(msg.get("piece") or "").strip()
    if not piece:
        return _err(T("Donne le nom de la pièce (celui de l'objet dans Orca)."))
    sens = str(msg.get("sens") or "").strip().upper()
    if sens not in SENS:
        return _err(T("Choisis le sens de la mesure."))
    cote = "int" if str(msg.get("cote") or "").strip().lower() == "int" else "ext"
    V = mf.num(msg.get("voulue"))
    if V is None or not (0.0 < V < 5000.0):
        return _err(T("Donne la cote voulue, celle du modèle 3D, en mm."))
    h = None
    if sens != "Z":
        h = mf.num(msg.get("hauteur"))
        if h is None or not (0.0 < h < 5000.0):
            return _err(T("Donne la hauteur de la mesure au-dessus du plateau, en mm."))
    vals, bad = [], []
    for x in list(msg.get("mesures") or [])[:3]:
        v, wrong = _clean_reading(x)
        if wrong is not None:
            bad.append("« %s »" % wrong)
        elif v:
            vals.append(v)
    if bad:
        return _err(T("Lecture illisible : %s. Tape un nombre, avec une virgule ou un point.") % ", ".join(bad))
    if not vals:
        return _err(T("Tape au moins une lecture du pied à coulisse."))
    tval, terr = _clean_temp(msg.get("temp"))
    if terr:
        return _err(terr)
    if e is not None:
        date = time.strftime("%Y-%m-%d %H:%M", time.localtime(e.get("date") or time.time()))
        mat, fil = e.get("matiere") or "", first_name(e.get("reference"))
        avec = "oui" if e.get("applique") else "non"
    else:
        date = str(msg.get("date") or "").strip()
        if date and mf.parse_date(date) is None:
            return _err(T("Date illisible (exemple : 2026-12-04)."))
        date = date or time.strftime("%Y-%m-%d")
        mat = str(msg.get("matiere") or "").strip().upper()
        if not mat:
            return _err(T("Choisis la matière."))
        fil = str(msg.get("filament") or "").strip()
        avec = "non"
    remark = " ".join(str(msg.get("remarque") or "").split())
    if msg.get("rond") and sens != "Z" and not mf.is_round(remark):
        mark = T(mf.ROUND_MARK)
        remark = (mark + (": " if i18n.lang() == "en" else " : ") + remark) if remark else mark
    row = {"date": date, "matiere": mat, "piece": piece,
           "hauteur_mm": mf.format_number(h) if h is not None else "", "sens": sens, "cote": cote,
           "cote_voulue_mm": mf.format_number(V), "temp_mesure_c": tval, "avec_plugin": avec,
           "remarque": remark, "id_export": ident, "filament": fil}
    row.update(zip(mf.READINGS, vals + [""] * (3 - len(vals))))
    table = mf.Table(paths["mesures"])
    table.append(row)
    table.save()
    return {"type": "ok", "filament": fil or mat}


def save_plan(paths, msg):
    """Cotes du plan de mesure d'une de ses pieces : une ligne de mesures.csv par cote remplie."""
    ident = str(msg.get("id_export") or "").strip()
    piece = str(msg.get("piece") or "").strip()
    journal = learning.load_journal(paths["journal"])
    e = next((x for x in journal if isinstance(x, dict) and x.get("id") == ident), None)
    if e is None:
        return _err(T("Impression introuvable dans le journal du plugin. Rafraîchis la page."))
    plan = next((p for p in measure_plan.load_plans(paths["plans"]) if p.get("id") == ident), None)
    raw = next((o for o in ((plan or {}).get("objets") or {}) if object_name(o) == piece), None)
    if raw is None:
        return _err(T("Plan de mesure introuvable pour cette pièce. Rafraîchis la page."))
    tval, terr = _clean_temp(msg.get("temp"))
    if terr:
        return _err(terr)
    given = msg.get("cotes") or {}
    if not isinstance(given, dict):
        return _err(T("Mesures illisibles."))
    items = plan["objets"][raw].get("items") or []
    clean, bad = {}, []
    for d in items:
        g = given.get(d["id"]) or {}
        vals = []
        for x in list(g.get("mesures") or [])[:3]:
            v, wrong = _clean_reading(x)
            if wrong is not None:
                bad.append(T("cote %s : « %s »") % (d["id"], wrong))
                v = ""
            vals.append(v)
        vals += [""] * (3 - len(vals))
        V = mf.num(g.get("voulue")) if str(g.get("voulue") or "").strip() else d.get("voulue")
        if any(vals) and (V is None or not (0.0 < V < 5000.0)):
            bad.append(T("cote %s : cote voulue « %s »") % (d["id"], g.get("voulue")))
        clean[d["id"]] = (vals, V)
    if bad:
        return _err(T("Valeur illisible (%s). Tape un nombre, avec une virgule ou un point.") % ", ".join(bad))
    table = mf.Table(paths["mesures"])
    have = _plan_rows(table)
    date = time.strftime("%Y-%m-%d %H:%M", time.localtime(e.get("date") or time.time()))
    fil = first_name(e.get("reference"))
    n, drop = 0, []
    for d in items:
        vals, V = clean[d["id"]]
        key = (ident, piece.lower(), d["id"])
        filled = any(vals)
        if not filled:
            if key in have:
                drop.append(have[key][0])
            continue
        n += 1
        upd = dict(zip(mf.READINGS, vals))
        upd.update(temp_mesure_c=tval, cote_voulue_mm=mf.format_number(V))
        if key in have:
            table.set(have[key][0], upd)
        else:
            row = {"date": date, "matiere": e.get("matiere") or "", "piece": piece,
                   "hauteur_mm": mf.format_number(d["z"]) if d.get("sens") != "Z" and d.get("z") is not None else "",
                   "sens": d.get("sens"), "cote": d.get("cote", "ext"), "avec_plugin": "oui" if e.get("applique") else "non",
                   "remarque": T("plan %s : %s") % (d["id"], d.get("libelle", "")), "id_export": ident, "filament": fil,
                   "plan": d["id"]}
            row.update(upd)
            table.append(row)
    table.delete(drop)
    table.save()
    return {"type": "ok", "n": n, "filament": fil or e.get("matiere") or ""}


def delete_row(paths, msg):
    table = mf.Table(paths["mesures"])
    i, text = msg.get("ligne"), msg.get("texte")
    if not isinstance(text, str) or not mf.is_data(text):
        return _err(T("Ligne à supprimer illisible."))
    if isinstance(i, int) and 0 <= i < len(table.lines) and i != table.header_at and table.lines[i] == text:
        hits = [i]
    else:
        hits = [n for n, l in enumerate(table.lines) if l == text and n != table.header_at]
        if len(hits) != 1:
            return _err(T("mesures.csv a changé entre-temps : rafraîchis la page puis recommence."))
    table.delete(hits)
    table.save()
    return {"type": "ok"}


def forget_export(paths, msg):
    """Retire une impression des listes de l'onglet (impression annulee) : ses lignes de mesures.csv
    (cotes a remplir de la piece test, cotes de ses plans, autres cotes reliees a elle), son plan de
    mesure, et l'export est marque « oubliee » dans le journal (garde, pour ne rien casser)."""
    ident = (msg.get("id_export") or "").strip() if isinstance(msg.get("id_export"), str) else ""
    if not ident:
        return _err(T("Impression à retirer illisible."))
    table = mf.Table(paths["mesures"])
    hits = [(i, row) for i, row in table.rows() if (row.get("id_export") or "").strip() == ident]
    n_read = sum(1 for _, row in hits if any(_readings(row)))
    if hits:
        table.delete([i for i, _ in hits])
        table.save()
    measure_plan.drop_plans(paths["plans"], ident)
    journal = learning.load_journal(paths["journal"])
    marked = False
    for e in journal:
        if isinstance(e, dict) and e.get("id") == ident and not e.get("oubliee"):
            e["oubliee"] = True
            marked = True
    if marked:
        learning.save_journal(paths["journal"], journal)
    if not hits and not marked:
        return _err(T("Cette impression n'est déjà plus dans les listes : rafraîchis la page."))
    return {"type": "ok", "n": n_read}


def _backup_name(folder):
    stamp = time.strftime("%Y-%m-%d_%H%M")
    name = "mesures_avant_%s.csv" % stamp
    n = 2
    while os.path.exists(os.path.join(folder, name)):
        name = "mesures_avant_%s_%d.csv" % (stamp, n)
        n += 1
    return name


def reset_measures(paths, msg):
    """Repartir de zero : mesures.csv est mis de cote sous un nom date (le plugin ne le lit plus), un
    fichier vide le remplace. Les impressions, leurs plans de mesure et le journal restent."""
    src = paths["mesures"]
    folder = os.path.dirname(os.path.abspath(src))
    n = 0
    name = ""
    if os.path.exists(src):
        n = sum(1 for _, row in mf.Table(src).rows() if any(_readings(row)))
        name = _backup_name(folder)
        os.replace(src, os.path.join(folder, name))
    mf.ensure(src)
    return {"type": "ok", "n": n, "sauvegarde": name}


# ------------------------------------------------------------------ point d'entree
WRITERS = {"enregistrer_test": save_test, "ajouter_piece": add_piece, "supprimer": delete_row,
           "enregistrer_plan": save_plan, "oublier": forget_export, "repartir_de_zero": reset_measures}


def _done_text(action, res, st):
    learn = st["apprentissage"]
    tail = (T("Apprentissage refait sur %d mesure(s).") % learn["n_utilisees"]) if learn["n_utilisees"] else \
        T("Pas encore de mesure exploitable pour l'apprentissage.")
    if learn["n_ignorees"]:
        tail += T(" %d mise(s) de côté : la raison est dans « Précision ».") % learn["n_ignorees"]
    if action == "enregistrer_test":
        head = T("Enregistré : %d cote(s) sur %d.") % (res.get("n", 0), len(COTES))
    elif action == "ajouter_piece":
        head = T("Mesure ajoutée.")
    elif action == "enregistrer_plan":
        head = T("Plan de mesure enregistré : %d cote(s).") % res.get("n", 0)
    elif action == "oublier":
        head = T("Impression retirée des listes.")
        if res.get("n"):
            head += " " + T("%d cote(s) déjà tapée(s) effacée(s).") % res["n"]
    elif action == "repartir_de_zero":
        head = T("Mesures remises à zéro : l'apprentissage repart de la physique seule.")
        if res.get("sauvegarde"):
            head += " " + T("L'ancien fichier est gardé à côté, sous le nom %s (le plugin ne le lit plus).") \
                % res["sauvegarde"]
        return head
    else:
        head = T("Ligne supprimée.")
    return head + " " + tail


def _piece_path(folder):
    path = os.path.join(folder, single_piece.STL_NAME)
    single_piece.ensure_stl(path)
    return path


def _info(text, ok=True, **kw):
    out = {"type": "info", "ok": ok, "message": text}
    out.update(kw)
    return out


def _fallback(path, why):
    opened = opener.open_folder(path)
    if opened:
        return _info(why + " " + T("J'ai ouvert le dossier de la pièce test : glisse %s dans la fenêtre d'Orca, ou "
                                   "importe-le avec Ctrl+I.") % single_piece.STL_NAME, ok=False)
    return _info(why + " " + T("Importe la pièce avec Ctrl+I, depuis ce dossier : %s")
                 % os.path.dirname(path), ok=False)


def load_piece(folder, msg):
    """Boutons de la piece test : charger dans Orca, verifier qu'elle est arrivee, ouvrir le dossier."""
    action = msg.get("action")
    path = _piece_path(folder)
    if action == "ouvrir_dossier":
        if opener.open_folder(path):
            return _info(T("Dossier du plugin ouvert : choisis %s.") % single_piece.STL_NAME)
        return _info(T("Impossible d'ouvrir le dossier. Son chemin : %s") % os.path.dirname(path), ok=False)
    if action == "charger_piece":
        before = opener.object_count()
        opener.send_to_orca(path)
        return _info(T("Pièce test envoyée à Orca…"), verifier=True, avant=before)
    # verifier_piece
    res = opener.last_result()
    now = opener.object_count()
    before = msg.get("avant")
    # le dossier ne s'ouvre tout seul que si l'envoi a vraiment echoue (0.17.2) : une piece envoyee
    # mais pas encore vue sur le plateau donne seulement un conseil
    if res.get("ok") is False:
        return _fallback(path, T("Orca n'a pas pu recevoir la pièce."))
    if res.get("ok") and isinstance(before, int) and now is not None and now > before:
        return _info(T("La pièce test est sur le plateau, dans l'onglet Préparer. Garde son nom : c'est "
                       "grâce à lui que le plugin la reconnaît."))
    if not msg.get("encore"):
        return _info(T("Pièce test envoyée à Orca…"), verifier=True, avant=before, encore=True)
    return _info(T("Pièce envoyée à Orca. Si elle n'apparaît pas dans l'onglet Préparer, clique sur "
                   "« Ouvrir le dossier »."))


def _state_reply(paths, view, action, res, post):
    """Etat complet apres une action (res : resultat d'une ecriture, ou None), tout de suite si
    l'apprentissage est connu ; sinon « calcul », et la page redemandera avec « reprendre »."""
    if post is not None and _fit_later(paths, post):
        return {"type": "calcul", "suite": {"action": action, "res": res, "vue": view}}
    if res is None:
        return {"type": "etat", "etat": state(paths, view)}
    st = state(paths, view, prefer=res.get("filament"))
    return {"type": "etat", "etat": st, "ok": True, "message": _done_text(action, res, st)}


def _dispatch(msg, folder, post=None):
    if folder is None:
        from . import plugin
        folder = plugin.ensure_files()
    paths = _paths(folder)
    action = msg.get("action")
    if action == "langue":
        i18n.write_choice(folder, msg.get("choix"))
        action = "etat"
    lang = i18n.use(folder)
    if msg.get("pl") in i18n.LANGS and msg["pl"] != lang:
        # la page affichee n'est pas dans la bonne langue : on la renvoie entiere
        return {"type": "page", "html": tab_page(folder)}
    if action == "signature":
        return {"type": "signature", "signature": signature(paths)}
    if action in ("charger_piece", "verifier_piece", "ouvrir_dossier"):
        return load_piece(folder, msg)
    view = msg.get("vue")
    if action in ("etat", "apprendre"):
        return _state_reply(paths, view, action, None, post)
    if action == "reprendre":
        after = msg.get("suite") if isinstance(msg.get("suite"), dict) else {}
        msg["action"] = after.get("action")
        res = after.get("res") if msg["action"] in WRITERS and isinstance(after.get("res"), dict) else None
        return _state_reply(paths, view, msg["action"], res, post)
    if action in WRITERS:
        if mf.locked(paths["mesures"]) and not msg.get("force"):
            return {"type": "verrou", "message": T(LOCK_TEXT)}
        res = WRITERS[action](paths, msg)
        if res.get("type") != "ok":
            return res
        return _state_reply(paths, view, action, res, post)
    return _err(T("Action inconnue : %s") % action)


def handle_message(msg, folder=None, post=None):
    """Message de la page -> reponse (dict JSON). Ne leve jamais d'exception. post : fonction qui envoie un
    message a la page ; donnee, l'apprentissage se fait dans un fil a part."""
    try:
        if isinstance(msg, (bytes, bytearray)):
            msg = msg.decode("utf-8")
        if isinstance(msg, str):
            msg = json.loads(msg)
        if not isinstance(msg, dict):
            raise ValueError
    except (ValueError, UnicodeDecodeError):
        return {"type": "erreur", "message": T("Message illisible.")}
    try:
        out = _dispatch(msg, folder, post)
    except Exception as e:      # ne jamais faire planter Orca
        out = _err(T("Erreur du plugin : %s") % e)
    out["req"] = msg.get("req")
    out["action"] = msg.get("action")
    return _safe(out)


def tab_page(folder=None):
    """Page de l'onglet, dans la langue voulue (choix garde dans le dossier du plugin, sinon celle d'Orca)."""
    from .guide_text import GUIDE_HTML
    from .tab_page import TAB_HTML
    if folder is None:
        from . import plugin
        folder = plugin.data_dir()
    lang = i18n.use(folder)
    html, guide = TAB_HTML, GUIDE_HTML
    if lang == "en":
        from . import pages_en
        from .guide_text_en import GUIDE_HTML_EN
        html, guide = pages_en.apply(html, pages_en.TAB), GUIDE_HTML_EN
    return html.replace("__GUIDE__", guide).replace("__VERSION__", __version__).replace("__LANG__", lang)


INFO_HTML = ("""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<style>:root{color-scheme:light dark;font:14px/1.55 "Segoe UI",system-ui,sans-serif}
body{margin:0;padding:22px 26px;background:light-dark(#f6f5f1,#15191c);color:light-dark(#1d2b33,#e3e9ec)}
h1{font-size:17px;margin:0 0 10px;font-weight:650}p{margin:0 0 10px;max-width:560px}
.muted{color:light-dark(#65727a,#9fadb5);font-size:12.5px}b{font-weight:650}</style></head>
<body><h1>IsoForma Mesures</h1>
<p>Rien à régler ici : cette partie du plugin est l'onglet <b>« IsoForma Mesures »</b>, en haut de la
fenêtre principale d'Orca, à côté de Préparer et Aperçu. Tu y tapes tes mesures après impression, et le
plugin apprend tout de suite.</p>
<p>Les réglages du calcul (matière, atelier, mode) sont dans l'autre partie du plugin, <b>« IsoForma »</b>.</p>
<p class="muted">Si l'onglet n'apparaît pas : redémarre Orca, ou augmente le nombre de pages de plugins visibles
(« Visible plugin pages », dans Préférences &gt; Général &gt; Plugins). Version __VERSION__.</p></body></html>""")


def info_page():
    """Page de la fenetre des reglages de l'onglet (Orca afficherait sinon « {} »)."""
    from . import plugin
    page = INFO_HTML
    if plugin.use_language() == "en":
        from . import pages_en
        page = pages_en.apply(page, pages_en.INFO)
    return page.replace("__VERSION__", __version__)


def tab_name():
    """Nom de l'onglet dans la langue courante."""
    from . import plugin
    return "IsoForma Measurements" if plugin.use_language() == "en" else TAB_NAME
