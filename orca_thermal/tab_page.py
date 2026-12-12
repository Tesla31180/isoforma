"""Page HTML de l'onglet "IsoForma Mesures" (voir tab.py pour les messages echanges avec le plugin)."""

TAB_HTML = r'''<!doctype html>
<html lang="__LANG__"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>IsoForma Mesures</title>
<style>
:root{color-scheme:light dark;font:14px/1.5 "Segoe UI",system-ui,sans-serif;--bg:light-dark(#f6f5f1,#15191c);--panel:light-dark(#fffefb,#1d2327);--ink:light-dark(#1d2b33,#e3e9ec);--muted:light-dark(#65727a,#9fadb5);--line:light-dark(#dde2e3,#343e44);--soft:light-dark(#eff3f4,#262e33);--accent:light-dark(#1f5f8b,#8cc4ea);--accent-soft:light-dark(#dbe9f3,#22384a);--warm:light-dark(#a3542a,#eba57a);--warm-soft:light-dark(#f6e3d7,#4a2e20);--ok:light-dark(#2f7a4b,#8fd3a8);--ok-soft:light-dark(#e1f1e6,#1f3a2a);--accent-ink:light-dark(#ffffff,#0f2232);--shadow:0 3px 16px #0e223010}
html[data-orca-theme=dark],html[data-theme=dark]{color-scheme:dark}html[data-orca-theme=light],html[data-theme=light]{color-scheme:light}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink)}button,input,select{font:inherit;color:inherit}button{cursor:pointer}[hidden]{display:none!important}:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.shell{max-width:1180px;margin:auto;padding:22px 28px 30px}
header{display:flex;align-items:center;justify-content:space-between;gap:16px;padding-bottom:16px;border-bottom:1px solid var(--line)}
.identity{display:flex;align-items:center;gap:12px}.brand{width:40px;height:40px;color:var(--accent);flex:none}
h1{font-size:21px;margin:0;font-weight:650;letter-spacing:-.4px}.version{font:11px ui-monospace,monospace;color:var(--muted);margin-left:6px;vertical-align:middle;font-weight:400}
.eyebrow{font-size:12.5px;color:var(--muted);margin:2px 0 0}
.status{min-height:22px;margin:12px 0 0;font-size:13px}.status.ok{color:var(--ok)}.status.warn{color:var(--warm)}
.rappel{font-size:12.5px;background:var(--warm-soft);border-left:4px solid var(--warm);padding:9px 13px;border-radius:0 8px 8px 0;margin:12px 0 0}.cv-help{font-size:12.5px;margin:10px 0 0}
.note{font-size:12.5px;color:var(--warm);background:var(--warm-soft);padding:10px 13px;border-radius:8px;margin:12px 0 0;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
.kicker{font-size:10px;letter-spacing:1.6px;font-weight:700;color:var(--muted);margin:0 0 3px;text-transform:uppercase}
h2{font-size:19px;margin:0;font-weight:620;letter-spacing:-.4px}p{margin:0 0 8px}.muted{color:var(--muted)}.small{font-size:12px}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:14px;box-shadow:var(--shadow);padding:18px 22px 20px;margin-top:18px}
.panel-head{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:12px}
.lead{font-size:12.5px;color:var(--muted);margin:4px 0 0;max-width:660px}
label.pick{display:flex;flex-direction:column;gap:3px;font-size:11.5px;font-weight:600;color:var(--muted)}
input[type=text],input[type=date],select{padding:7px 9px;border:1px solid var(--line);border-radius:7px;background:var(--panel);font-variant-numeric:tabular-nums}
select{min-width:230px;max-width:100%}input.n{width:84px;text-align:right}
input[aria-invalid=true]{border-color:var(--warm);background:var(--warm-soft)}
.btn{padding:9px 16px;border-radius:8px;font-size:12.5px;font-weight:600;border:1px solid var(--line);background:var(--panel)}
.btn.primary{background:var(--accent);border-color:var(--accent);color:var(--accent-ink)}.btn.sent,.btn.sent:disabled{background:var(--ok);border-color:var(--ok);color:light-dark(#ffffff,#0f2a1b);opacity:1}.btn:disabled{opacity:.5;cursor:default}
.btn.link{border:0;background:none;color:var(--accent);padding:3px 6px}
.info{font-size:12.5px;color:var(--muted);margin:0 0 12px}
.test-grid{display:grid;grid-template-columns:minmax(250px,320px) minmax(0,1fr);gap:26px;align-items:start}
.figure{margin:0;position:sticky;top:12px}.figure svg{width:100%;height:auto;display:block}
.figure text{font:11px "Segoe UI",sans-serif;fill:var(--muted)}.figure .t{fill:var(--ink);font-weight:600;font-size:11.5px}
.figure .body{fill:var(--soft);stroke:var(--ink);stroke-width:1.3}.figure .wall{stroke:var(--muted);stroke-dasharray:3 3;fill:none}
.figure .bed{stroke:var(--muted);stroke-width:3}.figure .dim{stroke:var(--muted);stroke-width:1.1;fill:none}
.figure .dim.on{stroke:var(--accent);stroke-width:2.8}.figure .ring{fill:none;stroke:var(--ink);stroke-width:1.3}
.figure .ring.on{stroke:var(--accent);stroke-width:3.2}.figure .solid{stroke:none;color:var(--ink)}.figure .small-note{font-size:10px}.figure .muted{fill:var(--muted)}.figure text.on{fill:var(--accent);font-weight:700}.figure .mark{fill:var(--warm)}
.caption{font-size:12.5px;background:var(--soft);border-radius:8px;padding:9px 12px;margin-top:10px;min-height:58px}.caption b{display:block}
.howto{font-size:12px;color:var(--muted);margin:10px 0 0 16px;padding:0}.howto li{margin:2px 0}
.old-tube{margin-top:16px;border-top:1px solid var(--line);padding-top:6px}.old-tube>.help{margin:4px 0 10px}.old-tube>.pick-wrap{margin-bottom:12px}
.temp{display:flex;align-items:center;gap:10px;flex-wrap:wrap;background:var(--accent-soft);border-radius:9px;padding:10px 12px;margin-bottom:10px}
.temp label{font-weight:600;font-size:13px}.temp .help{flex-basis:100%;font-size:11.5px;color:var(--muted);margin:0}
table{width:100%;border-collapse:collapse;font-size:12.5px}
th{font-size:11px;font-weight:600;color:var(--muted);text-align:left;padding:5px 6px;border-bottom:1px solid var(--line)}
td{padding:4px 6px;border-bottom:1px solid var(--line);vertical-align:middle}tr.focus td{background:var(--accent-soft)}
td.lab{font-weight:600}td.lab small{display:block;font-weight:400;color:var(--muted);font-size:11px}td.lab small.warn{color:var(--warm)}
td.target{font-variant-numeric:tabular-nums;color:var(--muted);white-space:nowrap}
td.dev{font-variant-numeric:tabular-nums;font-size:12px;white-space:nowrap;min-width:130px}
.warn{color:var(--warm)}.flag{display:inline-block;font-size:10.5px;padding:1px 7px;border-radius:10px;background:var(--warm-soft);color:var(--warm)}
.flag.ok{background:var(--ok-soft);color:var(--ok)}
.actions{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin-top:14px}
.empty{background:var(--soft);border-radius:10px;padding:14px 16px;font-size:13px}.empty ol{margin:6px 0 0 18px;padding:0}.empty li{margin:3px 0}
.tiles{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;margin:10px 0 6px}
.tile{border:1px solid var(--line);border-radius:11px;padding:11px 13px}
.tile .k{font-size:11px;color:var(--muted);font-weight:600}.tile .v{font-size:24px;font-weight:650;letter-spacing:-.5px;font-variant-numeric:tabular-nums;margin:2px 0}
.tile .s{font-size:11px;color:var(--muted)}.tile.good .v{color:var(--ok)}.tile.bad .v{color:var(--warm)}
ul.list{margin:6px 0 0 18px;padding:0;font-size:12.5px}ul.list li{margin:3px 0}
details{margin-top:10px}summary{cursor:pointer;font-size:12.5px;font-weight:600;color:var(--accent);padding:4px 0}
pre.report{white-space:pre-wrap;font:11.5px/1.45 ui-monospace,Consolas,monospace;background:var(--soft);border-radius:8px;padding:12px 14px;max-height:320px;overflow:auto;margin:6px 0 0}
.own-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px 14px;align-items:end}
.own-grid label{display:flex;flex-direction:column;gap:3px;font-size:11.5px;font-weight:600;color:var(--muted)}
.own-grid .wide{grid-column:span 2}.own-grid .full{grid-column:1/-1}
.own-grid input[type=text],.own-grid input[type=date],.own-grid select{width:100%;min-width:0}
.reads{display:flex;gap:6px}.reads input{width:100%;min-width:0;text-align:right}
.own-list{margin-top:16px}td.num{font-variant-numeric:tabular-nums;white-space:nowrap}
td.st{font-size:11.5px}td.st small{display:block;color:var(--muted)}.used{color:var(--ok)}.ign{color:var(--warm)}
.confirm{display:inline-flex;gap:4px;align-items:center;font-size:11.5px;white-space:nowrap}
.plan-pick{display:flex;gap:14px;flex-wrap:wrap;align-items:flex-end;margin-bottom:12px}
.pick-wrap{display:flex;gap:6px;align-items:flex-end;flex-wrap:wrap}.forget{font-size:11.5px;display:inline-flex;align-items:center;min-height:30px}
.confirm.wrap{white-space:normal;flex-wrap:wrap;color:var(--warm);font-weight:600}
.reset{margin-top:20px}.reset h3{font-size:14px;margin:0 0 6px;font-weight:620}.reset p{margin:0 0 10px;font-size:12.5px;color:var(--muted);max-width:820px}
.load-row{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:2px 0 12px}.load-row .help{margin:0}
.btn.danger{background:var(--warm);border-color:var(--warm);color:#fff}
.plan-grid{display:grid;grid-template-columns:minmax(0,1fr);gap:16px;align-items:start;margin-bottom:6px}
.figure.plan-fig{position:static;max-width:880px}.plan-fig .cut{stroke:var(--ink);stroke-width:1.1;fill-rule:evenodd}
.plan-fig .cl{stroke:var(--warm);stroke-width:1.2;stroke-dasharray:9 3 2 3;fill:none}.plan-fig .lab{fill:var(--warm);font-weight:700;font-size:12px}
.plan-fig .frame{fill:none;stroke:var(--line);stroke-width:1}.plan-fig text.val{paint-order:stroke;stroke:var(--panel);stroke-width:3.5px;stroke-linejoin:round;fill:var(--ink);font-weight:600}.plan-fig .arrow{fill:var(--muted)}
.plan-fig .on .cl,.plan-fig .on .dim,.plan-fig .dim.on{stroke:var(--accent);stroke-width:2.4}.plan-fig .on .lab,.plan-fig .on text{fill:var(--accent)}
.plan-fig .on .arrow{fill:var(--accent)}.plan-fig .on .frame{stroke:var(--accent);stroke-width:2}
td.lab .why{display:block;font-weight:400;color:var(--muted);font-size:11px}input.v{width:84px;text-align:right}
.pl-rows td.lab{min-width:280px}
h3.sub{font-size:14px;margin:22px 0 10px;font-weight:620;padding-top:16px;border-top:1px solid var(--line)}
footer{margin-top:18px;font-size:11.5px;color:var(--muted)}
.head-actions{display:flex;align-items:flex-end;gap:12px}.lang-pick{font-size:11.5px;color:var(--muted);display:flex;flex-direction:column;gap:3px}.lang-pick select{font-size:12.5px;padding:5px 8px}.lang-why{font-size:11px;max-width:520px;overflow-wrap:anywhere;color:var(--warm);user-select:text;white-space:normal}
.views{display:flex;gap:4px;margin-top:14px;border-bottom:1px solid var(--line)}
.view-tab{padding:9px 16px;font-size:13px;font-weight:600;border:0;border-bottom:3px solid transparent;background:none;color:var(--muted);margin-bottom:-1px}
.view-tab[aria-selected=true]{color:var(--accent);border-bottom-color:var(--accent)}
.guide{max-width:860px;font-size:13.5px;line-height:1.6}.guide p{margin:0 0 9px}.guide .sub{color:var(--muted)}
.guide h3.g-h{font-size:16px;margin:26px 0 9px;padding-bottom:5px;border-bottom:2px solid var(--accent);font-weight:640;scroll-margin-top:12px}.guide h4{font-size:13.5px;margin:16px 0 6px}
.guide ol,.guide ul{margin:0 0 10px 6px;padding-left:18px}.guide li{margin:0 0 5px}
.guide .box{background:var(--soft);border-left:3px solid var(--accent);padding:10px 14px;margin:12px 0;border-radius:0 8px 8px 0}.guide .box p:last-child{margin-bottom:0}.guide .box.key{background:var(--warm-soft);border-left:4px solid var(--warm)}
.guide code,.guide .mono{font:11.5px ui-monospace,Consolas,monospace;background:var(--soft);padding:1px 4px;border-radius:3px;word-break:normal}
.guide table{margin:8px 0 12px;font-size:12px}.guide th,.guide td{border:1px solid var(--line);padding:5px 7px;vertical-align:top}.guide th{background:var(--soft)}
.guide td.fill{background:#fff4c7;color:#1d2430;font-weight:700}
.guide .fig{display:flex;gap:18px;flex-wrap:wrap;margin:8px 0 12px}.guide .fig figure{margin:0;flex:1;min-width:240px;max-width:340px;background:#fff;color:#1d2430;border:1px solid var(--line);border-radius:10px;padding:8px}
.guide figcaption{font-size:11.5px;color:#5b6575;text-align:center;margin-top:4px}
.guide .report{font:11px/1.45 ui-monospace,Consolas,monospace;background:#1f2633;color:#e8ecf2;padding:10px 12px;border-radius:6px;white-space:pre;overflow:auto;margin:0 0 12px}
.guide .small{font-size:12px;color:var(--muted)}.guide .two{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.g-toc{background:var(--soft);border-radius:10px;padding:10px 14px;margin:10px 0 4px}.g-toc ol{margin:0;padding-left:4px;columns:2;column-gap:28px;list-style:none}.g-toc li{margin:2px 0}.g-toc a{color:var(--accent);text-decoration:none}.g-toc a:hover{text-decoration:underline}code{font-size:11px;word-break:break-all}
@media (max-width:880px){.test-grid{grid-template-columns:1fr}.figure{position:static;max-width:360px}.tiles{grid-template-columns:repeat(2,minmax(0,1fr))}.own-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
</style></head>
<body>
<div class="shell">
<header>
  <div class="identity">
    <svg class="brand" viewBox="0 0 40 40" aria-hidden="true"><ellipse cx="20" cy="10" rx="14" ry="5" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M6 10v18c0 2.8 6.3 5 14 5s14-2.2 14-5V10" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M11 21h18" stroke="currentColor" stroke-width="2" stroke-dasharray="2 2.5"/></svg>
    <div><h1>IsoForma Mesures <span class="version">__VERSION__</span></h1>
    <p class="eyebrow">Tape ici tes mesures après impression : le plugin apprend tout de suite et corrige mieux les impressions suivantes.</p></div>
  </div>
  <div class="head-actions"><label class="lang-pick">Langue<select id="lang"><option value="auto">Automatique (celle d'Orca)</option><option value="fr">Français</option><option value="en">English</option></select><span id="lang-why" class="lang-why" hidden></span></label>
  <button class="btn" type="button" id="refresh">Rafraîchir</button></div>
</header>
<div class="views" role="tablist" aria-label="Volets de l'onglet">
  <button class="view-tab" type="button" role="tab" id="tab-mesures" aria-controls="view-mesures" aria-selected="true">Mesures</button>
  <button class="view-tab" type="button" role="tab" id="tab-guide" aria-controls="view-guide" aria-selected="false">Guide des mesures</button>
</div>
<div id="view-mesures" role="tabpanel" aria-labelledby="tab-mesures">
<p id="status" class="status" role="status" aria-live="polite"></p>
<p id="lock" class="note" hidden>mesures.csv est ouvert dans LibreOffice Calc. Ferme-le avant d'enregistrer ici, sinon Calc effacera tes saisies quand tu l'enregistreras.</p>

<section class="panel plan-box" data-box="test" aria-labelledby="test-title">
  <div class="panel-head">
    <div><p class="kicker">Pièce test</p><h2 id="test-title">Une seule pièce à imprimer</h2></div>
    <div class="pick-wrap pl-pick" hidden><label class="pick">Impression<select class="pl-export"></select></label><label class="pick pl-piece-pick" hidden>Pièce<select class="pl-piece"></select></label><span class="forget" data-forget="test"></span></div>
  </div>
  <div class="load-row">
    <button class="btn primary" type="button" id="load-piece">Charger la pièce test dans Orca</button>
    <button class="btn" type="button" id="open-folder">Ouvrir le dossier</button>
    <span class="help"><b>isoforma_piece_test.stl</b>, créée par le plugin dans : <code id="piece-folder"></code></span>
  </div>
  <p class="rappel"><b>Tes mesures font la précision de la simulation : prends ton temps.</b> <b>Attends au moins 1 heure</b> que la pièce refroidisse, décollée du plateau : une pièce encore tiède paraît plus grande et trompe la simulation. Pied à coulisse remis à zéro, le même geste à chaque fois, 3 lectures par cote. <b>Puis continue d'ajouter des mesures de temps en temps</b> : la simulation devient de plus en plus juste.</p>
  <div id="test-empty" class="empty pl-empty" hidden>
    <b>Une seule pièce test pour chaque filament.</b>
    <ol>
      <li><b>D'où elle sort</b> : le plugin a créé lui-même <b>isoforma_piece_test.stl</b> dans son dossier de données : <code id="empty-folder"></code></li>
      <li>Clique sur <b>« Charger la pièce test dans Orca »</b>, juste au-dessus. Sinon, dans Orca : <b>Fichier &gt; Importer &gt; Importer 3MF/STL/STEP…</b> (Ctrl+I), va dans ce dossier et choisis ce fichier. Garde son nom : c'est grâce à lui que le plugin la reconnaît.</li>
      <li>Exporte le G-code avec le plugin actif, imprime, puis <b>attends au moins 1 heure</b> qu'elle refroidisse, pièce décollée.</li>
      <li>Mesure-la ici même : après l'export, son plan de 12 cotes apparaît dans cette partie et montre où poser le pied à coulisse.</li>
    </ol>
    <p class="help">Cette seule pièce suffit pour un premier essai réussi sur tes propres pièces. Ensuite, mesure une de tes pièces de temps en temps : chaque mesure affine la simulation.</p>
  </div>
  <div class="plan-grid pl-body" hidden>
    <figure class="figure plan-fig">
      <svg class="pl-svg" viewBox="0 0 660 330" role="img" aria-label="Plan de mesure de la pièce test : vue de face avec les hauteurs des coupes, et coupes vues de dessus avec les cotes à mesurer"></svg>
      <figcaption class="caption pl-caption"><b>Clique dans une case</b>Le dessin montre la coupe et la cote à mesurer.</figcaption>
    </figure>
    <form class="pl-form" novalidate>
      <p class="info pl-info"></p>
      <div class="temp">
        <label for="t-temp">Température de la pièce quand tu mesures</label>
        <span><input class="n pl-temp" type="text" id="t-temp" inputmode="decimal" autocomplete="off" placeholder="ex. 18,5"> °C</span>
        <p class="help">Celle de ton atelier si la pièce y est depuis 1 heure. 1 °C d'erreur fausse la mesure d'environ 2 % du retrait.</p>
      </div>
      <table>
        <thead><tr><th scope="col">Cote</th><th scope="col">Voulue (mm)</th><th scope="col">Lecture 1</th><th scope="col">Lecture 2</th><th scope="col">Lecture 3</th><th scope="col">Écart</th></tr></thead>
        <tbody class="pl-rows"></tbody>
      </table>
      <div class="actions">
        <button class="btn primary pl-save" type="submit">Enregistrer et apprendre</button>
        <span class="small muted pl-hint"></span>
      </div>
      <div class="note pl-lock" hidden><span class="lock-text"></span><button class="btn" type="button" data-force="1">Enregistrer quand même</button></div>
    </form>
  </div>
  <details class="old-tube" id="tour-box" hidden>
    <summary>Ancienne pièce test : le tube de 120 mm (versions d'avant la 0.17)</summary>
    <p class="help">La pièce test ci-dessus le remplace. Tes mesures du tube restent comptées, et tu peux encore les compléter ici.</p>
    <div class="pick-wrap" id="groupe-pick"><label class="pick">Impression<select id="groupe"></select></label><span class="forget" data-forget="tour"></span></div>
  <div id="test-body" class="test-grid">
    <div>
      <figure class="figure" id="drawing">
        <svg viewBox="0 0 360 410" role="img" aria-label="Dessin de la pièce test : vue de face avec les hauteurs de mesure et les couches pleines des bords, vue de dessus avec les sens X et Y">
          <defs><pattern id="hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="5" stroke="currentColor" stroke-width="1.2" opacity=".35"/></pattern></defs>
          <text class="t" x="6" y="16">Vue de face <tspan class="muted" font-weight="400">(hauteurs pas à l'échelle)</tspan></text>
          <rect class="body" x="70" y="40" width="220" height="120"/>
          <rect class="solid" x="70" y="40" width="220" height="10" fill="url(#hatch)"/>
          <rect class="solid" x="70" y="150" width="220" height="10" fill="url(#hatch)"/>
          <line class="wall" x1="75.5" y1="50" x2="75.5" y2="150"/><line class="wall" x1="284.5" y1="50" x2="284.5" y2="150"/>
          <line class="bed" x1="52" y1="161.5" x2="326" y2="161.5"/>
          <text x="326" y="177" text-anchor="end">plateau</text>
          <text x="180" y="177" text-anchor="middle" class="small-note">hachures : couches pleines</text>
          <path class="dim" data-h="39.6" d="M70 45h220M70 41v8M290 41v8"/><text data-h="39.6" x="64" y="49" text-anchor="end">tout en haut</text>
          <path class="dim" data-h="37" d="M70 62h220M70 58v8M290 58v8"/><text data-h="37" x="64" y="66" text-anchor="end">37 mm</text>
          <path class="dim" data-h="20" d="M70 100h220M70 96v8M290 96v8"/><text data-h="20" x="64" y="104" text-anchor="end">20 mm</text>
          <path class="dim" data-h="3" d="M70 138h220M70 134v8M290 134v8"/><text data-h="3" x="64" y="142" text-anchor="end">3 mm</text>
          <path class="dim" data-h="0.4" d="M70 155h220M70 151v8M290 151v8"/><text data-h="0.4" x="64" y="159" text-anchor="end">tout en bas</text>
          <path class="dim" data-z="1" d="M308 40v120M303 40h10M303 160h10"/><text data-z="1" x="316" y="104">40</text>
          <text class="t" x="6" y="212">Vue de dessus</text>
          <circle class="ring" data-c="ext" cx="180" cy="295" r="70"/>
          <circle class="ring" data-c="int" cx="180" cy="295" r="66.5"/>
          <path class="dim" data-s="X" d="M110 295h140M110 291v8M250 291v8"/><text data-s="X" x="256" y="290">X</text>
          <path class="dim" data-s="Y" d="M180 225v140M176 225h8M176 365h8"/><text data-s="Y" x="186" y="238">Y</text>
          <rect class="mark" x="248" y="303" width="5" height="11" rx="1"/><text x="257" y="313">trait X</text>
          <rect class="mark" x="163" y="363" width="11" height="5" rx="1"/><text x="109" y="370">trait Y</text>
          <text x="180" y="390" text-anchor="middle">avant de l'imprimante</text>
          <path d="M175 394l5 6 5-6" fill="none" stroke="currentColor" stroke-width="1.3" class="dim"/>
        </svg>
        <figcaption class="caption" id="caption"><b>Clique dans une case</b>Le dessin montre où poser le pied à coulisse.</figcaption>
      </figure>
      <ul class="howto">
        <li>Attends au moins 1 heure après l'impression, pièce décollée.</li>
        <li>Mesure sur les traits au feutre, en évitant la couture.</li>
        <li>Jusqu'à 3 lectures par cote : le plugin fait la moyenne.</li>
      </ul>
    </div>
    <form id="test-form" novalidate>
      <p class="info" id="groupe-info"></p>
      <div class="temp">
        <label for="temp">Température de la pièce quand tu mesures</label>
        <span><input class="n" type="text" id="temp" inputmode="decimal" autocomplete="off" placeholder="ex. 18,5"> °C</span>
        <p class="help">Celle de ton atelier si la pièce y est depuis 1 heure. 1 °C d'erreur fausse la mesure d'environ 2 % du retrait.</p>
      </div>
      <table>
        <thead><tr><th scope="col">Cote</th><th scope="col">Voulue</th><th scope="col">Lecture 1</th><th scope="col">Lecture 2</th><th scope="col">Lecture 3</th><th scope="col">Écart</th></tr></thead>
        <tbody id="cotes-body"></tbody>
      </table>
      <div class="actions">
        <button class="btn primary" type="submit" id="save-test">Enregistrer et apprendre</button>
        <span class="small muted" id="test-hint"></span>
      </div>
      <div class="note" id="tour-lock" hidden><span class="lock-text"></span><button class="btn" type="button" data-force="1">Enregistrer quand même</button></div>
    </form>
  </div>
  </details>
</section>

<section class="panel" aria-labelledby="learn-title">
  <div class="panel-head">
    <div><p class="kicker">Apprentissage</p><h2 id="learn-title">Ce que le plugin a appris</h2></div>
    <label class="pick" id="filament-pick">Filament<select id="filament"></select></label>
  </div>
  <p id="learn-intro" class="muted"></p>
  <div class="tiles" id="tiles"></div>
  <p class="help cv-help" id="cv-help" hidden><b>L'« Erreur vérifiée » doit baisser avec le temps</b>, à mesure que tu ajoutes de bonnes mesures. Elle peut remonter un peu quand tu mesures une forme nouvelle, puis elle redescend. Elle ne tombe jamais à zéro : une petite part vient de la précision du pied à coulisse.</p>
  <div id="advice-box"><p class="kicker" style="margin-top:12px">Ton imprimante</p><ul class="list" id="advice"></ul></div>
  <details id="ignored-box"><summary id="ignored-sum"></summary><ul class="list" id="ignored"></ul></details>
  <details><summary>Rapport complet</summary><pre class="report" id="report"></pre></details>
</section>

<section class="panel" aria-labelledby="own-title">
  <div class="panel-head">
    <div><p class="kicker">Tes pièces</p><h2 id="own-title">Tes propres pièces</h2>
    <p class="lead">Mesure aussi tes vraies pièces, de préférence de plus de 50 mm : chaque cote aide le plugin, surtout pour les formes différentes de la pièce test. <b>Mêmes règles que pour la pièce test : pièce refroidie depuis au moins 1 heure, mesures prises sans te presser.</b></p>
    <p class="lead">Plusieurs copies identiques sur le plateau : un seul plan, mesure l'une d'elles. Une pièce trop compliquée pour le pied à coulisse (forme organique, tout en angles) n'a pas de plan : pas grave, elle est quand même corrigée, et tu mesureras une autre pièce une autre fois. <b>Pas besoin de mesurer chaque impression</b> : une pièce bien mesurée de temps en temps suffit.</p></div>
  </div>
  <div id="plan-zone" class="plan-box" data-box="plan">
    <div class="plan-pick pl-pick" id="plan-pick">
      <label class="pick">Plan de mesure de l'impression<select id="p-export" class="pl-export"></select></label>
      <label class="pick pl-piece-pick" id="p-piece-pick">Pièce<select id="p-piece" class="pl-piece"></select></label>
      <span class="forget" data-forget="plan"></span>
    </div>
    <p id="plan-empty" class="empty pl-empty" hidden>À chaque export, le plugin prépare pour chacune de tes pièces un plan de mesure : jusqu'à 8 cotes choisies pour ce qu'elles lui apprendront, avec un dessin en coupe. Exporte une de tes pièces avec le plugin actif pour voir le sien ici.</p>
    <div id="plan-body" class="plan-grid pl-body" hidden>
      <figure class="figure plan-fig">
        <svg id="plan-svg" class="pl-svg" viewBox="0 0 660 330" role="img" aria-label="Plan de mesure : vue de face de la pièce reconstruite couche par couche avec les hauteurs des coupes, et coupes vues de dessus avec les cotes à mesurer"></svg>
        <figcaption class="caption pl-caption" id="plan-caption"><b>Clique dans une case</b>Le dessin montre la coupe et la cote à mesurer.</figcaption>
      </figure>
      <form id="plan-form" class="pl-form" novalidate>
        <p class="info pl-info" id="plan-info"></p>
        <div class="temp">
          <label for="p-temp">Température de la pièce quand tu mesures</label>
          <span><input class="n pl-temp" type="text" id="p-temp" inputmode="decimal" autocomplete="off" placeholder="ex. 18,5"> °C</span>
        </div>
        <table>
          <thead><tr><th scope="col">Cote</th><th scope="col">Voulue (mm)</th><th scope="col">Lecture 1</th><th scope="col">Lecture 2</th><th scope="col">Lecture 3</th><th scope="col">Écart</th></tr></thead>
          <tbody id="plan-rows" class="pl-rows"></tbody>
        </table>
        <div class="actions">
          <button class="btn primary pl-save" type="submit" id="save-plan">Enregistrer et apprendre</button>
          <span class="small muted pl-hint" id="plan-hint"></span>
        </div>
        <div class="note pl-lock" id="plan-lock" hidden><span class="lock-text"></span><button class="btn" type="button" data-force="1">Enregistrer quand même</button></div>
      </form>
    </div>
  </div>
  <h3 class="sub">Autre cote, mesurée où tu veux</h3>
  <form id="own-form" class="own-grid" novalidate>
    <label class="wide">Impression<select id="o-export"></select></label>
    <label class="wide">Pièce (nom de l'objet dans Orca)<input type="text" id="o-piece" list="o-objets" autocomplete="off"><datalist id="o-objets"></datalist></label>
    <div class="full own-grid" id="o-noexport" hidden>
      <label>Date d'impression<input type="date" id="o-date"></label>
      <label>Matière<select id="o-matiere"></select></label>
      <label class="wide">Filament (nom du profil dans Orca, facultatif)<input type="text" id="o-filament" autocomplete="off"></label>
    </div>
    <label>Sens<select id="o-sens"><option value="X">X (gauche-droite)</option><option value="Y">Y (avant-arrière)</option><option value="D">Autre direction, diamètre</option><option value="Z">Hauteur totale</option></select></label>
    <label>Cote<select id="o-cote"><option value="ext">Extérieure</option><option value="int">Trou (intérieure)</option></select></label>
    <label>Forme mesurée<select id="o-rond"><option value="">Faces droites</option><option value="1">Rond (diamètre)</option></select></label>
    <label>Hauteur de la mesure (mm)<input type="text" class="n" id="o-hauteur" inputmode="decimal" autocomplete="off" placeholder="au-dessus du plateau"></label>
    <label>Cote voulue (mm)<input type="text" class="n" id="o-voulue" inputmode="decimal" autocomplete="off" placeholder="du modèle 3D"></label>
    <div class="wide"><label for="o-r1">Lectures du pied à coulisse (mm)</label><div class="reads"><input type="text" id="o-r1" class="o-read" inputmode="decimal" autocomplete="off" aria-label="Lecture 1"><input type="text" class="o-read" inputmode="decimal" autocomplete="off" aria-label="Lecture 2"><input type="text" class="o-read" inputmode="decimal" autocomplete="off" aria-label="Lecture 3"></div></div>
    <label>Température (°C)<input type="text" class="n" id="o-temp" inputmode="decimal" autocomplete="off"></label>
    <label>Remarque<input type="text" id="o-remarque" autocomplete="off"></label>
    <div class="full actions" style="margin-top:4px"><button class="btn primary" type="submit" id="add-own">Ajouter la mesure</button><span class="small muted" id="own-dev"></span></div>
  </form>
  <div class="note" id="own-lock" hidden><span class="lock-text"></span><button class="btn" type="button" data-force="1">Enregistrer quand même</button></div>
  <div class="own-list">
    <p id="own-empty" class="muted small">Aucune mesure de tes pièces pour l'instant.</p>
    <table id="own-table" hidden>
      <thead><tr><th scope="col">Imprimée</th><th scope="col">Pièce</th><th scope="col">Mesure</th><th scope="col">Voulue</th><th scope="col">Moyenne</th><th scope="col">Écart</th><th scope="col">Prise en compte</th><th scope="col"><span hidden>Supprimer</span></th></tr></thead>
      <tbody id="own-body"></tbody>
    </table>
  </div>
</section>
<section class="panel reset" aria-labelledby="reset-title">
  <h3 id="reset-title">Repartir de zéro</h3>
  <p>Après un gros changement sur ton imprimante (plateau, buse, autre machine), tes anciennes mesures décrivent une imprimante qui n'existe plus. Ce bouton efface toutes tes mesures : l'apprentissage repart de la physique seule. L'ancien fichier est gardé à côté, sous un nom daté, au cas où. Tes impressions et leurs plans de mesure restent dans les listes.</p>
  <div id="reset-zone"></div>
  <div class="note" id="reset-lock" hidden><span class="lock-text"></span><button class="btn" type="button" data-force="1">Enregistrer quand même</button></div>
</section>
<footer id="footer"></footer>
</div>
<div id="view-guide" role="tabpanel" aria-labelledby="tab-guide" hidden>
<section class="panel guide">
<p class="kicker">Guide</p><h2>Comment mesurer et taper tes mesures</h2>
__GUIDE__
</section>
</div>
</div>
<script>
(function(){
"use strict";
var $=function(s,r){return (r||document).querySelector(s);};
var $$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s));};
/* volets : Mesures / Guide des mesures */
function showView(name){["mesures","guide"].forEach(function(v){var on=v===name;$("#view-"+v).hidden=!on;$("#tab-"+v).setAttribute("aria-selected",on?"true":"false");});$("#refresh").hidden=name!=="mesures";window.scrollTo(0,0);}
$("#tab-mesures").addEventListener("click",function(){showView("mesures");});
$("#tab-guide").addEventListener("click",function(){showView("guide");});
$$(".g-toc a").forEach(function(a){a.addEventListener("click",function(e){e.preventDefault();var t=document.getElementById(a.getAttribute("href").slice(1));if(t)t.scrollIntoView({behavior:"smooth",block:"start"});});});
var S={etat:null,groupe:null,filament:null,drafts:{},busy:false,req:0,linked:false,last:null,confirm:null,planExport:null,planPiece:null,planDrafts:{},planFocus:null,forget:null,reset:false};

function esc(v){return String(v==null?"":v).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];});}
function num(v){var s=String(v==null?"":v).trim().replace(/[\s  ]/g,"").replace(",",".");if(!s)return null;if(!/^\+?(\d+\.?\d*|\.\d+)$/.test(s))return NaN;return parseFloat(s);}
function fmt(v,d){if(v==null||!isFinite(v))return "—";var t=Math.abs(v).toFixed(d==null?2:d).replace(".",",");return (v<0&&Number(t.replace(",","."))!==0?"−":"")+t;}
function sfmt(v,d){if(v==null||!isFinite(v))return "—";var t=fmt(v,d);return (v>0&&t.replace(/[0,]/g,"")!==""?"+":"")+t;}
function setStatus(t,k){var el=$("#status");el.textContent=t||"";el.className="status"+(k?" "+k:"");}
function cote(k){return S.etat.cotes.filter(function(c){return c.cle===k;})[0];}
function group(){return (S.etat&&S.etat.pieces_test||[]).filter(function(g){return g.id_export===S.groupe;})[0];}
function plural(n,one,many){return n+" "+(n>1?many:one);}

/* ---------- liaison avec Orca ---------- */
var PAGE_LANG="__LANG__";
function send(o){if(S.dead)return false;o.req=++S.req;o.pl=PAGE_LANG;if(o.vue===undefined)o.vue=S.filament;try{window.orca.postMessage(o);return true;}catch(e){setStatus("Pas de liaison avec Orca : "+e,"warn");S.busy=false;setBusy(false);return false;}}
function refresh(){send({action:"etat"});}
function poll(){if(S.dead||!S.linked||S.busy||document.visibilityState==="hidden")return;send({action:"signature"});}
function connect(){var n=0;var t=setInterval(function(){var o=window.orca;if(o&&typeof o.postMessage==="function"&&typeof o.onMessage==="function"){clearInterval(t);S.linked=true;o.onMessage(receive);refresh();setInterval(poll,4000);window.addEventListener("focus",poll);document.addEventListener("visibilitychange",function(){if(document.visibilityState==="visible")poll();});}else if(++n===40){setStatus("En attente d'Orca… Cette page fonctionne dans l'onglet « IsoForma Mesures » d'Orca.","warn");}},100);}
function receive(m){
  if(typeof m==="string"){try{m=JSON.parse(m);}catch(e){return;}}
  if(!m||typeof m!=="object"||S.dead)return;
  if(m.type==="page"&&m.html){swapPage(m.html);return;}
  if(m.type==="signature"){if(S.etat&&m.signature!==S.etat.signature&&!S.busy)refresh();return;}
  S.busy=false;setBusy(false);
  if(m.type==="etat"){apply(m.etat,m.ok?m.action:null);if(m.message)setStatus(m.message,"ok");else if(m.action==="etat"&&/^Pas de liaison|^En attente/.test($("#status").textContent))setStatus("");return;}
  if(m.type==="verrou"){showLock(m.action,m.message);return;}
  if(m.type==="erreur"){setStatus(m.message,"warn");return;}
  if(m.type==="info"){setStatus(m.message,m.ok?"ok":"warn");if(m.verifier)setTimeout(function(){send({action:"verifier_piece",avant:m.avant,encore:!!m.encore});},2500);return;}
}
/* la page n'est pas dans la bonne langue : le plugin renvoie la page entiere, on la remplace */
function swapPage(html){S.dead=true;try{document.open();document.write(html);document.close();}catch(e){S.dead=false;}}
function setBusy(b){["#save-test","#add-own"].forEach(function(s){var el=$(s);if(el)el.disabled=b||(s==="#save-test"&&!testValid());});BOXES.forEach(function(B){B.q(".pl-save").disabled=b||!planValid(B);});}
function showLock(action,text){var q=S.last&&S.last.quoi;var box=action==="repartir_de_zero"?$("#reset-lock"):((action==="enregistrer_test"||(action==="oublier"&&q==="tour"))?$("#tour-lock"):((action==="enregistrer_plan"||(action==="oublier"&&(q==="test"||q==="plan")))?((action==="oublier"?q:S.lastBox)==="test"?TEST:OWN).q(".pl-lock"):$("#own-lock")));$(".lock-text",box).textContent=text;box.hidden=false;setStatus("Pas enregistré : mesures.csv est ouvert dans LibreOffice Calc.","warn");}
function hideLocks(){$("#tour-lock").hidden=true;$("#own-lock").hidden=true;$$(".pl-lock").forEach(function(e){e.hidden=true;});$("#reset-lock").hidden=true;}
function write(payload){S.last=payload;S.busy=true;setBusy(true);hideLocks();setStatus("Enregistrement et apprentissage…","");send(payload);}
$$("[data-force]").forEach(function(b){b.addEventListener("click",function(){if(!S.last)return;var p=S.last;delete p.req;p.force=true;write(p);});});

/* ---------- etat recu ---------- */
function apply(st,wrote){
  if(wrote==="enregistrer_test"&&S.last)delete S.drafts[S.last.id_export];
  if(wrote==="enregistrer_plan"&&S.last)delete S.planDrafts[S.last.id_export+"|"+S.last.piece];
  S.etat=st;S.filament=st.filament;
  if($("#lang")&&st.langue_choix)$("#lang").value=st.langue_choix;
  if($("#lang")&&st.langue_auto){var o=$("#lang").options[0];o.textContent=st.langue_auto;o.title=(st.langue_orca&&st.langue_orca[2])||"";var w=$("#lang-why");if(w){w.textContent=st.langue_info?st.langue_info+" || page: "+(navigator.languages||[navigator.language]).join(",")+" html="+(document.documentElement.getAttribute("data-orca-lang")||"-"):"";w.hidden=!st.langue_info;}}
  $("#lock").hidden=!st.verrou;
  if(wrote==="oublier"||wrote==="repartir_de_zero"){S.forget=null;S.reset=false;}
  $("#piece-folder").textContent=st.dossier;$("#empty-folder").textContent=st.dossier;
  renderGroups();renderTest();renderLearn();BOXES.forEach(renderPlan);renderOwn(wrote);renderForget();renderReset();
  $("#footer").innerHTML="Tes mesures sont rangées dans <b>mesures.csv</b> : <code>"+esc(st.fichier)+"</code>. Tu peux toujours l'ouvrir dans LibreOffice Calc (séparateur point-virgule).";
  if(wrote)hideLocks();
  setBusy(false);
  if(wrote==="enregistrer_plan")markSent((S.lastBox==="test"?TEST:OWN).q(".pl-save"));
  else if(wrote==="enregistrer_test")markSent($("#save-test"));
  else if(wrote==="ajouter_piece")markSent($("#add-own"));
}
/* version 0.17.7 : le bouton passe au vert une fois les mesures enregistrees et apprises, jusqu'a la
   prochaine saisie dans ce formulaire ou le choix d'une autre impression */
function markSent(btn){if(!btn)return;if(!btn.dataset.label)btn.dataset.label=btn.textContent;btn.classList.add("sent");btn.textContent="✓ Envoyé à la simulation";}
function clearSent(btn){if(btn&&btn.classList.contains("sent")){btn.classList.remove("sent");btn.textContent=btn.dataset.label;}}
document.addEventListener("input",function(e){var f=e.target.closest&&e.target.closest("form");if(f)$$(".btn.sent",f).forEach(clearSent);});
document.addEventListener("change",function(e){if(e.target.tagName==="SELECT")$$(".btn.sent").forEach(clearSent);});

/* ---------- piece test ---------- */
function groupLabel(g){var n=g.n_mesurees,t=S.etat.cotes.length;var etat=n===0?"à mesurer":(n>=t?t+" cotes mesurées":n+" cotes sur "+t);return g.date+" · "+(g.filament||g.matiere||"?")+" · "+etat+(g.dans_journal?"":" · export introuvable");}
function renderGroups(){
  var gs=S.etat.pieces_test,sel=$("#groupe");
  if(!gs.some(function(g){return g.id_export===S.groupe;}))S.groupe=gs.length?gs[0].id_export:null;
  sel.innerHTML=gs.map(function(g){return '<option value="'+esc(g.id_export)+'"'+(g.id_export===S.groupe?" selected":"")+">"+esc(groupLabel(g))+"</option>";}).join("");
  $("#groupe-pick").hidden=!gs.length;$("#tour-box").hidden=!gs.length;
}
function renderTest(){
  var st=S.etat,g=group();
  if(!g)return;
  var d=S.drafts[g.id_export];
  var info="Imprimée le "+esc(g.date)+" avec le filament <b>"+esc(g.filament||"?")+"</b>"+(g.matiere?" ("+esc(g.matiere)+")":"")+", "+(g.avec_plugin?"plugin actif.":"plugin désactivé à cet export.");
  if(!g.dans_journal)info+=' <span class="warn">Cet export n\'est plus dans le journal du plugin : ses mesures ne pourront pas servir.</span>';
  $("#groupe-info").innerHTML=info;
  $("#cotes-body").innerHTML=st.cotes.map(function(c){
    var gc=g.cotes.filter(function(x){return x.cle===c.cle;})[0]||{mesures:["","",""]};
    var vals=d?(d.vals[c.cle]||["","",""]):gc.mesures;
    var note=gc.etat==="ignoree"&&!(d&&changed(d,g,c.cle))?'<small class="warn">mise de côté : '+esc(gc.note)+"</small>":"";
    var cells=[0,1,2].map(function(i){return '<td><input class="n" type="text" inputmode="decimal" autocomplete="off" data-k="'+esc(c.cle)+'" value="'+esc(vals[i]||"")+'" aria-label="'+esc(c.libelle)+", lecture "+(i+1)+'"></td>';}).join("");
    var tr=gc.tranchee?'<small class="muted" style="display:block">Orca a tranché '+esc(fmt(gc.tranchee,2))+" mm (épaisseur des couches) : l'écart se compte depuis là</small>":"";
    return '<tr data-k="'+esc(c.cle)+'"><td class="lab">'+esc(c.libelle)+note+tr+'</td><td class="target">'+esc(c.voulue)+" mm</td>"+cells+'<td class="dev"></td></tr>';
  }).join("");
  $("#temp").value=d?d.temp:g.temp;
  $$("#cotes-body tr").forEach(updateRow);
  validateTest();
}
function changed(d,g,k){var gc=g.cotes.filter(function(x){return x.cle===k;})[0];if(!gc)return true;var a=(d.vals[k]||[]).map(function(s){return String(s).trim();}),b=gc.mesures;for(var i=0;i<3;i++){if((a[i]||"")!==(b[i]||""))return true;}return false;}
function capture(){var vals={};$$("#cotes-body tr").forEach(function(tr){vals[tr.dataset.k]=$$("input",tr).map(function(i){return i.value;});});return {temp:$("#temp").value,vals:vals};}
function updateRow(tr){
  var k=tr.dataset.k,c=cote(k),g=group(),vals=[],bad=false;
  $$("input",tr).forEach(function(i){var v=num(i.value);var inv=v!==null&&!(v>0);i.setAttribute("aria-invalid",inv?"true":"false");if(inv)bad=true;else if(v!==null)vals.push(v);});
  var h="";
  if(bad)h='<span class="warn">nombre illisible</span>';
  else if(vals.length){
    var mean=vals.reduce(function(a,b){return a+b;},0)/vals.length,gz=g&&g.cotes.filter(function(x){return x.cle===k;})[0],V=Number(gz&&gz.tranchee||c.voulue),dev=mean-V;
    var typo=Math.abs(dev)>S.etat.seuil_faute_mm,spread=vals.length>1&&(Math.max.apply(null,vals)-Math.min.apply(null,vals))>S.etat.seuil_ecart_mm;
    h='<span class="'+(typo?"warn":"")+'">'+sfmt(dev,2)+' mm</span> <span class="muted">('+sfmt(100*dev/V,2)+" %)</span>";
    if(typo)h+='<br><span class="flag">faute de frappe ?</span>';else if(spread)h+='<br><span class="flag">lectures écartées</span>';
  }
  var d=S.drafts[S.groupe],gc=g&&g.cotes.filter(function(x){return x.cle===k;})[0];
  if(gc&&gc.etat&&!(d&&changed(d,g,k))&&!bad)h+=(h?"<br>":"")+(gc.etat==="utilisee"?'<span class="flag ok">prise en compte</span>':'<span class="flag">mise de côté</span>');
  $(".dev",tr).innerHTML=h||'<span class="muted">—</span>';
}
function testValid(){if(!group())return false;if($$("#cotes-body input").some(function(i){return i.getAttribute("aria-invalid")==="true";}))return false;var t=num($("#temp").value);return t===null||(t>=0&&t<=45);}
function validateTest(){
  var t=num($("#temp").value);$("#temp").setAttribute("aria-invalid",(t!==null&&!(t>=0&&t<=45))?"true":"false");
  var n=$$("#cotes-body tr").filter(function(tr){return $$("input",tr).some(function(i){return num(i.value)>0;});}).length;
  var t=S.etat.cotes.length,hint=plural(n,"cote remplie","cotes remplies")+" sur "+t+".";
  if(n&&n<t)hint+=" Tu peux enregistrer maintenant et compléter plus tard.";
  if(n&&t===null)hint+=" Pense à la température.";
  $("#test-hint").textContent=hint;
  $("#save-test").disabled=S.busy||!testValid();
}
var CAP={X:"Mâchoires sur le trait X (côté droit) et sur le point opposé.",Y:"Mâchoires sur le trait Y (côté avant) et sur le point opposé, à l'arrière."};
function highlight(k){
  var svg=$("#drawing svg");$$(".on",svg).forEach(function(e){e.classList.remove("on");});
  $$("#cotes-body tr").forEach(function(tr){tr.classList.toggle("focus",tr.dataset.k===k);});
  if(!k){$("#caption").innerHTML="<b>Clique dans une case</b>Le dessin montre où poser le pied à coulisse.";return;}
  var p=k.split("|"),c=cote(k);
  if(p[1]==="Z"){$$("[data-z]",svg).forEach(function(e){e.classList.add("on");});}
  else{$$('[data-h="'+p[0]+'"]',svg).concat($$('[data-s="'+p[1]+'"]',svg),$$('[data-c="'+p[2]+'"]',svg)).forEach(function(e){e.classList.add("on");});}
  var tip=p[1]==="Z"?"":(p[2]==="int"?"Becs intérieurs du pied à coulisse, dans le sens "+p[1]+".":CAP[p[1]]||"");
  var conseil=c.conseil?c.conseil.charAt(0).toUpperCase()+c.conseil.slice(1)+".":"";
  $("#caption").innerHTML="<b>"+esc(c.libelle)+" : "+esc(c.voulue)+" mm voulus</b>"+esc(conseil)+(tip?" "+esc(tip):"");
}
$("#cotes-body").addEventListener("input",function(e){var tr=e.target.closest("tr");if(!tr)return;S.drafts[S.groupe]=capture();updateRow(tr);validateTest();});
$("#cotes-body").addEventListener("focusin",function(e){var tr=e.target.closest("tr");if(tr)highlight(tr.dataset.k);});
$("#cotes-body").addEventListener("keydown",function(e){if(e.key!=="Enter")return;e.preventDefault();var ins=$$("#cotes-body input"),i=ins.indexOf(e.target);if(i>=0&&i<ins.length-1){ins[i+1].focus();ins[i+1].select();}else $("#save-test").focus();});
$("#temp").addEventListener("input",function(){if(S.groupe)S.drafts[S.groupe]=capture();validateTest();});
$("#groupe").addEventListener("change",function(e){S.groupe=e.target.value;hideLocks();renderTest();highlight(null);var g=group();if(g&&g.filament&&g.filament!==S.filament&&S.etat.filaments.indexOf(g.filament)>=0){send({action:"apprendre",vue:g.filament});}});
$("#test-form").addEventListener("submit",function(e){
  e.preventDefault();if(!testValid()||S.busy)return;
  var c=capture(),vals={};Object.keys(c.vals).forEach(function(k){vals[k]=c.vals[k].map(function(s){return s.trim();});});
  write({action:"enregistrer_test",id_export:S.groupe,temp:c.temp.trim(),cotes:vals});
});

/* ---------- apprentissage ---------- */
function tile(k,v,s,cls){return '<div class="tile'+(cls?" "+cls:"")+'"><div class="k">'+esc(k)+'</div><div class="v">'+esc(v)+'</div><div class="s">'+esc(s)+"</div></div>";}
var SQUISH_TXT={attente:"pas encore compensé · il faut 2 impressions qui concordent",ecart:"2 dernières hauteurs trop différentes · pas compensé",rien:"négligeable · rien à compenser",trop:"trop pour être compensé · règle le Z offset"};
function squishTile(E){
  if(!E)return tile("Écrasement 1re couche","—","après une hauteur totale mesurée");
  var sub=E.etat==="actif"?"compensé · couches du bas montées de "+fmt(E.leve,2)+" mm":(SQUISH_TXT[E.etat]||"");
  return tile("Écrasement 1re couche",fmt(E.mm,2)+" mm",sub,E.etat==="actif"?"good":(E.etat==="trop"?"bad":""));
}
function renderLearn(){
  var st=S.etat,L=st.apprentissage,F=L.filament,sel=$("#filament");
  sel.innerHTML=st.filaments.map(function(f){return '<option value="'+esc(f)+'"'+(f===st.filament?" selected":"")+">"+esc(f)+"</option>";}).join("");
  $("#filament-pick").hidden=!st.filaments.length;
  var intro;
  if(!F)intro="Pas encore d'export avec le plugin : rien à apprendre pour l'instant.";
  else if(F.mesure)intro="<b>"+esc(F.filament)+"</b> ("+esc(F.famille)+") : "+plural(F.n_xy,"largeur","largeurs")+" et "+plural(F.n_z,"hauteur","hauteurs")+" mesurées sur "+plural(F.impressions,"impression","impressions")+". Précision de tes lectures : "+fmt(L.precision_mm,3)+" mm.";
  else if(L.n_utilisees&&F.base==="famille")intro="<b>"+esc(F.filament)+"</b> n'est pas encore mesuré : le plugin part de ce qu'ont appris les autres filaments "+esc(F.famille)+".";
  else if(L.n_utilisees&&F.base==="commun")intro="<b>"+esc(F.filament)+"</b> n'est pas encore mesuré : le plugin part de ce qu'ont appris les autres matières sur ton imprimante.";
  else intro="<b>"+esc(F.filament)+"</b> : pas encore de mesure, le plugin utilise la physique seule. Mesure la pièce test pour qu'il apprenne.";
  $("#learn-intro").innerHTML=intro;
  if(F){
    var cv=F.cv_pct!=null?tile("Erreur vérifiée",fmt(F.cv_pct,0)+" %","objectif sous "+fmt(F.objectif,0)+" % · sur "+plural(F.cv_n,"impression","impressions"),F.cv_pct<F.objectif?"good":"bad")
      :tile("Erreur vérifiée","—",F.impressions>=1?"il faut 2 impressions mesurées de ce filament":"après 2 impressions mesurées");
    $("#tiles").innerHTML=tile("Ampleur du retrait",fmt(F.k,2),"± "+fmt(F.sk,2)+" · 1 = la physique seule")
      +tile("Maintien par le plateau",fmt(F.b,2),"0 = aucun · 1 = le bas garde sa forme collée")
      +tile("Retrait en hauteur",fmt(F.kz,2),"± "+fmt(F.skz,2)+" · 1 = la physique seule")+squishTile(F.ecrasement)+cv;
    $("#report").textContent=(F.rapport||[]).join("\n");
  }else{$("#tiles").innerHTML="";$("#report").textContent="";}
  $("#cv-help").hidden=!F;
  $("#advice").innerHTML=L.conseils.length?L.conseils.map(function(a){return "<li>"+esc(a)+"</li>";}).join(""):"<li>"+(L.n_utilisees?"Rien à régler sur l'imprimante d'après tes mesures.":"Le plugin dira ici s'il voit un réglage à changer (largeur du trait, première couche).")+"</li>";
  $("#ignored-box").hidden=!L.n_ignorees;
  $("#ignored-sum").textContent=plural(L.n_ignorees,"mesure mise de côté","mesures mises de côté");
  $("#ignored").innerHTML=L.ignorees.map(function(x){return "<li>mesures.csv, ligne "+esc(x.ligne)+" : "+esc(x.note)+"</li>";}).join("");
}
$("#filament").addEventListener("change",function(e){send({action:"apprendre",vue:e.target.value});});


/* ---------- plans de mesure : la piece test (en haut, version 0.17.3) et tes pieces (plus bas) ---------- */
function plans(){return (S.etat&&S.etat.plans)||{};}
function PlanBox(root,kind){
  var B={kind:kind,root:root,exp:null,piece:null,focus:null,pre:kind+"-"};
  B.q=function(sel){return $(sel,root);};
  B.pieces=function(id){return (plans()[id]||[]).filter(function(p){return kind==="test"?!!p.test:!p.test;});};
  B.exports=function(){return S.etat.exports.filter(function(e){return B.pieces(e.id).length;});};
  B.cur=function(){return B.pieces(B.exp).filter(function(p){return p.nom===B.piece;})[0];};
  B.key=function(){return B.exp+"|"+B.piece;};
  B.cote=function(id){var pc=B.cur();return pc?pc.cotes.filter(function(c){return c.id===id;})[0]:null;};
  return B;
}
var TEST=PlanBox($('[data-box="test"]'),"test"),OWN=PlanBox($('[data-box="plan"]'),"plan"),BOXES=[TEST,OWN];
function fmtV(v){return v==null||v===""?"":(typeof v==="number"?v.toFixed(2).replace(".",","):String(v));}
function testLabel(e,pc){var cs=pc?pc.cotes:[],n=cs.filter(function(c){return c.mesures.some(function(m){return m;});}).length,t=cs.length;var etat=n===0?"à mesurer":(n>=t?t+" cotes mesurées":n+" cotes sur "+t);return e.date+" · "+(e.filament||e.matiere||"?")+" · "+etat+(e.applique?"":" · plugin désactivé");}
function testInfo(B){var e=S.etat.exports.filter(function(x){return x.id===B.exp;})[0]||{};return "Imprimée le "+esc(e.date)+" avec le filament <b>"+esc(e.filament||"?")+"</b>"+(e.matiere?" ("+esc(e.matiere)+")":"")+", "+(e.applique?"plugin actif.":"plugin désactivé à cet export.")+" Clique dans une ligne : le dessin montre où poser le pied à coulisse.";}
function renderPlanPick(B){
  var ex=B.exports();
  if(!ex.some(function(e){return e.id===B.exp;}))B.exp=ex.length?ex[0].id:null;
  B.q(".pl-export").innerHTML=ex.map(function(e){return '<option value="'+esc(e.id)+'"'+(e.id===B.exp?" selected":"")+">"+esc(B.kind==="test"?testLabel(e,B.pieces(e.id)[0]):exportLabel(e))+"</option>";}).join("");
  var ps=B.pieces(B.exp);
  if(!ps.some(function(p){return p.nom===B.piece;}))B.piece=ps.length?ps[0].nom:null;
  B.q(".pl-piece").innerHTML=ps.map(function(p){return '<option value="'+esc(p.nom)+'"'+(p.nom===B.piece?" selected":"")+">"+esc(p.nom)+"</option>";}).join("");
  B.q(".pl-pick").hidden=!ex.length;B.q(".pl-piece-pick").hidden=ps.length<2;
}
function renderPlan(B){
  renderPlanPick(B);
  var pc=B.cur();
  B.q(".pl-empty").hidden=!!pc;B.q(".pl-body").hidden=!pc;
  if(B.kind==="test")$("#test-title").textContent=pc?"Pièce test : "+pc.cotes.length+" cotes à mesurer":"Une seule pièce à imprimer";
  if(!pc)return;
  var d=S.planDrafts[B.key()];
  B.q(".pl-info").innerHTML=(B.kind==="test"?testInfo(B):"Le plugin a choisi pour <b>"+esc(pc.nom)+"</b> les "+plural(pc.cotes.length,"cote","cotes")+" qui lui apprendront le plus, d'après ce que la simulation prévoit à ces endroits précis. La cote voulue est lue dans le G-code : corrige-la si ton modèle 3D dit autre chose.")
    +(pc.copies>1?" <b>"+pc.copies+" copies identiques</b> sur le plateau : un seul plan, mesure l'une d'elles, n'importe laquelle.":"");
  B.q(".pl-rows").innerHTML=pc.cotes.map(function(c){
    var dv=d&&d.vals[c.id],vals=dv?dv.mesures:c.mesures,V=dv?dv.voulue:fmtV(c.voulue);
    var note=c.etat==="ignoree"&&!dv?'<small class="warn">mise de côté : '+esc(c.note)+"</small>":"";
    var cells=[0,1,2].map(function(i){return '<td><input class="n" type="text" inputmode="decimal" autocomplete="off" data-r="'+i+'" value="'+esc(vals[i]||"")+'" aria-label="Cote '+esc(c.id)+", lecture "+(i+1)+'"></td>';}).join("");
    return '<tr data-p="'+esc(c.id)+'"><td class="lab">'+esc(c.id)+" · "+esc(c.libelle)+'<small class="why">'+esc(c.raison)+"</small>"+note+'</td><td><input class="v" type="text" inputmode="decimal" autocomplete="off" data-v="1" value="'+esc(V)+'" aria-label="Cote '+esc(c.id)+', cote voulue"></td>'+cells+'<td class="dev"></td></tr>';
  }).join("");
  B.q(".pl-temp").value=d?d.temp:pc.temp;
  drawPlan(B,pc);
  planHighlight(B,B.focus);
  $$(".pl-rows tr",B.root).forEach(function(tr){updatePlanRow(B,tr);});
  validatePlan(B);
}
function capturePlan(B){var vals={};$$(".pl-rows tr",B.root).forEach(function(tr){vals[tr.dataset.p]={voulue:$("[data-v]",tr).value,mesures:$$("[data-r]",tr).map(function(i){return i.value;})};});return {temp:B.q(".pl-temp").value,vals:vals};}
function updatePlanRow(B,tr){
  var c=B.cote(tr.dataset.p),vals=[],bad=false,V=num($("[data-v]",tr).value);
  $("[data-v]",tr).setAttribute("aria-invalid",(V!==null&&!(V>0))||V===null?"true":"false");
  $$("[data-r]",tr).forEach(function(i){var v=num(i.value);var inv=v!==null&&!(v>0);i.setAttribute("aria-invalid",inv?"true":"false");if(inv)bad=true;else if(v!==null)vals.push(v);});
  var h="";
  if(bad)h='<span class="warn">nombre illisible</span>';
  else if(vals.length&&V>0){
    var mean=vals.reduce(function(a,b){return a+b;},0)/vals.length,dev=mean-V;
    var typo=Math.abs(dev)>S.etat.seuil_faute_mm,spread=vals.length>1&&(Math.max.apply(null,vals)-Math.min.apply(null,vals))>S.etat.seuil_ecart_mm;
    h='<span class="'+(typo?"warn":"")+'">'+sfmt(dev,2)+' mm</span> <span class="muted">('+sfmt(100*dev/V,2)+" %)</span>";
    if(typo)h+='<br><span class="flag">faute de frappe ?</span>';else if(spread)h+='<br><span class="flag">lectures écartées</span>';
  }
  if(c&&c.etat&&!S.planDrafts[B.key()]&&!bad)h+=(h?"<br>":"")+(c.etat==="utilisee"?'<span class="flag ok">prise en compte</span>':'<span class="flag">mise de côté</span>');
  $(".dev",tr).innerHTML=h||'<span class="muted">—</span>';
}
function planValid(B){
  if(!B.cur())return false;
  var ok=true;$$(".pl-rows tr",B.root).forEach(function(tr){var filled=$$("[data-r]",tr).some(function(i){return num(i.value)>0;});if($$("[data-r]",tr).some(function(i){return i.getAttribute("aria-invalid")==="true";}))ok=false;if(filled&&!(num($("[data-v]",tr).value)>0))ok=false;});
  var t=num(B.q(".pl-temp").value);return ok&&(t===null||(t>=0&&t<=45));
}
function validatePlan(B){
  var t=num(B.q(".pl-temp").value);B.q(".pl-temp").setAttribute("aria-invalid",(t!==null&&!(t>=0&&t<=45))?"true":"false");
  var rows=$$(".pl-rows tr",B.root),n=rows.filter(function(tr){return $$("[data-r]",tr).some(function(i){return num(i.value)>0;});}).length;
  var hint=plural(n,"cote remplie","cotes remplies")+" sur "+rows.length+".";
  if(n&&t===null)hint+=" Pense à la température.";
  B.q(".pl-hint").textContent=hint;
  B.q(".pl-save").disabled=S.busy||!planValid(B);
}
function planHighlight(B,id){
  B.focus=id;
  $$(".pl-svg .on",B.root).forEach(function(e){e.classList.remove("on");});
  $$(".pl-rows tr",B.root).forEach(function(tr){tr.classList.toggle("focus",tr.dataset.p===id);});
  var c=id?B.cote(id):null;
  if(!c){B.q(".pl-caption").innerHTML="<b>Clique dans une case</b>Le dessin montre la coupe et la cote à mesurer : vue de face à gauche, coupes vues de dessus à droite (l'avant de l'imprimante en bas).";return;}
  $$('.pl-svg [data-p~="'+id+'"]',B.root).forEach(function(e){e.classList.add("on");});
  B.q(".pl-caption").innerHTML="<b>Cote "+esc(c.id)+" · "+esc(c.libelle)+" : "+esc(fmtV(c.voulue))+" mm voulus</b>"+esc(c.conseil)+" "+esc(c.raison);
}
function pts(a){return a.map(function(p){return p[0].toFixed(1)+","+p[1].toFixed(1);}).join(" ");}
function arrowHead(x,y,dx,dy){var L=Math.sqrt(dx*dx+dy*dy)||1;dx/=L;dy/=L;var a=6,b=2.6;return '<path class="arrow" d="M'+x.toFixed(1)+" "+y.toFixed(1)+"L"+(x-a*dx-b*dy).toFixed(1)+" "+(y-a*dy+b*dx).toFixed(1)+"L"+(x-a*dx+b*dy).toFixed(1)+" "+(y-a*dy-b*dx).toFixed(1)+'Z"/>';}
function dimLine(x1,y1,x2,y2){return '<path class="dim" d="M'+x1.toFixed(1)+" "+y1.toFixed(1)+"L"+x2.toFixed(1)+" "+y2.toFixed(1)+'"/>'+arrowHead(x1,y1,x1-x2,y1-y2)+arrowHead(x2,y2,x2-x1,y2-y1);}
function drawPlan(box,pc){
  var v=pc.vue||[0,1,0,1,1],x0=v[0],x1=v[1],ztop=Math.max(v[4]||1,0.5),cs=pc.cotes,secs=cs.filter(function(c){return c.coupe;});
  var rows=Math.max(1,Math.ceil(secs.length/2)),H=Math.max(310,30+rows*160+16),FW=290,h="";
  var s=Math.min((FW-130)/Math.max(x1-x0,1),(H-70)/ztop),L=56+((FW-130)-s*(x1-x0))/2,B=Math.min(H-34,48+ztop*s);
  function X(x){return L+(x-x0)*s;}function Z(z){return B-z*s;}
  var sil=(pc.silhouette||[]).slice().sort(function(a,b){return a[0]-b[0];}),lf=[],rt=[];
  sil.forEach(function(r){lf.push([X(r[2]),Z(r[0])],[X(r[2]),Z(r[1])]);rt.push([X(r[3]),Z(r[0])],[X(r[3]),Z(r[1])]);});
  var poly=pts(lf.concat(rt.reverse())),bodyD="M"+poly.replace(/ /g,"L")+"Z",outline="";
  var prof=(pc.profil||[]).slice().sort(function(a,b){return a[0]-b[0];});
  if(prof.length){   /* vue de face fidele (0.16) : chaque morceau de la piece a sa colonne */
    var xr=function(A,B){var p=[];A.concat(B).forEach(function(v){p.push(v[0],v[1]);});p.sort(function(a,b){return a-b;});
      var cov=function(L,x){return L.some(function(v){return v[0]<x&&x<v[1];});},o=[];
      for(var i=0;i+1<p.length;i++){var m=(p[i]+p[i+1])/2;if(p[i+1]-p[i]>1e-6&&cov(A,m)!==cov(B,m)){if(o.length&&Math.abs(o[o.length-1][1]-p[i])<1e-6)o[o.length-1][1]=p[i+1];else o.push([p[i],p[i+1]]);}}return o;};
    bodyD="";var prev=[],ptop=null;
    prof.forEach(function(r){
      var y0=Z(r[0]),y1=Z(r[1]);
      if(ptop!==null&&Math.abs(ptop-r[0])>0.05){xr(prev,[]).forEach(function(v){outline+="M"+X(v[0]).toFixed(1)+" "+Z(ptop).toFixed(1)+"H"+X(v[1]).toFixed(1);});prev=[];}
      xr(prev,r[2]).forEach(function(v){outline+="M"+X(v[0]).toFixed(1)+" "+y0.toFixed(1)+"H"+X(v[1]).toFixed(1);});
      r[2].forEach(function(v){var a=X(v[0]).toFixed(1),b=X(v[1]).toFixed(1);bodyD+="M"+a+" "+y0.toFixed(1)+"H"+b+"V"+y1.toFixed(1)+"H"+a+"Z";outline+="M"+a+" "+y0.toFixed(1)+"V"+y1.toFixed(1)+"M"+b+" "+y0.toFixed(1)+"V"+y1.toFixed(1);});
      prev=r[2];ptop=r[1];
    });
    if(ptop!==null)xr(prev,[]).forEach(function(v){outline+="M"+X(v[0]).toFixed(1)+" "+Z(ptop).toFixed(1)+"H"+X(v[1]).toFixed(1);});
  }
  var P=box.pre;
  h+='<defs><clipPath id="'+P+'silclip"><path d="'+bodyD+'"/></clipPath>'
    +'<pattern id="'+P+'hatch2" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="5" stroke="currentColor" stroke-width="1.2" opacity=".4"/></pattern>'
    +'<pattern id="'+P+'cuthatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="var(--soft)"/><line x1="0" y1="0" x2="0" y2="6" stroke="currentColor" stroke-width="1" opacity=".45"/></pattern></defs>';
  h+='<text class="t" x="6" y="16">Vue de face (scan couche par couche)</text>';
  if(outline)h+='<path class="body" d="'+bodyD+'" style="stroke:none"/><path class="body" d="'+outline+'" style="fill:none"/>';
  else h+='<polygon class="body" points="'+poly+'"/>';
  (pc.pleines||[]).forEach(function(b){h+='<rect class="solid" clip-path="url(#'+P+'silclip)" x="'+X(x0).toFixed(1)+'" y="'+Z(b[1]).toFixed(1)+'" width="'+(s*(x1-x0)).toFixed(1)+'" height="'+Math.max(2,(b[1]-b[0])*s).toFixed(1)+'" fill="url(#'+P+'hatch2)"/>';});
  h+='<line class="bed" x1="'+(L-14).toFixed(1)+'" y1="'+(B+1.5).toFixed(1)+'" x2="'+(X(x1)+14).toFixed(1)+'" y2="'+(B+1.5).toFixed(1)+'"/>';
  h+='<text x="'+(X(x1)+14).toFixed(1)+'" y="'+(B+16).toFixed(1)+'" text-anchor="end">plateau</text>';
  if((pc.pleines||[]).length)h+='<text x="'+L.toFixed(1)+'" y="'+(B+31).toFixed(1)+'" class="small-note">hachures : couches pleines</text>';
  var lines=[];
  cs.forEach(function(c){if(c.sens==="Z")return;var g=lines.filter(function(l){return Math.abs(l.z-c.z)<1;})[0];if(g)g.ids.push(c.id);else lines.push({z:c.z,ids:[c.id]});});
  lines.sort(function(a,b){return a.z-b.z;});var ly=Infinity;   /* lettres ecartees quand des traits sont proches (0.17) */
  lines.forEach(function(l){l.ly=Math.min(Z(l.z),ly-12);ly=l.ly;});
  lines.forEach(function(l){
    var y=Z(l.z),t=l.ids.join(" "),lab=esc(l.ids.join(",")),yl=l.ly;
    h+='<g data-p="'+esc(t)+'"><path class="cl" d="M'+(L-12).toFixed(1)+" "+y.toFixed(1)+"H"+(X(x1)+12).toFixed(1)+'"/>'
      +(Math.abs(yl-y)>0.5?'<path class="cl" d="M'+(L-12).toFixed(1)+" "+y.toFixed(1)+"L"+(L-18).toFixed(1)+" "+yl.toFixed(1)+"M"+(X(x1)+12).toFixed(1)+" "+y.toFixed(1)+"L"+(X(x1)+18).toFixed(1)+" "+yl.toFixed(1)+'"/>':"")
      +'<text class="lab" x="'+(L-22).toFixed(1)+'" y="'+(yl+4).toFixed(1)+'" text-anchor="end">'+lab+'</text><text class="lab" x="'+(X(x1)+22).toFixed(1)+'" y="'+(yl+4).toFixed(1)+'">'+lab+"</text></g>";
  });
  cs.forEach(function(c){
    if(c.sens==="Z"){var xd=X(x1)+48;h+='<g data-p="'+esc(c.id)+'">'+dimLine(xd,Z(0),xd,Z(ztop))+'<path class="dim" d="M'+(X(x1)+3).toFixed(1)+" "+Z(ztop).toFixed(1)+"H"+(xd+5).toFixed(1)+'"/><text class="lab" x="'+(xd+6).toFixed(1)+'" y="'+((Z(0)+Z(ztop))/2+4).toFixed(1)+'">'+esc(c.id)+"</text></g>";return;}
  });
  secs.forEach(function(c,i){
    var cx=FW+14+(i%2)*178,cy=26+Math.floor(i/2)*160,cw=170,ch=150,all=[];
    c.coupe.ext.forEach(function(l){all=all.concat(l);});
    if(!all.length)return;
    var bx0=Math.min.apply(null,all.map(function(p){return p[0];})),bx1=Math.max.apply(null,all.map(function(p){return p[0];}));
    var by0=Math.min.apply(null,all.map(function(p){return p[1];})),by1=Math.max.apply(null,all.map(function(p){return p[1];}));
    var detail=false;   /* 0.16 : toujours la coupe entiere, pour qu'on reconnaisse la piece */
    var aw=cw-46,ah=ch-58,ss=Math.min(aw/Math.max(bx1-bx0,1),ah/Math.max(by1-by0,1));
    var ox=cx+12+(aw-ss*(bx1-bx0))/2,oy=cy+26+(ah-ss*(by1-by0))/2;
    function SX(x){return ox+(x-bx0)*ss;}function SY(y){return oy+(by1-y)*ss;}
    var d="";c.coupe.ext.concat(c.coupe.int).forEach(function(l){d+="M"+l.map(function(p){return SX(p[0]).toFixed(1)+" "+SY(p[1]).toFixed(1);}).join("L")+"Z";});
    var where=c.ou||(c.bord?"tout en "+c.bord:fmt(c.z,1)+" mm");
    var cid=P+"cell"+i;
    h+='<clipPath id="'+cid+'"><rect x="'+(cx+4)+'" y="'+(cy+22)+'" width="'+(cw-8)+'" height="'+(ch-30)+'"/></clipPath>';
    h+='<g data-p="'+esc(c.id)+'"><rect class="frame" x="'+cx+'" y="'+cy+'" width="'+cw+'" height="'+ch+'" rx="8"/><text class="t" x="'+(cx+8)+'" y="'+(cy+16)+'">'+(detail?"Détail ":"Coupe ")+esc(c.id)+"-"+esc(c.id)+" · "+esc(where)+'</text><path class="cut" style="fill:url(#'+P+'cuthatch)" clip-path="url(#'+cid+')" d="'+d+'"/>';
    var p1=c.contacts[0],p2=c.contacts[1],lab=fmtV(c.voulue);
    if(c.cote==="int"){
      var rr=Math.hypot(SX(p2[0])-SX(p1[0]),SY(p2[1])-SY(p1[1]))/2;
      if(rr<14){   /* petit trou : un cercle autour pour le reperer */
        h+='<circle class="dim" cx="'+((SX(p1[0])+SX(p2[0]))/2).toFixed(1)+'" cy="'+((SY(p1[1])+SY(p2[1]))/2).toFixed(1)+'" r="'+(rr+7).toFixed(1)+'" style="fill:none;stroke-width:2"/>';
      }
      h+=dimLine(SX(p1[0]),SY(p1[1]),SX(p2[0]),SY(p2[1]));
      h+='<text x="'+((SX(p1[0])+SX(p2[0]))/2).toFixed(1)+'" y="'+(Math.min(SY(p1[1]),SY(p2[1]))-5).toFixed(1)+'" text-anchor="middle" class="val">'+esc(lab)+"</text>";
    }else if(c.sens==="X"){
      var yd=SY(by0)+12;
      h+='<path class="dim" d="M'+SX(p1[0]).toFixed(1)+" "+SY(p1[1]).toFixed(1)+"V"+(yd+4).toFixed(1)+"M"+SX(p2[0]).toFixed(1)+" "+SY(p2[1]).toFixed(1)+"V"+(yd+4).toFixed(1)+'" stroke-dasharray="2 2"/>'+dimLine(SX(p1[0]),yd,SX(p2[0]),yd);
      h+='<text x="'+((SX(p1[0])+SX(p2[0]))/2).toFixed(1)+'" y="'+(yd+14).toFixed(1)+'" text-anchor="middle" class="val">'+esc(lab)+"</text>";
    }else{
      var xd=SX(bx1)+12;
      h+='<path class="dim" d="M'+SX(p1[0]).toFixed(1)+" "+SY(p1[1]).toFixed(1)+"H"+(xd+4).toFixed(1)+"M"+SX(p2[0]).toFixed(1)+" "+SY(p2[1]).toFixed(1)+"H"+(xd+4).toFixed(1)+'" stroke-dasharray="2 2"/>'+dimLine(xd,SY(p1[1]),xd,SY(p2[1]));
      h+='<text x="'+(xd+3).toFixed(1)+'" y="'+(cy+ch-8)+'" text-anchor="end" class="val">'+esc(lab)+"</text>";
    }
    h+='<text x="'+(cx+cw-8)+'" y="'+(cy+ch-8)+'" text-anchor="end" class="small-note">'+(c.cote==="int"?"trou":"")+"</text></g>";
  });
  if(secs.length)h+='<text x="'+(FW+14)+'" y="'+(H-8)+'" class="small-note">Coupes vues de dessus · avant de l\'imprimante en bas</text>';
  var svg=box.q(".pl-svg");svg.setAttribute("viewBox","0 0 660 "+H);svg.innerHTML=h;
}
function wirePlan(B){
  B.q(".pl-export").addEventListener("change",function(e){B.exp=e.target.value;B.piece=null;B.focus=null;S.forget=null;hideLocks();renderPlan(B);renderForget();
    if(B.kind==="test"){var x=S.etat.exports.filter(function(v){return v.id===B.exp;})[0];if(x&&x.filament&&x.filament!==S.filament&&S.etat.filaments.indexOf(x.filament)>=0)send({action:"apprendre",vue:x.filament});}});
  B.q(".pl-piece").addEventListener("change",function(e){B.piece=e.target.value;B.focus=null;hideLocks();renderPlan(B);});
  var rows=B.q(".pl-rows");
  rows.addEventListener("input",function(e){var tr=e.target.closest("tr");if(!tr)return;S.planDrafts[B.key()]=capturePlan(B);updatePlanRow(B,tr);validatePlan(B);});
  rows.addEventListener("focusin",function(e){var tr=e.target.closest("tr");if(tr)planHighlight(B,tr.dataset.p);});
  rows.addEventListener("keydown",function(e){if(e.key!=="Enter")return;e.preventDefault();var ins=$$("input",rows),i=ins.indexOf(e.target);if(i>=0&&i<ins.length-1){ins[i+1].focus();ins[i+1].select();}else B.q(".pl-save").focus();});
  B.q(".pl-svg").addEventListener("click",function(e){var g=e.target.closest("[data-p]");if(!g)return;var tr=$('tr[data-p="'+g.dataset.p+'"]',rows);if(tr){var i=$("[data-r]",tr);if(i)i.focus();}});
  B.q(".pl-temp").addEventListener("input",function(){if(B.cur())S.planDrafts[B.key()]=capturePlan(B);validatePlan(B);});
  B.q(".pl-form").addEventListener("submit",function(e){
    e.preventDefault();if(!planValid(B)||S.busy)return;
    var c=capturePlan(B),cotes={};Object.keys(c.vals).forEach(function(k){cotes[k]={voulue:c.vals[k].voulue.trim(),mesures:c.vals[k].mesures.map(function(s){return s.trim();})};});
    S.lastBox=B.kind;
    write({action:"enregistrer_plan",id_export:B.exp,piece:B.piece,temp:c.temp.trim(),cotes:cotes});
  });
}
BOXES.forEach(wirePlan);

/* ---------- tes pieces ---------- */
function isTestName(o){return String(o).toLowerCase().indexOf("orca_thermal_tour")>=0;}
function exportLabel(e){var objs=e.objets.filter(function(o){return !isTestName(o);}).map(function(o){return o.replace(/\.(stl|3mf|step|obj)$/i,"");});var shown=objs.slice(0,3).join(", ")+(objs.length>3?"…":"");return e.date+" · "+(e.filament||e.matiere)+(shown?" · "+shown:"")+(e.applique?"":" · plugin désactivé");}
function renderOwn(wrote){
  var st=S.etat,sel=$("#o-export"),prev=sel.value,first=!sel.options.length;
  var ex=st.exports.filter(function(e){return !e.objets.length||e.objets.some(function(o){return !isTestName(o);});});
  sel.innerHTML=ex.map(function(e){return '<option value="'+esc(e.id)+'">'+esc(exportLabel(e))+"</option>";}).join("")+'<option value="">Imprimée sans le plugin, ou absente de la liste</option>';
  if(!first&&$$("option",sel).some(function(o){return o.value===prev;}))sel.value=prev;
  var mat=$("#o-matiere");if(!mat.options.length)mat.innerHTML=st.matieres.map(function(m){return "<option>"+esc(m)+"</option>";}).join("");
  exportChanged();
  var rows=st.mes_pieces;S.own={};rows.forEach(function(r){S.own[r.ligne]=r;});
  $("#own-empty").hidden=rows.length>0;$("#own-table").hidden=!rows.length;
  $("#own-body").innerHTML=rows.map(ownRow).join("");
  if(wrote==="ajouter_piece"){$$(".o-read").forEach(function(i){i.value="";});$("#own-dev").textContent="";$("#o-r1").focus();}
}
function where(r){if(r.plan)return "plan, cote "+r.plan+" : "+whereRaw(r);return whereRaw(r);}
function whereRaw(r){if(r.sens==="Z")return "hauteur totale";var s={X:"X",Y:"Y",D:"autre direction"}[r.sens]||"?";return (r.hauteur?"à "+r.hauteur+" mm, ":"")+s+", "+(r.cote==="int"?"trou":"extérieur");}
function ownRow(r){
  var st=r.etat==="utilisee"?'<span class="used">oui</span>':(r.etat==="ignoree"?'<span class="ign">mise de côté</span><small>'+esc(r.note)+"</small>":(r.etat==="incomplete"?'<span class="muted">ligne incomplète</span>':'<span class="muted">—</span>'));
  var del=S.confirm===r.ligne?'<span class="confirm">Supprimer ?<button class="btn link" type="button" data-yes="'+r.ligne+'">Oui</button><button class="btn link" type="button" data-no="1">Non</button></span>':'<button class="btn link" type="button" data-del="'+r.ligne+'" aria-label="Supprimer la mesure '+esc(r.piece)+" "+esc(where(r))+'">Supprimer</button>';
  return "<tr><td>"+esc(r.date)+"</td><td>"+esc(r.piece)+(r.remarque?'<small class="muted" style="display:block">'+esc(r.remarque)+"</small>":"")+"</td><td>"+esc(where(r))+'</td><td class="num">'+(r.voulue!=null?fmt(r.voulue,2):"—")+'</td><td class="num">'+(r.moyenne!=null?fmt(r.moyenne,3):"—")+'</td><td class="num">'+(r.ecart!=null?sfmt(r.ecart,2):"—")+'</td><td class="st">'+st+"</td><td>"+del+"</td></tr>";
}
$("#own-body").addEventListener("click",function(e){
  var b=e.target.closest("button");if(!b)return;
  if(b.dataset.del!==undefined){S.confirm=Number(b.dataset.del);$("#own-body").innerHTML=S.etat.mes_pieces.map(ownRow).join("");var y=$("[data-yes]");if(y)y.focus();}
  else if(b.dataset.no!==undefined){S.confirm=null;$("#own-body").innerHTML=S.etat.mes_pieces.map(ownRow).join("");}
  else if(b.dataset.yes!==undefined){var r=S.own[Number(b.dataset.yes)];S.confirm=null;if(r)write({action:"supprimer",ligne:r.ligne,texte:r.texte});}
});
function exportChanged(){
  var id=$("#o-export").value,e=S.etat.exports.filter(function(x){return x.id===id;})[0];
  $("#o-noexport").hidden=!!id;
  var objs=e?e.objets.filter(function(o){return !isTestName(o);}):[];
  $("#o-objets").innerHTML=objs.map(function(o){return '<option value="'+esc(o)+'">';}).join("");
  if(objs.length===1&&!$("#o-piece").value)$("#o-piece").value=objs[0];
  if(!id&&!$("#o-date").value)$("#o-date").value=new Date().toISOString().slice(0,10);
}
$("#o-export").addEventListener("change",exportChanged);
function sensChanged(){var z=$("#o-sens").value==="Z";$("#o-hauteur").disabled=z;$("#o-cote").disabled=z;if(z){$("#o-hauteur").value="";$("#o-cote").value="ext";}}
$("#o-sens").addEventListener("change",sensChanged);
function ownDev(){var V=num($("#o-voulue").value),vals=$$(".o-read").map(function(i){return num(i.value);}).filter(function(v){return v>0;});
  $$(".o-read,#o-voulue,#o-hauteur,#o-temp").forEach(function(i){var v=num(i.value);i.setAttribute("aria-invalid",(v!==null&&!(v>0||(i.id==="o-temp"&&v===0)))?"true":"false");});
  if(V>0&&vals.length){var m=vals.reduce(function(a,b){return a+b;},0)/vals.length,d=m-V;$("#own-dev").innerHTML="Écart : "+sfmt(d,2)+" mm ("+sfmt(100*d/V,2)+" %)"+(Math.abs(d)>S.etat.seuil_faute_mm?' <span class="flag">faute de frappe ?</span>':"");}else $("#own-dev").textContent="";}
$("#own-form").addEventListener("input",ownDev);
$("#own-form").addEventListener("submit",function(e){
  e.preventDefault();if(S.busy)return;
  var z=$("#o-sens").value==="Z",V=num($("#o-voulue").value),H=num($("#o-hauteur").value),reads=$$(".o-read").map(function(i){return i.value.trim();});
  var miss=!$("#o-piece").value.trim()?["#o-piece","Donne le nom de la pièce."]:(!(V>0)?["#o-voulue","Donne la cote voulue, en mm."]:(!z&&!(H>0)?["#o-hauteur","Donne la hauteur de la mesure au-dessus du plateau, en mm."]:(!reads.some(function(s){return num(s)>0;})?["#o-r1","Tape au moins une lecture du pied à coulisse."]:null)));
  if(miss){setStatus(miss[1],"warn");$(miss[0]).focus();return;}
  var id=$("#o-export").value;
  write({action:"ajouter_piece",id_export:id,date:id?"":$("#o-date").value,matiere:id?"":$("#o-matiere").value,filament:id?"":$("#o-filament").value.trim(),piece:$("#o-piece").value.trim(),sens:$("#o-sens").value,cote:$("#o-cote").value,hauteur:z?"":$("#o-hauteur").value.trim(),voulue:$("#o-voulue").value.trim(),mesures:reads,temp:$("#o-temp").value.trim(),remarque:$("#o-remarque").value.trim(),rond:!!$("#o-rond").value});
});

/* ---------- retirer une impression des listes, repartir de zero ---------- */
function forgetId(kind){return kind==="tour"?S.groupe:(kind==="test"?TEST:OWN).exp;}
function renderForget(){
  $$(".forget").forEach(function(box){
    var kind=box.dataset.forget,id=forgetId(kind);
    if(!id||!S.etat){box.innerHTML="";return;}
    if(S.forget===kind+"|"+id){
      var n=(S.etat.lectures_par_export||{})[id]||0;
      var q=n?(n>1?"Retirer cette impression ? Ses "+n+" cotes déjà tapées seront effacées.":"Retirer cette impression ? Sa cote déjà tapée sera effacée."):"Retirer cette impression des listes ?";
      box.innerHTML='<span class="confirm wrap">'+q+'<button class="btn link" type="button" data-fyes="'+kind+'">Oui, retirer</button><button class="btn link" type="button" data-fno="1">Non</button></span>';
    }else box.innerHTML='<button class="btn link" type="button" data-fask="'+kind+'" title="Pour une impression annulée : elle disparaît des listes">Retirer de la liste</button>';
  });
}
function renderReset(){
  var z=$("#reset-zone");if(!z||!S.etat)return;var n=S.etat.n_lignes_mesurees||0;
  if(S.reset)z.innerHTML='<span class="confirm wrap">'+(n?(n>1?"Effacer tes "+n+" cotes mesurées et repartir de zéro ?":"Effacer ta cote mesurée et repartir de zéro ?"):"Vider mesures.csv et repartir de zéro ?")+'<button class="btn danger" type="button" data-ryes="1">Oui, tout effacer</button><button class="btn link" type="button" data-rno="1">Non</button></span>';
  else z.innerHTML='<button class="btn" type="button" data-rask="1">Repartir de zéro…</button>';
}
document.addEventListener("click",function(e){
  var b=e.target.closest("button");if(!b||!S.etat)return;var d=b.dataset;
  if(d.fask){if(S.busy)return;S.forget=d.fask+"|"+forgetId(d.fask);renderForget();var y=$("[data-fyes]");if(y)y.focus();}
  else if(d.fno){S.forget=null;renderForget();}
  else if(d.fyes){if(S.busy)return;var id=forgetId(d.fyes);S.forget=null;renderForget();if(id){delete S.drafts[id];write({action:"oublier",id_export:id,quoi:d.fyes});}}
  else if(d.rask){if(S.busy)return;S.reset=true;renderReset();var r=$("[data-rno]");if(r)r.focus();}
  else if(d.rno){S.reset=false;renderReset();}
  else if(d.ryes){if(S.busy)return;S.reset=false;renderReset();S.drafts={};S.planDrafts={};write({action:"repartir_de_zero"});}
});
$("#groupe").addEventListener("change",function(){S.forget=null;renderForget();});

$("#refresh").addEventListener("click",function(){setStatus("");refresh();});
$("#load-piece").addEventListener("click",function(){setStatus("Envoi de la pièce test à Orca…");send({action:"charger_piece"});});
$("#open-folder").addEventListener("click",function(){send({action:"ouvrir_dossier"});});
$("#lang").addEventListener("change",function(){send({action:"langue",choix:$("#lang").value});});
connect();
})();
</script>
</body></html>
'''
