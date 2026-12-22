"""Enchainement complet : lecture -> analyse -> prediction -> correction -> ecriture -> verification.

Mode automatique (par defaut) : tout est lu dans le G-code ; la fiche ne sert qu'a corriger une
valeur ou a noter des mesures apres impression. Mode rapport : rien n'est modifie, seul le rapport
est produit. Les corrections manuelles par hauteur (murs/trous en mm) s'ajoutent par-dessus.
"""
import json
import os
import re
import time

from . import __version__
from .core.document import GcodeDocument
from .core.summary import compare, failing, summarize
from .model.analysis import analyse
from .model.inputs import gather
from .model.materials import MATERIALS
from .model import calibration, measure_plan, measures_file as mfile, test_piece
from .model.learning import journal_entry, load_journal, new_id, parse_list, save_journal
from .model.shrinkage import DEFAULTS, predict
from .model.solid_layers import SolidSettings
from .actions.scale_layers import scale
from .actions.contour_offset import compensate as offset_compensate, ramp
from .i18n import N_, T

CONFIG_DEFAULTS = {
    "actif": True,
    "mode": "auto",            # auto | rapport
    "methode": "simulation",   # simulation (thermique + mecanique, NumPy) | rapide (modele par couche)
    "finesse": "normale",      # normale | fine (grille plus serree, plus long)
    "matiere": "auto",         # auto ou une famille (PLA, PETG, ABS...)
    "enceinte": "auto",        # auto | ouverte | fermee
    "temp_atelier": 22.0,      # degC, la piece ou l'imprimante se trouve
    "temp_caisson": 35.0,      # degC, si imprimante fermee
    "temp_figeage": "",        # degC, vide = valeur de la matiere
    "dilatation": "",          # 1e-6/K, vide = valeur de la matiere
    "coef_force": "",          # k_r force, vide = appris
    "chaleur": DEFAULTS["gamma"],
    "maintien": DEFAULTS["c_l"],
    "mesures": "[]",           # JSON : [{date, matiere, piece, hauteur, voulu, mesure, compense}]
    "corrections": "[]",       # JSON : [{z_debut, z_fin, murs_debut, murs_fin, trous_debut, trous_fin}]
}
Z_MIN_MM = 0.01               # correction de hauteur au sommet en dessous de laquelle Z ne change pas
ETA_MAX = 1.5                 # poussee des couches pleines : au plus 1,5 fois le chevauchement
ETA2_MAX = 1.0                # derriere une paroi interieure : au plus le chevauchement
FOOT_MAX = 0.25               # mm par cote : debord du pied compense au plus
FOOT_MIN_MM = 0.01            # en dessous, le pied n'est pas touche
NEAR_MAX = 0.12               # mm par cote : correction de la zone juste au-dessus du bas / sous le dessus, en plus ou en moins
CURVE_MAX = 1.5               # mm2 : resserrement des parois courbes compense au plus (deplacement = courbe / rayon)
CURVE_MIN = 0.05              # en dessous, les courbes ne sont pas touchees
TOP_MAX = 0.15                # mm par cote : debord du haut compense au plus


def effective_config(raw=None):
    cfg = dict(CONFIG_DEFAULTS)
    try:
        if isinstance(raw, (bytes, str)):
            raw = json.loads(raw) if raw.strip() else {}
        if isinstance(raw, dict):
            for k, v in raw.items():
                if k in cfg:
                    cfg[k] = v
    except Exception:
        pass
    return cfg


def _num(v, default=None):
    try:
        if v is None or v == "":
            return default
        return float(str(v).replace(",", "."))
    except ValueError:
        return default


def zones_from(cfg):
    zones = []
    for z in parse_list(cfg.get("corrections")):
        if not isinstance(z, dict):
            continue
        vals = [_num(z.get(k), 0.0) for k in ("z_debut", "z_fin", "murs_debut", "murs_fin", "trous_debut", "trous_fin")]
        if vals[0] == vals[1] == 0 or not any(vals[2:]):
            continue
        zones.append(tuple(vals))
    return zones


class Result:
    def __init__(self):
        self.changed = False
        self.text = None
        self.message = ""
        self.report = []
        self.plans = None
        self.inputs = None
        self.k = 1.0
        self.c = 0.0
        self.kz = 1.0
        self.calibration = None
        self.learn_details = []
        self.check = None
        self.refused = []         # couches laissees telles quelles par la verification (version 0.16)
        self.keep_report = True
        self.sim = None
        self.lift = 0.0           # montee des couches du bas pour l'ecrasement de la premiere couche (0.17.2)
        self.profile = None
        self.walls = {}
        self.scan = None
        self.plan = {}
        self.drawings = {}


def process(doc, cfg=None, journal_path=None, now=None, measures_path=None):
    """Traite un GcodeDocument. Renvoie Result (le fichier n'est pas ecrit).
    measures_path : fichier mesures.csv (lu, et complete pour la piece test)."""
    cfg = effective_config(cfg)
    res = Result()
    rep = res.report
    rep.append(T("IsoForma %s - %s") % (__version__, time.strftime("%Y-%m-%d %H:%M", time.localtime(now or time.time()))))
    done = doc.already_processed()
    if "orca_thermal" in done or any("ORCA_THERMAL" in d.upper() for d in done):
        res.message = T("IsoForma : fichier deja traite, laisse tel quel.")
        res.keep_report = False
        return res
    pbs = doc.check_requirements()
    if pbs:
        res.message = T("IsoForma : G-code non modifie (%s).") % "; ".join(pbs)
        rep.append(res.message)
        return res

    ana = analyse(doc)
    inp = gather(doc, cfg)
    res.inputs = inp
    rep.append("")
    rep.append(T("Donnees utilisees :"))
    rep += ["  " + r for r in inp.describe()]
    if not inp.known_material:
        rep.append(T("  Attention : matiere inconnue, valeurs du PLA utilisees. Choisis la matiere dans la fiche."))
    elif MATERIALS.get(inp.matiere, {}).get("calibrer"):
        rep.append(T("  Valeurs de depart estimees pour cette matiere (pas de mesure publiee complete) :"
                   " imprime et mesure la piece test avec ce filament pour les recaler."))
    if inp.matiere in ("PA", "PA12", "PA-CF"):
        rep.append(T("  Nylon : mesure la piece dans l'heure qui suit l'impression. Elle gonfle ensuite de 0,5 a"
                   " 1,5 % en reprenant l'humidite de l'air ; le plugin compense la piece seche."))

    # reglages : forces dans la fiche, sinon appris des mesures (fiche + mesures.csv), sinon physique
    journal = load_journal(journal_path)
    c_l = _num(cfg.get("maintien"), DEFAULTS["c_l"])
    measures = mfile.from_fiche(parse_list(cfg.get("mesures")))
    if measures_path:
        mfile.ensure(measures_path)
        measures += mfile.read(measures_path)
    cal = calibration.fit(measures, journal, t_room=inp.t_room)
    res.calibration = cal
    fil = getattr(inp, "reference", "") or inp.matiere
    mf = cal.material(fil, inp.famille)
    k, c, kz = mf.applied()
    rep.append("")
    rep += cal.report(fil, inp, inp.famille)
    forced = _num(cfg.get("coef_force"))
    if forced:
        b = c / k if k else 0.0
        k = forced
        c = b * k
        rep.append(T("  ampleur forcee dans la fiche : %.2f") % k)
    res.k, res.c, res.kz = k, c, kz
    # ecrasement de la premiere couche (version 0.17.2) : compense quand 2 impressions concordent
    squish = cal.squish_for(fil)
    lift = squish["leve"] if (squish and squish["etat"] == "actif") else 0.0
    res.lift = lift
    if squish and squish["etat"] in ("actif", "attente", "ecart", "rien") \
            and str(doc.setting("precise_z_height", "") or "").strip() == "0":
        rep.append(T("  Astuce : active « Precise Z height » dans Orca (Process, onglet Quality, groupe Precision,"
                   " mode Advanced). Sans elle, la piece s'arrete a la couche la plus proche (58,08 mm au lieu"
                   " de 58 avec des couches de 0,24 mm) et la hauteur ne tombe pas pile."))
    s_x = max(-0.01, min(0.01, cal.printer["s_x"]))
    s_y = max(-0.01, min(0.01, cal.printer["s_y"]))
    eta = max(0.0, min(ETA_MAX, cal.printer.get("eta", calibration.PRIORS["eta"][0])))
    eta2 = max(0.0, min(ETA2_MAX, cal.printer.get("eta2", calibration.PRIORS["eta2"][0])))
    foot = max(0.0, min(FOOT_MAX, cal.printer.get("pied", 0.0)))
    if foot < FOOT_MIN_MM:
        foot = 0.0
    top = max(0.0, min(TOP_MAX, cal.printer.get("tete", 0.0)))
    if top < FOOT_MIN_MM:
        top = 0.0
    foot2 = max(-NEAR_MAX, min(NEAR_MAX, cal.printer.get("pied2", 0.0)))
    top2 = max(-NEAR_MAX, min(NEAR_MAX, cal.printer.get("tete2", 0.0)))
    foot2 = 0.0 if abs(foot2) < FOOT_MIN_MM else foot2
    top2 = 0.0 if abs(top2) < FOOT_MIN_MM else top2
    curve = max(0.0, min(CURVE_MAX, cal.printer.get("courbe", 0.0)))
    if curve < CURVE_MIN:
        curve = 0.0
    r_min = getattr(cal, "r_min", None) if curve > 0 else None
    solid = SolidSettings(doc)
    res.learn_details = cal.details
    params = {"k_r": k, "gamma": _num(cfg.get("chaleur"), DEFAULTS["gamma"]), "c_l": c_l}
    plans = predict(inp, ana, params)
    res.plans = plans

    method = (cfg.get("methode") or "simulation").lower()
    report_only = (cfg.get("mode") or "auto") == "rapport"
    sim = None
    if method.startswith("simul"):
        if inp.alpha <= 0 or inp.t_lock <= inp.t_room:
            rep.append(T("Matiere souple (figeage sous la temperature de l'atelier) : pas de compensation."))
            res.message = T("IsoForma : matiere souple, G-code non modifie.")
            return res
        try:
            import numpy  # noqa: F401
            from .model import simulation
        except ImportError:
            simulation = None
            rep.append(T("NumPy indisponible : calcul rapide utilise a la place de la simulation."))
        if simulation is not None:
            fin = (cfg.get("finesse") or "normale").lower().startswith("fin")
            sp = {"max_cells": 900_000 if fin else 350_000, "dt_max": 1.0 if fin else 2.0}
            sim = simulation.run(ana, inp, sp)
            if not sim.ok:
                rep.append(T("Simulation impossible (%s) : calcul rapide utilise.") % "; ".join(sim.notes or ["?"]))
                sim = None

    close = []                             # pieces trop proches pour etre calculees a part (version 0.18)
    entry_id = new_id(journal, now)
    msgs = []
    text = doc.text
    written = {"xy": set(), "z": 0.0}      # ce qui est reellement applique (pour le journal)
    if sim is not None:
        from .actions.displace_layers import displace
        dargs = (doc, ana, sim, k, inp.eps_orca, c, s_x, s_y, eta, solid, eta2, foot, top, curve, foot2, top2)
        edits, dst, profile = displace(*dargs, r_min=r_min)
        res.sim = sim
        res.profile = profile
        res.walls = dst.walls
        res.scan = dst.scan
        e_pz = kz * sim.f_z - getattr(inp, "eps_orca_z", 0.0)
        _sim_report(rep, sim, dst, profile, ana, k, c, kz)
        close = _close_report(rep, ana, dst.scan, sim.thermal.grid)
        _solid_report(rep, profile, eta, eta2, foot, solid, cal, top)
        if foot2 or top2:
            rep.append(T("Zones juste au-dessus du bas et juste sous le dessus (apprises de tes mesures a 1-2 mm du"
                       " bord) : %+.3f mm par cote en bas, %+.3f en haut (+ = rentre en plus, - = rentre moins).")
                       % (foot2, top2))
        if curve > 0 and dst.curve_layers:
            rep.append(T("Parois courbes (un rond sort plus petit, d'autant plus qu'il est petit) : %d couches, points"
                       " ecartes du centre de la courbe de %.2f / rayon (jusqu'a %.3f mm).")
                       % (dst.curve_layers, curve, dst.curve_mm))
            if r_min:
                rep.append(T("  ronds et trous de moins de %.0f mm de diametre corriges comme un rond de %.0f mm"
                           " (plus petit rond exterieur mesure : la loi n'est pas verifiee en dessous).") % (2 * r_min, 2 * r_min))
        if not report_only:
            text, msgs = _write_sim(doc, ana, edits, dst, e_pz, written, rep, lift)
    else:
        _quick_report(rep, plans)
        if not report_only:
            edits, st = scale(doc, ana, plans, s_x=s_x, s_y=s_y)
            if st.layers:
                text = doc.render(edits)
                written["xy"] = set(st.layers)
                mm = max(v[0] for v in st.layers.values())
                msgs.append(T("%d couches agrandies (jusqu'a +%.3f mm)") % (len(st.layers), mm))
            if st.skipped:
                rep.append("  ignore : " + ", ".join("%s (%d)" % kv for kv in sorted(st.skipped.items())))

    def finish(applied):
        """Journal (ce qui a ete reellement ecrit) et lignes de la piece test dans mesures.csv."""
        if sim is not None:
            entry = _sim_journal(inp, res.profile or {}, k, c, kz, written if applied else None,
                                 ana.objects, now, sim.f_z)
            entry.update(s_x=s_x if applied else 0.0, s_y=s_y if applied else 0.0,
                         eta=eta if (applied and written["xy"]) else 0.0,
                         eta2=eta2 if (applied and written["xy"]) else 0.0,
                         pied=foot if (applied and written["xy"]) else 0.0,
                         tete=top if (applied and written["xy"]) else 0.0,
                         courbe=curve if (applied and written["xy"]) else 0.0,
                         courbe_rmin=r_min if (applied and written["xy"] and curve and r_min) else None,
                         pied2=foot2 if (applied and written["xy"]) else 0.0,
                         tete2=top2 if (applied and written["xy"]) else 0.0, plein=solid_dict(solid),
                         hauteurs=object_heights(ana))
        else:
            entry = journal_entry(inp, plans, params, applied and bool(written["xy"]), ana.objects, now)
            ok = applied and bool(written["xy"])
            entry.update(c=0.0, kz=kz, s_x=s_x if ok else 0.0, s_y=s_y if ok else 0.0)
        entry["id"] = entry_id
        if close:
            entry["proches"] = close
        if sim is not None and res.scan is not None:
            _plan(res, rep, doc, ana, sim, k, c, inp, (eta, eta2, foot, top, curve, foot2, top2, r_min or 0.0), written if applied else None, cal, fil, entry)
        if journal_path:
            journal.append(entry)
            save_journal(journal_path, journal)
            if res.drawings:
                measure_plan.save_plans(measure_plan.plans_path(journal_path), entry_id, entry["date"], res.drawings)
        tests = [o for o in sorted(ana.objects) if test_piece.KEY in o.lower()]
        if tests and measures_path:
            rows = test_piece.template_rows(entry_id, time.strftime("%Y-%m-%d %H:%M", time.localtime(now or time.time())),
                                            inp.famille, tests[0], getattr(inp, "reference", ""))
            n = mfile.replace_template_rows(measures_path, test_piece.KEY, rows)
            if n:
                rep.append(T("Piece test reconnue : %d lignes a remplir ajoutees dans mesures.csv (export %s).") % (n, entry_id))

    if report_only:
        mm = max([d["mm"] for d in (dst.layers.values() if sim is not None else [])] or
                 [o.get("mm", 0.0) for lp in plans for o in lp.objects.values()] or [0.0])
        res.message = T("IsoForma : mode rapport, G-code non modifie (jusqu'a %.3f mm prevu).") % mm
        finish(False)
        return res

    zones = zones_from(cfg)
    if zones:
        doc2 = GcodeDocument(text, doc.path)
        ed2, st2 = offset_compensate(doc2, ramp(zones))
        if st2.modified:
            text = doc2.render(ed2)
            msgs.append(T("corrections manuelles : ") + st2.summary())
            rep.append(T("Corrections manuelles : ") + st2.summary())

    if text == doc.text:
        res.message = T("IsoForma : aucune correction necessaire, G-code non modifie.")
        finish(False)
        return res

    # verification apres ecriture
    after = GcodeDocument(text, doc.path)
    base = summarize(doc)
    chk = compare(base, summarize(after), e_tol=0.05, xy_tol=1.0)
    refused = set()
    while chk and sim is not None and written["xy"] and len(refused) < MAX_REFUSED:
        # version 0.16 : les couches qui sortent des tolerances restent telles quelles, le reste est corrige
        bad = failing(base, summarize(after), e_tol=0.05, xy_tol=1.0) - refused
        if not bad:
            break
        refused |= bad
        written = {"xy": set(), "z": 0.0}
        edits, dst, _ = displace(*dargs, r_min=r_min, skip=refused)
        text, msgs = _write_sim(doc, ana, edits, dst, e_pz, written, [], lift)
        if zones:
            doc2 = GcodeDocument(text, doc.path)
            ed2, st2 = offset_compensate(doc2, ramp(zones))
            if st2.modified:
                text = doc2.render(ed2)
                msgs.append(T("corrections manuelles : ") + st2.summary())
        after = GcodeDocument(text, doc.path)
        chk = compare(base, summarize(after), e_tol=0.05, xy_tol=1.0)
    if refused and not chk:
        rep.append(T("Verification : %d couche(s) laissee(s) telle(s) quelle(s), le correctif y changeait trop la"
                   " matiere deposee (couches %s). Le reste de la piece est corrige.")
                   % (len(refused), _layer_list(refused)))
        msgs.append(T("%d couche(s) laissee(s) telle(s) quelle(s) par la verification") % len(refused))
    res.check = chk
    res.refused = sorted(refused)
    if chk:
        res.message = T("IsoForma : verification echouee, G-code non modifie (%s).") % "; ".join(chk[:3])
        rep.append(res.message)
        finish(False)
        return res

    header = ["; ORCA_THERMAL %s : %s, ampleur %.2f, maintien du plateau %.2f, hauteur %.2f, %s" % (
        __version__, inp.matiere, k, (c / k if k else 0.0), kz, ", ".join(msgs))]
    lines = after.lines
    hb = after.block("HEADER_BLOCK")
    at = hb[1] + 1 if hb else 0
    text = after.newline.join(lines[:at] + header + lines[at:])
    res.text = text
    res.changed = True
    res.message = T("IsoForma : ") + ", ".join(msgs) + T(" (%s, ampleur %.2f).") % (inp.matiere, k)
    if close:
        res.message += " " + T("Attention : pièces trop proches, écarte-les d'au moins %d mm.") % close[0]
    rep.append("")
    rep.append(res.message)
    finish(True)
    return res


MAX_REFUSED = 40      # au-dela, la verification refuse tout le G-code comme avant la 0.16


def _layer_list(idx):
    """'466-468, 512' (numeros de couche comptes depuis 1)."""
    out, run = [], []
    for i in sorted(idx):
        if run and i == run[-1] + 1:
            run.append(i)
            continue
        if run:
            out.append(str(run[0] + 1) if len(run) == 1 else "%d-%d" % (run[0] + 1, run[-1] + 1))
        run = [i]
    if run:
        out.append(str(run[0] + 1) if len(run) == 1 else "%d-%d" % (run[0] + 1, run[-1] + 1))
    return ", ".join(out)


def _write_sim(doc, ana, edits, dst, e_pz, written, rep, lift=0.0):
    """Ecrit la correction point par point puis l'etirement des hauteurs (et la montee des couches du bas
    pour l'ecrasement de la premiere couche, version 0.17.2). Remplit written ; rend (texte, messages)."""
    from .actions.scale_z import scale_z
    text = doc.text
    msgs = []
    if dst.layers:
        text = doc.render(edits)
        written["xy"] = set(dst.layers)
        mm = max(d["mm"] for d in dst.layers.values())
        msgs.append(T("simulation : %d couches corrigees point par point (jusqu'a %.3f mm)") % (len(dst.layers), mm))
    if dst.skipped:
        rep.append("  ignore : " + ", ".join("%s (%d)" % kv for kv in sorted(dst.skipped.items())))
    ztop = max((L.z or 0.0) for L in doc.layers) if doc.layers else 0.0
    stretch = abs(e_pz) * ztop >= Z_MIN_MM
    if stretch or lift:
        docz = GcodeDocument(text, doc.path)
        edz, stz = scale_z(docz, ana, e_pz if stretch else 0.0, lift=lift)
        if stz.lines:
            text = docz.render(edz)
            if stretch:
                written["z"] = e_pz
                msgs.append(T("hauteurs etirees de %.2f %% (%+.3f mm au sommet)") % (100 * e_pz, stz.mm))
            if stz.lift:
                written["leve"] = (stz.lift, stz.ramp, stz.z1)
                msgs.append(T("couches du bas montees de %.2f mm (ecrasement de la premiere couche)") % stz.lift_top)
        elif stz.skipped:
            rep.append("  hauteur : " + stz.skipped)
    if not stretch:
        rep.append(T("  hauteur : correction sous %.2f mm, laissee telle quelle") % Z_MIN_MM)
    return text, msgs


def _quick_report(rep, plans):
    rows = [(lp, o) for lp in plans for o in lp.objects.values()]
    hot = [lp for lp in plans if lp.hai > 1.0 and lp.index > 0]
    if not rows:
        return
    lp_max, o_max = max(rows, key=lambda r: r[1].get("mm", 0.0))
    first = next((lp for lp, o in rows if o.get("mm")), None)
    rep.append("")
    rep.append(T("Calcul rapide (modele par couche) :"))
    if first is None:
        rep.append(T("  aucune correction utile (toutes sous %.2f mm)") % DEFAULTS["min_mm"])
    else:
        rep.append(T("  correction a partir de la couche %d (z %.2f mm)") % (first.index + 1, first.z or 0))
        rep.append(T("  maximum +%.3f mm au point le plus eloigne du centre, couche %d (z %.2f mm)")
                   % (o_max["mm"], lp_max.index + 1, lp_max.z or 0))
        step = max(1, len(plans) // 12)
        for lp in plans[::step] + ([plans[-1]] if (len(plans) - 1) % step else []):
            for name, o in lp.objects.items():
                rep.append(T("  couche %4d  z %7.2f  %5.1f s  chaleur %.2f  maintien %.2f  +%.3f mm")
                           % (lp.index + 1, lp.z or 0, lp.time, lp.hai, o["beta"], o.get("mm", 0.0)))
    if hot:
        rep.append(T("  %d couche(s) trop rapides pour refroidir (chaleur > 1) : retrait plus fort pris en compte") % len(hot))


def _sim_report(rep, sim, dst, profile, ana, k, c=0.0, kz=1.0):
    th, fe = sim.thermal, sim.fem
    rep.append("")
    rep.append(T("Simulation physique :"))
    rep.append(T("  grille de %.2f mm (%d x %d x %d cellules), %d pas de temps, %.0f min d'impression + %.0f min de refroidissement")
               % (th.dx, th.grid.nx, th.grid.ny, th.grid.nz, th.steps, th.print_time / 60,
                  max(0.0, th.sim_time - th.print_time) / 60))
    rep.append(T("  calcul : thermique %.0f s, mecanique %.0f s (%d elements, piece libre et piece collee)")
               % (sim.timings.get("thermique", 0), sim.timings.get("mecanique", 0), fe.elements))
    if getattr(ana, "support_volume", 0.0) > 0:
        rep.append(T("  supports : %.1f cm3, comptes pour leur chaleur et leur contact (ils tiennent la piece sur %d point(s)"
                     " du calcul), mais pas calcules comme la piece") % (ana.support_volume / 1000.0, sim.support_nodes))

    def tot(v):
        return k * v[1] + c * v[2]
    if profile:
        e_all = [tot(v) for v in profile.values()]
        rep.append(T("  retrait moyen predit : %.2f %% (de %.2f a %.2f %% selon la hauteur)")
                   % (100 * sum(e_all) / len(e_all), 100 * min(e_all), 100 * max(e_all)))
        d_all = [v[2] for v in profile.values()]
        if d_all and min(d_all) < -1e-5:
            rep.append(T("  si le bas garde toute sa forme collee (maintien 1) : jusqu'a %.2f %% de retrait en moins en bas")
                       % (-100 * k * min(d_all)))
    rep.append(T("  retrait en hauteur predit : %.2f %% (ce qui reste a se retracter a la fin de l'impression)")
               % (100 * kz * sim.f_z))
    if th.cryst is not None:
        import numpy as _np
        xf = th.cryst[th.fill >= 0.03]
        if xf.size:
            rep.append(T("  matiere qui cristallise : %.0f %% de la cristallisation possible est faite en moyenne"
                       " (de %.0f a %.0f %% selon l'endroit)") % (100 * float(xf.mean()),
                                                               100 * float(_np.percentile(xf, 5)),
                                                               100 * float(_np.percentile(xf, 95))))
            rep.append(T("  le retrait compte la dilatation et la cristallisation ; la temperature de figeage"
                       " ci-dessous est une equivalence (retrait fige / dilatation)"))
    if sim.aniso:
        rep.append(T("  matiere chargee de fibres : le retrait suit le sens des traits (%.1f fois la moyenne en"
                   " travers du trait, %.1f fois le long, %.1f fois a travers les couches)")
                   % (sim.aniso[1], sim.aniso[0], sim.aniso[2]))
    rep.append(T("  par hauteur : temperature de figeage (moyenne, 5-95 %), retrait, correction maximale"))
    keys = sorted(sim.layers)
    step = max(1, len(keys) // 12)
    for li in keys[::step] + ([keys[-1]] if keys and (len(keys) - 1) % step else []):
        L = sim.layers[li]
        e = tot(profile[li]) if li in profile else 0.0
        mm = dst.layers.get(li, {}).get("mm", 0.0)
        rep.append(T("  couche %4d  z %7.2f  figeage %5.1f C (%5.1f-%5.1f)  retrait %.2f %%  %.3f mm")
                   % (li + 1, L["z"], L["theta"], L["theta_p5"], L["theta_p95"], 100 * e, mm))
    if fe.warp > 0.05:
        rep.append(T("  soulevement prevu du dessous : %.2f mm (warping, non compensable en XY : adherence, plateau, caisson)")
                   % (fe.warp * k))
    if dst.outside:
        rep.append(T("  %d points de deplacement hors de la piece laisses tels quels") % dst.outside)
    for n in sim.notes:
        rep.append(T("  note : ") + n)


def _close_report(rep, ana, scan, grid):
    """Avertit quand la grille colle deux pieces. Renvoie [ecart conseille en mm, noms] ou []."""
    from .model.neighbours import advised_gap, close_parts
    try:
        pairs = close_parts(ana, scan[0], scan[1], grid)
    except Exception:           # un avertissement ne doit jamais empecher l'export
        return []
    if not pairs:
        return []
    gap = advised_gap(grid.dx)
    names = sorted({measure_plan.model_name(n) for p in pairs for n in p})
    rep.append("")
    rep.append(T("Attention : des pièces sont trop proches sur le plateau (%s). La simulation les calcule comme"
                 " une seule pièce et se trompe sur leur retrait : écarte-les d'au moins %d mm, puis réexporte.")
               % (", ".join(names), gap))
    return [gap, names]


def _plan(res, rep, doc, ana, sim, k, c, inp, eta, written, cal, fil, entry):
    """Plan de mesure des pieces de l'export (sauf la piece test) : cotes dans le journal, dessins a part."""
    t0 = time.time()
    skipped = []
    try:
        items, drawings = measure_plan.compute(
            doc, ana, res.scan, sim, k, c, inp.eps_orca, eta, set(written["xy"]) if written else set(),
            res.walls or {}, cal, fil, inp.famille, inp, entry.get("e_app_z", 0.0), skipped=skipped)
    except Exception as e:          # le plan ne doit jamais empecher l'export
        rep.append(T("Plan de mesure impossible (%s).") % e)
        return
    res.plan, res.drawings = items, drawings
    if skipped:
        rep.append("")
        rep.append(T("Pas de plan de mesure pour %s : aucun endroit mesurable au pied à coulisse. La pièce est"
                     " quand même corrigée. Pas grave : tu mesureras une autre pièce une autre fois.")
                   % ", ".join(sorted(set(skipped))))
    if items:
        entry["plan"] = items
        rep.append("")
        rep.append(T("Plan de mesure (onglet Mesures, partie « Mesurer ») : %s (%.1f s)") % (
            ", ".join(((T("%s : %d cotes") if len(v) > 1 else T("%s : %d cote")) % (re.sub(r"(_id_\d+)?(_copy_\d+)?$", "", n) or n, len(v)))
                      + ((T(" (%d copies identiques, un seul plan)") % drawings[n]["copies"])
                         if (drawings.get(n) or {}).get("copies", 1) > 1 else "")
                      for n, v in sorted(items.items())), time.time() - t0))


def object_heights(ana):
    """Haut de la derniere couche de chaque objet (hauteur commandee par le G-code)."""
    out = {}
    for info in ana.layers:
        for name in info.objects:
            if info.z is not None:
                out[name] = round(max(out.get(name, 0.0), float(info.z)), 3)
    return out


def solid_dict(solid):
    """Reglages des couches pleines notes dans le journal (pour apprendre sur les anciens exports)."""
    return {"ov_in": round(solid.ov_in, 4), "ov_tb": round(solid.ov_tb, 4), "w_solid": round(solid.w_solid, 3),
            "w_top": round(solid.w_top, 3), "remplissage_avant": bool(solid.infill_first), "parois": solid.loops}


def _solid_report(rep, profile, eta, eta2, foot, solid, cal, top=0.0):
    """Couches pleines, pied et haut de la piece : combien de couches, ce qui est prevu et compense."""
    rows = [(li, v) for li, v in sorted(profile.items()) if len(v) > 4 and (v[4] > 0 or (len(v) > 6 and v[6] > 0))]
    if rows:
        direct = [v for _, v in rows if v[4] > 0]
        behind = [v for _, v in rows if len(v) > 6 and v[6] > 0]
        rep.append("")
        rep.append(T("Couches pleines (le remplissage plein pousse les parois vers le dehors) :"))
        rep.append(T("  %d couche(s) concernee(s), chevauchement %.0f %% (dessus/dessous %.0f %%)%s")
                   % (len(rows), 100 * solid.ov_in, 100 * solid.ov_tb,
                      T(", remplissage avant les parois") if solid.infill_first else ""))
        if direct:
            rep.append(T("  plein contre la paroi de surface (1 paroi), %d couche(s) : poussee %.2f fois le chevauchement"
                       " (%s), soit jusqu'a %.3f mm par cote, compensee") % (
                           len(direct), eta, T("appris des mesures du haut") if cal.n_solid else
                           T("valeur de depart, a apprendre avec le haut de la piece test"), eta * max(v[4] for v in direct)))
        if behind:
            rep.append(T("  plein derriere une paroi interieure (2 parois ou plus), %d couche(s) : %.2f fois le"
                       " chevauchement (%s), soit jusqu'a %.3f mm par cote%s") % (
                           len(behind), eta2, T("appris des mesures") if cal.n_solid2 else T("valeur de depart prudente"),
                           eta2 * max(v[6] for v in behind), T(", compensee") if eta2 > 0 else T(" : rien a compenser")))
        rep.append(T("  la premiere couche est laissee a la compensation de patte d'elephant d'Orca"))
    feet = [v for v in profile.values() if len(v) > 7 and v[7] > 0]
    if feet:
        rep.append("")
        rep.append(T("Pied de la piece (les premiers millimetres au-dessus du plateau sortent plus larges) :"))
        rep.append(T("  debord appris de la mesure a plat sur la table : %.3f mm par cote au plateau ; %d couche(s)"
                   " rentree(s) selon une courbe douce, de %.3f mm (2e couche) a rien vers %.1f mm de haut")
                   % (foot, len(feet), max(v[7] for v in feet), max(v[0] for v in feet)))
    tops = [v for v in profile.values() if len(v) > 9 and v[9] > 0]
    if tops:
        rep.append("")
        rep.append(T("Haut de la piece (les derniers millimetres sous chaque dessus sortent plus larges) :"))
        rep.append(T("  debord appris de la mesure du haut : %.3f mm par cote au ras du dessus ; %d couche(s)"
                   " rentree(s) selon une courbe douce, jusqu'a %.3f mm")
                   % (top, len(tops), max(v[9] for v in tops)))


def _sim_journal(inp, profile, k, c, kz, written, objects, now, f_z):
    """written : ce qui a ete ecrit (None si rien) ; couches corrigees et etirement en hauteur."""
    eo = inp.eps_orca
    eoz = getattr(inp, "eps_orca_z", 0.0)
    prof = []
    for li in sorted(profile):
        z, e1, ed = profile[li][:3]
        sig, bu, bapp, bu2, gapp, gt, tapp = (tuple(profile[li][3:10]) + (0.0,) * 7)[:7]
        w = 1 if (written and li in written["xy"]) else 0
        e_app = (k * e1 + c * ed) if w else eo
        # colonnes 5 a 9 : part des parois touchees par du plein, poussee par unite d'eta (contact
        # direct), poussee du plein compensee, poussee par unite d'eta2 (derriere des parois), pied compense,
        # part moyenne du debord du haut, haut compense
        prof.append([round(z, 3), round(e1, 7), round(e_app, 7), round(ed, 7), w,
                     round(sig, 3), round(bu, 4), round(bapp if w else 0.0, 4), round(bu2, 4),
                     round(gapp if w else 0.0, 4), round(gt, 4), round(tapp if w else 0.0, 4)])
    e_app_z = (written["z"] + eoz) if (written and written["z"]) else eoz
    entry = {"date": now if now is not None else time.time(), "matiere": inp.famille,
             "reference": getattr(inp, "reference", ""), "objets": sorted(objects), "k_r": k, "c": c, "kz": kz,
             "applique": bool(written and (written["xy"] or written["z"] or written.get("leve"))),
             "methode": "simulation",
             "eps_orca": eo, "eps_orca_z": eoz, "xy_contour": getattr(inp, "xy_contour", 0.0),
             "xy_hole": getattr(inp, "xy_hole", 0.0), "t_room": inp.t_room, "alpha": inp.alpha,
             "f_z": round(f_z, 7), "e_app_z": round(e_app_z, 7), "profil": prof}
    if written and written.get("leve"):
        # montee des couches du bas (version 0.17.2) : retiree des hauteurs mesurees ensuite
        lift, ramp_mm, z1 = written["leve"]
        entry.update(leve_z=round(lift, 4), leve_rampe=round(ramp_mm, 3), z1=round(z1, 3))
    return entry


def run_on_file(path, cfg=None, out_path=None, journal_path=None, report_path=None, measures_path=None):
    doc = GcodeDocument.load(path)
    res = process(doc, cfg, journal_path, measures_path=measures_path)
    if res.changed:
        GcodeDocument(res.text, path).save(out_path or path)
    if report_path and res.keep_report:
        try:
            with open(report_path, "w", encoding="utf-8") as f:
                f.write("\n".join(res.report) + "\n")
        except OSError:
            pass
    return res
