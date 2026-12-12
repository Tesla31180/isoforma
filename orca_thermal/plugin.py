"""Partie plugin OrcaSlicer 2.5 : capacite Slicing Pipeline + fenetre de reglages (la fiche)."""
import json
import os

import html

from . import __version__
from .model import measures_file, single_piece, test_piece
from .model.materials import MATERIALS
from .pipeline import CONFIG_DEFAULTS, effective_config, run_on_file
from . import i18n
from .i18n import T

PLUGIN_NAME = "IsoForma"
JOURNAL_NAME = "orca_thermal_journal.json"


DATA_FOLDER = "isoforma"          # orca_plugins/plugin_data/isoforma (version 0.17.8)
MOVED_MARK = ".copie_faite"       # dans le dossier des donnees : les fichiers d'avant y ont ete copies
MOVED_NOTE = "MESURES_DEPLACEES.txt"
_DATA = []


def _orca_plugins_root(path):
    """Dossier orca_plugins d'Orca qui contient ce fichier, installe a la main
    (orca_plugins/orca_thermal/), par le bouton Installer d'Orca ou par Orca Cloud
    (orca_plugins/_subscribed/<compte>/<plugin>/) ; None hors d'Orca."""
    d = os.path.dirname(os.path.abspath(path))
    for _ in range(6):
        if os.path.basename(d) == "orca_plugins":
            return d
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    return None


def _old_files(folder):
    """Fichiers de donnees rangees a cote du plugin avant la version 0.17.8 (tout sauf le programme,
    son icone et les fichiers caches d'Orca)."""
    try:
        names = sorted(os.listdir(folder))
    except OSError:
        return []
    keep = []
    for n in names:
        if n.startswith(".") or n.endswith((".py", ".pyc", ".whl")) or n.startswith("orca_thermal_icone") \
                or n == MOVED_NOTE or not os.path.isfile(os.path.join(folder, n)):
            continue
        keep.append(n)
    return keep


def _copy_old_files(old, new):
    """Copie une seule fois les mesures, le journal, les plans... du dossier du plugin vers le dossier des
    donnees, sans rien ecraser ni effacer, et laisse une note dans l'ancien dossier."""
    import shutil
    if os.path.exists(os.path.join(new, MOVED_MARK)):
        return
    copied = []
    for n in _old_files(old):
        dst = os.path.join(new, n)
        if not os.path.exists(dst):
            shutil.copy2(os.path.join(old, n), dst)
            copied.append(n)
    if copied:
        note = ("Les mesures d'IsoForma sont maintenant rangees dans :\n  %s\n"
                "Les fichiers de ce dossier-ci sont une ancienne copie : le plugin ne les lit plus.\n\n"
                "IsoForma readings are now stored in:\n  %s\n"
                "The files in this folder are an old copy: the plugin no longer reads them.\n") % (new, new)
        try:
            with open(os.path.join(old, MOVED_NOTE), "w", encoding="utf-8") as f:
                f.write(note)
        except OSError:
            pass
    with open(os.path.join(new, MOVED_MARK), "w", encoding="utf-8") as f:
        f.write("\n".join(copied) + "\n")


def data_dir():
    """Dossier des donnees du plugin : mesures, journal des impressions, plans, rapport, piece test.

    Version 0.17.8 : orca_plugins/plugin_data/isoforma, a part du programme. Orca vide le dossier du
    plugin a chaque installation ou mise a jour faite par lui (Orca Cloud, bouton Installer) : les
    mesures rangees a cote du programme seraient perdues. Le dossier plugin_data est ignore par Orca
    quand il cherche les plugins, et il est le meme quelle que soit la facon d'installer. Les fichiers
    deja rangees a cote du programme y sont copies une fois. Hors d'Orca : le dossier du fichier ;
    repli dans le dossier personnel."""
    if _DATA and os.path.isdir(_DATA[0]):
        return _DATA[0]
    here = os.path.dirname(os.path.abspath(__file__))
    d = None
    root = _orca_plugins_root(__file__)
    if root:
        new = os.path.join(root, "plugin_data", DATA_FOLDER)
        try:
            os.makedirs(new, exist_ok=True)
            if os.access(new, os.W_OK):
                _copy_old_files(here, new)
                d = new
        except OSError:
            d = new if os.path.isdir(new) and os.access(new, os.W_OK) else None
    if d is None:
        if os.access(here, os.W_OK):
            d = here
        else:
            d = os.path.join(os.path.expanduser("~"), ".orca_thermal")
            os.makedirs(d, exist_ok=True)
    _DATA[:] = [d]
    return d


def journal_path():
    return os.path.join(data_dir(), JOURNAL_NAME)


def measures_path():
    return os.path.join(data_dir(), measures_file.FILE_NAME)


def ensure_files():
    """Fichier de mesures, piece test et mode d'emploi dans le dossier des donnees. Version 0.17 : une seule
    piece test (single_piece), avec une boite a paroi fine ; la tour et l'etalon ne sont plus crees, ceux
    deja la restent, et leurs mesures comptent toujours. Le mode d'emploi est remis a jour s'il a change."""
    d = data_dir()
    try:
        measures_file.ensure(measures_path())
        single_piece.ensure_stl(os.path.join(d, single_piece.STL_NAME))
        en = i18n.lang() == "en"
        guide = os.path.join(d, test_piece.GUIDE_NAME_EN if en else test_piece.GUIDE_NAME)
        want = test_piece.GUIDE_EN if en else test_piece.GUIDE
        try:
            with open(guide, encoding="utf-8") as f:
                same = f.read() == want
        except OSError:
            same = False
        if not same:
            test_piece.write_guide(guide, "en" if en else "fr")
    except OSError:
        pass
    return d


def report_path():
    return os.path.join(data_dir(), "orca_thermal_rapport.txt")


def last_report():
    try:
        with open(report_path(), "r", encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def use_language():
    """Applique la langue voulue (choix de l'onglet, sinon celle d'Orca) ; rend « fr » ou « en »."""
    return i18n.use(data_dir())


def config_page():
    lang = use_language()
    folder = ensure_files()
    page = PAGE_HTML
    if lang == "en":
        from . import pages_en
        page = pages_en.apply(page, pages_en.CONFIG)
    return (page.replace("__DOSSIER__", html.escape(folder))
            .replace("__DEFAUT__", json.dumps(CONFIG_DEFAULTS))
            .replace("__MATIERES__", json.dumps(sorted(MATERIALS)))
            .replace("__RAPPORT__", json.dumps(last_report()))
            .replace("__VERSION__", __version__))


def run(path, raw_config):
    """Appel depuis Orca. Renvoie (statut, message) ; statut : 'ok', 'skip' ou 'error'.
    En cas d'erreur, le G-code reste tel quel."""
    cfg = effective_config(raw_config)
    use_language()
    if not cfg.get("actif", True):
        return "skip", T("IsoForma : plugin desactive dans ses reglages.")
    try:
        ensure_files()
        res = run_on_file(path, cfg, journal_path=journal_path(), report_path=report_path(),
                          measures_path=measures_path())
    except Exception as e:      # ne jamais bloquer l'export
        return "error", T("IsoForma : erreur, G-code non modifie (%s)") % e
    return ("ok" if res.changed else "skip"), res.message


PAGE_HTML = r"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>IsoForma</title>
<style>
:root{color-scheme:light dark;font:14px/1.5 "Segoe UI",system-ui,sans-serif;--bg:light-dark(#f6f5f1,#15191c);--panel:light-dark(#fffefb,#1d2327);--ink:light-dark(#1d2b33,#e3e9ec);--muted:light-dark(#65727a,#9fadb5);--line:light-dark(#dde2e3,#343e44);--soft:light-dark(#eff3f4,#262e33);--accent:light-dark(#1f5f8b,#8cc4ea);--accent-soft:light-dark(#dbe9f3,#22384a);--warm:light-dark(#a3542a,#eba57a);--warm-soft:light-dark(#f6e3d7,#4a2e20);--amber:light-dark(#b9770e,#f0b54f);--accent-ink:light-dark(#ffffff,#0f2232);--shadow:0 3px 16px #0e223010}
html[data-orca-theme=dark],html[data-theme=dark]{color-scheme:dark}html[data-orca-theme=light],html[data-theme=light]{color-scheme:light}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink)}button,input,select{font:inherit;color:inherit}button{cursor:pointer}[hidden]{display:none!important}:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.shell{max-width:1180px;margin:auto;padding:24px 28px 0}
header{display:flex;align-items:center;justify-content:space-between;gap:16px;padding-bottom:18px;border-bottom:1px solid var(--line)}
.identity{display:flex;align-items:center;gap:12px}.brand{width:42px;height:42px;color:var(--accent)}
h1{font-size:22px;margin:0;font-weight:650;letter-spacing:-.5px}.version{font:11px ui-monospace,monospace;color:var(--muted);margin-left:8px;vertical-align:middle}
.eyebrow{font-size:12px;color:var(--muted);margin:2px 0 0}
.switch{display:flex;align-items:center;gap:10px;font-size:12px;white-space:nowrap}
input[type=checkbox]{accent-color:var(--accent);width:18px;height:18px;cursor:pointer;margin:0}
input[role=switch]{appearance:none;background:var(--line);border-radius:30px;width:40px;height:23px;position:relative;border:1px solid transparent}
input[role=switch]::before{content:"";position:absolute;width:17px;height:17px;background:var(--panel);border-radius:50%;left:2px;top:2px;transition:transform .15s}
input[role=switch]:checked{background:var(--accent)}input[role=switch]:checked::before{transform:translateX(17px)}
.note{font-size:12px;color:var(--warm);background:var(--warm-soft);padding:9px 13px;border-radius:7px;margin:14px 0 0}
.kicker{font-size:10px;letter-spacing:1.6px;font-weight:700;color:var(--muted);margin:0 0 4px;text-transform:uppercase}
h2{font-size:24px;margin:0 0 6px;font-weight:600;letter-spacing:-.6px}h3{font-size:15px;margin:0;font-weight:650}
p{margin:0 0 10px}.muted{color:var(--muted)}.small{font-size:12px}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:14px;box-shadow:var(--shadow);padding:20px 22px}
.hero{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:26px;margin-top:22px;align-items:center}
.segmented{display:inline-flex;border:1px solid var(--line);border-radius:9px;padding:3px;background:var(--soft);margin:10px 0 4px}
.segmented button{border:0;background:none;padding:8px 16px;border-radius:7px;font-weight:600;font-size:13px;color:var(--muted)}
.segmented button[aria-pressed=true]{background:var(--accent);color:var(--accent-ink)}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 0}.chip{font-size:11.5px;padding:3px 9px;border-radius:20px;background:var(--accent-soft);color:var(--ink)}
.field{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 12px;align-items:center;padding:11px 0;border-bottom:1px solid var(--line)}
.field:last-child{border-bottom:0}.field label{font-weight:600;font-size:13px}.help{grid-column:1/-1;font-size:11.5px;color:var(--muted);margin:0}
ul.help{margin:6px 0 6px 18px;padding:0}ul.help li{margin:3px 0}code{font-size:11px;word-break:break-all}
.num{display:flex;align-items:center;gap:6px;font-size:11px;color:var(--muted)}
input[type=number],input[type=text],select{padding:7px 9px;border:1px solid var(--line);border-radius:7px;background:var(--panel);font-variant-numeric:tabular-nums}
input[type=number]{width:86px}select{min-width:150px}
input[aria-invalid=true]{border-color:var(--warm);outline-color:var(--warm)}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:20px}
.panel-head{margin-bottom:6px}.panel-head p{font-size:12px;color:var(--muted);margin:3px 0 0}
details{margin-top:8px}summary{cursor:pointer;font-size:12.5px;font-weight:600;color:var(--accent);padding:6px 0}
table{width:100%;border-collapse:collapse;font-size:12.5px;margin-top:8px}th{font-size:11px;font-weight:600;color:var(--muted);text-align:left;padding:4px 6px;border-bottom:1px solid var(--line)}
td{padding:5px 6px;border-bottom:1px solid var(--line);vertical-align:middle}td input[type=number]{width:78px}td input[type=text]{width:120px}td select{min-width:80px}

.icon{border:1px solid var(--line);background:var(--panel);border-radius:6px;width:28px;height:28px;line-height:1;color:var(--muted)}
.btn{padding:9px 16px;border-radius:7px;font-size:12px;font-weight:600;border:1px solid var(--line);background:var(--panel)}
.btn.primary{background:var(--accent);border-color:var(--accent);color:var(--accent-ink)}.btn:disabled{opacity:.5;cursor:wait}
.add{margin-top:10px}
pre.report{white-space:pre-wrap;font:11.5px/1.45 ui-monospace,Consolas,monospace;background:var(--soft);border-radius:8px;padding:12px 14px;max-height:340px;overflow:auto;margin:8px 0 0}
.figure svg{width:100%;height:auto;display:block}.figure text{font:12px "Segoe UI",sans-serif;fill:var(--muted)}.figure .strong{fill:var(--ink);font-weight:600}
svg .acc{stroke:var(--accent)}svg .war{stroke:var(--warm)}svg .mut{stroke:var(--muted)}svg .ink{stroke:var(--ink)}svg .f-accs{fill:var(--accent-soft)}svg .f-wars{fill:var(--warm-soft)}svg .f-soft{fill:var(--soft)}
.savebar{position:sticky;bottom:10px;z-index:3;display:flex;justify-content:space-between;align-items:center;gap:14px;margin:24px 0 0;padding:12px 16px;background:var(--panel);border:1px solid var(--line);border-radius:12px;box-shadow:0 4px 22px #0e223022}
.state{display:flex;align-items:center;gap:9px;font-size:12px;color:var(--muted)}.dot{width:7px;height:7px;border-radius:50%;background:var(--accent);flex-shrink:0}.dot.dirty{background:var(--amber)}.dot.bad{background:var(--warm)}
.actions{display:flex;gap:8px}
footer{font-size:10.5px;color:var(--muted);padding:14px 2px 20px}
@media(max-width:860px){.hero,.grid2{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
</style></head>
<body><div class="shell">
<header>
  <div class="identity">
    <svg class="brand" viewBox="0 0 40 40" aria-hidden="true"><path d="M12 34h16l-3-26H15z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-dasharray="3 2.5"/><path d="M9 34h22L28 8H12z" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round" transform="matrix(1 0 0 -1 0 42)"/></svg>
    <div><h1>IsoForma<span class="version">__VERSION__</span></h1><p class="eyebrow">Pr&eacute;-compense le retrait de la pi&egrave;ce au refroidissement, point par point.</p></div>
  </div>
  <label class="switch"><span>Plugin actif</span><input id="actif" type="checkbox" role="switch"></label>
</header>
<p id="ro-note" class="note" hidden>Ce pr&eacute;r&eacute;glage est en lecture seule : duplique-le dans Orca pour pouvoir enregistrer.</p>
<p id="off-note" class="note" hidden>Plugin d&eacute;sactiv&eacute; : le G-code export&eacute; ne sera pas modifi&eacute;.</p>

<section class="panel hero">
  <div>
    <p class="kicker">Automatique</p>
    <h2>Rien &agrave; remplir pour commencer</h2>
    <p class="muted small">&Agrave; chaque export, le plugin lit ce qu'Orca a mis dans le G-code, simule la chaleur pendant toute l'impression et le retrait de chaque point en refroidissant, puis imprime chaque point &agrave; l'oppos&eacute; de son d&eacute;placement pr&eacute;vu. La pi&egrave;ce sort droite une fois froide. Vitesse, temp&eacute;ratures et ventilateur ne sont jamais modifi&eacute;s.</p>
    <div class="chips" aria-label="Lu dans le G-code"><span class="chip">mati&egrave;re</span><span class="chip">buse et plateau</span><span class="chip">caisson</span><span class="chip">ventilateur</span><span class="chip">temps de chaque couche</span><span class="chip">forme et taille</span></div>
    <div class="segmented" role="group" aria-label="Mode">
      <button type="button" data-mode="auto" aria-pressed="true">Corriger automatiquement</button>
      <button type="button" data-mode="rapport" aria-pressed="false">Rapport seul</button>
    </div>
    <p id="mode-help" class="muted small"></p>
  </div>
  <div class="figure"><svg viewBox="0 0 420 220" role="img" aria-label="Principe : la pi&egrave;ce imprim&eacute;e est plus large en haut, elle sort droite apr&egrave;s retrait">
    <path d="M30 190h110v-150H30z" class="f-soft mut" stroke-width="1" stroke-dasharray="4 3"/>
    <path d="M30 190h110l-12-150H42z" class="f-wars war" stroke-width="2"/>
    <text x="85" y="210" text-anchor="middle">sans correction</text>
    <path d="M160 115h40M190 107l10 8-10 8" class="mut" fill="none" stroke-width="1.5"/>
    <path d="M230 190h110l12-150H218z" class="f-accs acc" stroke-width="2"/>
    <text x="285" y="210" text-anchor="middle">imprim&eacute;e (trap&egrave;ze invers&eacute;)</text>
    <path d="M355 115h22M369 107l8 8-8 8" class="mut" fill="none" stroke-width="1.5"/>
    <path d="M383 190h30v-150h-30z" class="f-soft ink" stroke-width="2"/>
    <text x="398" y="30" text-anchor="middle" class="strong">froide</text>
  </svg></div>
</section>

<div class="grid2">
  <section class="panel">
    <div class="panel-head"><h3>Ton atelier</h3><p>Seule valeur qu'Orca ne conna&icirc;t pas : la temp&eacute;rature de la pi&egrave;ce o&ugrave; se trouve l'imprimante.</p></div>
    <div class="field"><label for="temp_atelier">Temp&eacute;rature de la pi&egrave;ce</label><div class="num"><input id="temp_atelier" type="number" min="0" max="45" step="1"><span>&deg;C</span></div>
      <p class="help">Celle o&ugrave; la pi&egrave;ce sera mesur&eacute;e et utilis&eacute;e. La pi&egrave;ce sort juste &agrave; cette temp&eacute;rature : 1 &deg;C d'&eacute;cart change sa taille d'environ 2 % de son retrait.</p></div>
    <div class="field"><label for="enceinte">Imprimante</label><select id="enceinte"><option value="auto">D'apr&egrave;s Orca</option><option value="ouverte">Ouverte</option><option value="fermee">Ferm&eacute;e (caisson)</option></select>
      <p class="help">&laquo; D'apr&egrave;s Orca &raquo; : ferm&eacute;e si une temp&eacute;rature de caisson est r&eacute;gl&eacute;e dans le profil.</p></div>
    <div class="field" id="row-caisson"><label for="temp_caisson">Temp&eacute;rature dans le caisson</label><div class="num"><input id="temp_caisson" type="number" min="0" max="120" step="1"><span>&deg;C</span></div></div>
    <p class="help" style="margin-top:10px">Langue des textes du plugin : celle d'Orca. Pour en choisir une autre (fran&ccedil;ais ou anglais), utilise le choix &laquo; Langue &raquo; en haut de l'onglet &laquo; IsoForma Mesures &raquo;.</p>
  </section>
  <section class="panel">
    <div class="panel-head"><h3>Mati&egrave;re</h3><p>Lue dans le profil de filament. &Agrave; changer seulement si Orca ne la conna&icirc;t pas bien.</p></div>
    <div class="field"><label for="matiere">Mati&egrave;re</label><select id="matiere"></select></div>
    <details><summary>R&eacute;glages avanc&eacute;s (laisser tel quel = automatique)</summary>
      <div class="field"><label for="methode">M&eacute;thode de calcul</label><select id="methode"><option value="simulation">Simulation physique compl&egrave;te</option><option value="rapide">Calcul rapide</option></select>
        <p class="help">Simulation : la temp&eacute;rature de chaque petit volume de mati&egrave;re est suivie trait par trait, puis le retrait est calcul&eacute; en chaque point. Quelques secondes &agrave; quelques minutes par export. Calcul rapide : estimation couche par couche, instantan&eacute;e, moins fine.</p></div>
      <div class="field" id="row-finesse"><label for="finesse">Finesse de la simulation</label><select id="finesse"><option value="normale">Normale</option><option value="fine">Fine (plus long)</option></select></div>
      <div class="field"><label for="temp_figeage">Temp&eacute;rature de figeage (Tg ou Vicat)</label><div class="num"><input id="temp_figeage" type="number" min="-50" max="300" step="0.5" placeholder="auto"><span>&deg;C</span></div><p class="help">Sur la fiche technique du filament : Tg, sinon point Vicat.</p></div>
      <div class="field"><label for="dilatation">Dilatation thermique</label><div class="num"><input id="dilatation" type="number" min="0" max="400" step="1" placeholder="auto"><span>&times;10&#8315;&#8310;/K</span></div></div>
      <div class="field"><label for="coef_force">Ampleur forc&eacute;e</label><div class="num"><input id="coef_force" type="number" min="0.2" max="3" step="0.01" placeholder="appris"><span>&times;</span></div><p class="help">Vide : apprise de tes mesures. 1 = physique seule.</p></div>
      <p class="help" style="margin-top:8px">Les deux r&eacute;glages suivants ne servent qu'au calcul rapide : la simulation les calcule elle-m&ecirc;me.</p>
      <div class="field"><label for="chaleur">Effet des couches trop rapides</label><div class="num"><input id="chaleur" type="number" min="0" max="3" step="0.05"></div><p class="help">Retrait en plus quand une couche n'a pas le temps de refroidir. 0,5 par d&eacute;faut.</p></div>
      <div class="field"><label for="maintien">Hauteur de maintien par le plateau</label><div class="num"><input id="maintien" type="number" min="0.05" max="2" step="0.01"><span>&times; largeur</span></div><p class="help">Jusqu'o&ugrave; le plateau retient le bas de la pi&egrave;ce, en fraction de sa largeur. 0,24 par d&eacute;faut.</p></div>
    </details>
  </section>
</div>

<section class="panel" style="margin-top:20px">
  <div class="panel-head"><h3>Apprendre de tes impressions</h3><p>Le plugin compare tes mesures avec ce qu'il avait pr&eacute;vu et ajuste son calcul : ampleur du retrait de chaque filament, maintien du plateau, retrait en hauteur, et d&eacute;fauts propres &agrave; ton imprimante (pour la largeur du trait et la premi&egrave;re couche, il te dit quoi r&eacute;gler). Chaque profil de filament d'Orca apprend &agrave; part, en partant de ce que sa famille a d&eacute;j&agrave; appris : donne un profil &agrave; part &agrave; ton PLA bois ou soie. Le rapport affiche l'erreur restante.</p></div>
  <p class="help"><b>Le plus simple : l'onglet &laquo;&nbsp;IsoForma Mesures&nbsp;&raquo;</b> dans la fen&ecirc;tre principale d'Orca. Tu y tapes tes mesures sur le dessin de la pi&egrave;ce test ou de tes propres pi&egrave;ces, et le plugin apprend tout de suite.</p>
  <p class="help">Dans le dossier de données du plugin <code>__DOSSIER__</code> :</p>
  <ul class="help">
    <li><b>mesures.csv</b> : le tableau o&ugrave; l'onglet range tes mesures. Tu peux aussi l'ouvrir avec LibreOffice Calc (s&eacute;parateur point-virgule) : une ligne par cote mesur&eacute;e, jusqu'&agrave; 3 lectures par cote, et la temp&eacute;rature de la pi&egrave;ce au moment de la mesure.</li>
    <li><b>isoforma_piece_test.stl</b> : la pi&egrave;ce test, cr&eacute;&eacute;e ici par le plugin (une bo&icirc;te &agrave; paroi fine de 86 mm autour d'une colonne &agrave; &eacute;tages, ronds de 15 &agrave; 70 mm, 71 mm de haut). Dans Orca : Fichier &gt; Importer (Ctrl+I), puis ce dossier. Elle se mesure avec son plan de mesure de 12 cotes, dans l'onglet.</li>
    <li><b>mode_d_emploi_mesures.txt</b> : comment mesurer. Attends 1 heure apr&egrave;s l'impression, &eacute;vite la couture et le premier millim&egrave;tre.</li>
  </ul>
  <p class="help">Une seule pi&egrave;ce test par filament suffit pour un premier essai r&eacute;ussi sur tes propres pi&egrave;ces. Ensuite, mesure une de tes pi&egrave;ces de plus de 50 mm de temps en temps : chaque mesure affine la simulation.</p>
</section>

<section class="panel" style="margin-top:20px">
  <div class="panel-head"><h3>Corrections manuelles par hauteur (facultatif)</h3><p>Pour ajouter une correction &agrave; la main, en plus de l'automatique : de combien &eacute;largir les murs ou agrandir les trous entre deux hauteurs. Valeur positive = &eacute;largir, n&eacute;gative = resserrer. La valeur passe en douceur du d&eacute;but &agrave; la fin.</p></div>
  <table><thead><tr><th>De (mm)</th><th>&Agrave; (mm)</th><th>Murs au d&eacute;but</th><th>Murs &agrave; la fin</th><th>Trous au d&eacute;but</th><th>Trous &agrave; la fin</th><th></th></tr></thead><tbody id="corrections"></tbody></table>
  <button type="button" class="btn add" id="add-correction">+ Ajouter une plage</button>
</section>

<section class="panel" style="margin-top:20px">
  <div class="panel-head"><h3>Dernier rapport</h3><p>Ce que le plugin a lu et d&eacute;cid&eacute; au dernier export.</p></div>
  <pre class="report" id="report"></pre>
</section>

<div class="savebar">
  <div class="state"><span id="dot" class="dot"></span><span id="status">Pr&ecirc;t.</span></div>
  <div class="actions"><button type="button" class="btn" id="reset">Valeurs par d&eacute;faut</button><button type="button" class="btn" id="revert">Annuler</button><button type="button" class="btn primary" id="save">Enregistrer</button></div>
</div>
<footer>Simulation : chaleur suivie trait par trait (conduction, ventilateur pr&egrave;s de la buse, plateau, caisson, refroidissement final), figeage de la mati&egrave;re selon son histoire thermique (relaxation pr&egrave;s de Tg, mod&egrave;le de Tool-Narayanaswamy-Moynihan), puis retrait par &eacute;l&eacute;ments finis, pi&egrave;ce libre et pi&egrave;ce coll&eacute;e au plateau. Chaque point est imprim&eacute; &agrave; l'oppos&eacute; de son d&eacute;placement pr&eacute;vu. N&eacute;cessite NumPy (install&eacute; par Orca) ; sinon le calcul rapide est utilis&eacute;. Pr&eacute;requis du profil : extrusion relative (M83), arc fitting d&eacute;sactiv&eacute;.</footer>
</div>
<script>
var DEFAUT = __DEFAUT__;
var MATIERES = __MATIERES__;
var RAPPORT = __RAPPORT__;
var saved = null, saving = null, mode = "auto";
function $(id) { return document.getElementById(id); }
function num(v) { if (v === null || v === undefined) { return NaN; } var s = String(v).replace(",", ".").trim(); return s === "" ? NaN : Number(s); }
function fmt(v, d) { return isFinite(v) ? v.toFixed(d).replace(".", ",") : "–"; }
function parseList(v) { if (Array.isArray(v)) { return v; } try { var x = JSON.parse(v || "[]"); return Array.isArray(x) ? x : []; } catch (e) { return []; } }
function merge(v) {
  var c = JSON.parse(JSON.stringify(DEFAUT));
  try {
    if (typeof v === "string") { v = v.trim() ? JSON.parse(v) : {}; }
    if (v && typeof v === "object") { Object.keys(c).forEach(function (k) { if (k in v) { c[k] = v[k]; } }); }
  } catch (e) {}
  return c;
}
(function () {
  var s = $("matiere");
  var o = document.createElement("option"); o.value = "auto"; o.textContent = "Lue dans Orca"; s.appendChild(o);
  MATIERES.forEach(function (m) { var e = document.createElement("option"); e.value = m; e.textContent = m; s.appendChild(e); });
})();
function cell(tr, node) { var td = document.createElement("td"); td.appendChild(node); tr.appendChild(td); return td; }
function input(type, value, attrs) {
  var i = document.createElement("input"); i.type = type;
  if (type === "checkbox") { i.checked = !!value; } else { i.value = (value === undefined || value === null) ? "" : value; }
  Object.keys(attrs || {}).forEach(function (k) { i.setAttribute(k, attrs[k]); });
  i.addEventListener("input", render); i.addEventListener("change", render);
  return i;
}
function delButton(tr) {
  var b = document.createElement("button"); b.type = "button"; b.className = "icon"; b.textContent = "×"; b.setAttribute("aria-label", "Supprimer la ligne");
  b.addEventListener("click", function () { tr.remove(); render(); }); return b;
}
function addCorrection(z) {
  z = z || {z_debut: "", z_fin: "", murs_debut: 0, murs_fin: 0, trous_debut: 0, trous_fin: 0};
  var tr = document.createElement("tr");
  [["z_debut", 0, 0.1], ["z_fin", 0, 0.1], ["murs_debut", -0.5, 0.01], ["murs_fin", -0.5, 0.01], ["trous_debut", -0.5, 0.01], ["trous_fin", -0.5, 0.01]].forEach(function (f) {
    cell(tr, input("number", z[f[0]], {min: f[1], step: f[2]})).dataset.k = f[0];
  });
  cell(tr, delButton(tr));
  $("corrections").appendChild(tr);
}
function rowValues(tr) {
  var o = {};
  tr.querySelectorAll("td[data-k]").forEach(function (td) {
    var el = td.firstChild, k = td.dataset.k;
    if (el.type === "checkbox") { o[k] = el.checked; }
    else if (el.type === "number") { var n = num(el.value); o[k] = isFinite(n) ? n : ""; }
    else { o[k] = el.value; }
  });
  return o;
}
function collect() {
  var c = merge(saved || {}), bad = false;
  c.actif = $("actif").checked; c.mode = mode;
  c.enceinte = $("enceinte").value; c.matiere = $("matiere").value;
  c.methode = $("methode").value; c.finesse = $("finesse").value;
  [["temp_atelier", 0, 45, true], ["temp_caisson", 0, 120, true], ["chaleur", 0, 3, true], ["maintien", 0.05, 2, true],
   ["temp_figeage", -50, 300, false], ["dilatation", 0, 400, false], ["coef_force", 0.2, 3, false]].forEach(function (f) {
    var el = $(f[0]), raw = String(el.value).trim(), n = num(raw);
    var ok = raw === "" ? !f[3] : (isFinite(n) && n >= f[1] && n <= f[2]);
    el.setAttribute("aria-invalid", ok ? "false" : "true");
    if (!ok) { bad = true; }
    c[f[0]] = raw === "" ? "" : n;
  });
  var zs = [];
  $("corrections").querySelectorAll("tr").forEach(function (tr) { zs.push(rowValues(tr)); });
  c.corrections = JSON.stringify(zs);
  return bad ? null : c;
}
function same(a, b) { return JSON.stringify(a) === JSON.stringify(b); }
function setStatus(t, kind) { $("status").textContent = t; $("dot").className = "dot" + (kind ? " " + kind : ""); }
function render() {
  document.querySelectorAll(".segmented button").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.mode === mode)); });
  $("mode-help").textContent = mode === "auto" ? "Le G-code est corrigé à chaque export. Le rapport ci-dessous dit ce qui a été fait." : "Le G-code n'est pas modifié : le plugin calcule seulement et écrit son rapport.";
  $("off-note").hidden = $("actif").checked;
  $("row-caisson").hidden = $("enceinte").value === "ouverte";
  $("row-finesse").hidden = $("methode").value !== "simulation";
  var c = collect();
  if (!c) { setStatus("Une valeur est hors limites : corrige le champ entouré.", "bad"); $("save").disabled = true; return; }
  $("save").disabled = false;
  if (saved && same(c, saved)) { setStatus("Enregistré.", ""); } else { setStatus("Modifications non enregistrées.", "dirty"); }
}
function show(c) {
  $("actif").checked = !!c.actif; mode = c.mode === "rapport" ? "rapport" : "auto";
  $("enceinte").value = c.enceinte || "auto"; $("matiere").value = (c.matiere || "auto");
  $("methode").value = c.methode === "rapide" ? "rapide" : "simulation"; $("finesse").value = c.finesse === "fine" ? "fine" : "normale";
  if (!$("matiere").value) { $("matiere").value = "auto"; }
  ["temp_atelier", "temp_caisson", "chaleur", "maintien", "temp_figeage", "dilatation", "coef_force"].forEach(function (k) { $(k).value = (c[k] === undefined || c[k] === null) ? "" : c[k]; });
  $("corrections").innerHTML = ""; parseList(c.corrections).forEach(addCorrection);
  render();
}
var bridge = {
  get: function () { return Promise.resolve(window.orca && window.orca.getConfig ? window.orca.getConfig() : "{}"); },
  readOnly: function () { try { return !!(window.orca.getContext && window.orca.getContext().readOnly); } catch (e) { return false; } },
  save: function (values) {
    if (!window.orca || !window.orca.saveConfig) { return Promise.reject(new Error("pas de lien avec Orca.")); }
    if (bridge.readOnly()) { return Promise.reject(new Error("Préréglage en lecture seule.")); }
    if (saving) { return Promise.reject(new Error("Un enregistrement est déjà en cours.")); }
    return new Promise(function (resolve, reject) {
      if (typeof window.orca.onConfig !== "function") {
        Promise.resolve(window.orca.saveConfig(values)).then(function (ok) { ok === false ? reject(new Error("Enregistrement refusé.")) : resolve(true); }, reject);
        return;
      }
      var timer = setTimeout(function () { saving = null; reject(new Error("Orca n'a pas confirmé l'enregistrement.")); }, 8000);
      saving = {values: values, resolve: resolve, reject: reject, timer: timer};
      try { window.orca.saveConfig(values); } catch (e) { clearTimeout(timer); saving = null; reject(e); }
    });
  }
};
if (window.orca && typeof window.orca.onConfig === "function") {
  window.orca.onConfig(function (cfg) {
    if (!saving) { return; }
    var actual = merge(cfg);
    if (Object.keys(saving.values).every(function (k) { return same(actual[k], saving.values[k]); })) {
      var p = saving; saving = null; clearTimeout(p.timer); p.resolve(true);
    }
  });
}
function load() {
  $("report").textContent = RAPPORT || "Pas encore de rapport : il apparaîtra ici après le premier export d'un G-code.";
  bridge.get().then(function (v) { saved = merge(v); show(saved); }, function () {
    saved = merge({}); show(saved); setStatus("Lecture des réglages impossible : valeurs par défaut affichées.", "bad");
  }).then(function () { if (bridge.readOnly()) { $("ro-note").hidden = false; } });
}
document.querySelectorAll(".segmented button").forEach(function (b) { b.addEventListener("click", function () { mode = b.dataset.mode; render(); }); });
["actif", "enceinte", "matiere", "methode", "finesse", "temp_atelier", "temp_caisson", "chaleur", "maintien", "temp_figeage", "dilatation", "coef_force"].forEach(function (id) {
  $(id).addEventListener("input", render); $(id).addEventListener("change", render);
});
$("add-correction").addEventListener("click", function () { addCorrection(); render(); });
$("reset").addEventListener("click", function () { show(merge({})); });
$("revert").addEventListener("click", function () { if (saved) { show(saved); } });
$("save").addEventListener("click", function () {
  var c = collect();
  if (!c) { render(); return; }
  $("save").disabled = true; setStatus("Enregistrement…", "dirty");
  bridge.save(c).then(function () { saved = c; render(); }, function (e) { setStatus("Non enregistré : " + e.message, "bad"); $("save").disabled = false; });
});
load();
</script></body></html>
"""
