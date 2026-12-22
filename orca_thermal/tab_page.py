"""Page HTML de l'onglet "IsoForma Mesures" (voir tab.py pour les messages echanges avec le plugin)."""

TAB_HTML = r'''<!doctype html>
<html lang="__LANG__"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>IsoForma Mesures</title>
<style>
:root{color-scheme:light dark;font:14px/1.45 "Segoe UI",system-ui,sans-serif;--bg:light-dark(#f0f3f3,#1e2225);--panel:light-dark(#ffffff,#292e32);--ink:light-dark(#17211f,#e9eeed);--muted:light-dark(#52605d,#a9b5b2);--line:light-dark(#d3dcda,#434b50);--soft:light-dark(#e6edeb,#353c41);--accent:light-dark(#00695c,#4db6a6);--accent-ink:light-dark(#ffffff,#08201c);--accent-soft:light-dark(#cfe7e2,#1f4641);--mark:light-dark(#bf4300,#ff9d57);--warm:light-dark(#9c4318,#ffb083);--warm-soft:light-dark(#fbe9df,#4a2f20);--ok:light-dark(#1f7a45,#7fd39b);--ok-ink:light-dark(#ffffff,#0c2415);--ok-soft:light-dark(#dff1e6,#22402e)}
html[data-orca-theme=dark],html[data-theme=dark]{color-scheme:dark}html[data-orca-theme=light],html[data-theme=light]{color-scheme:light}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink)}button,input,select{font:inherit;color:inherit}button{cursor:pointer}[hidden]{display:none!important}:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
h1{font-size:17px;margin:0;font-weight:650}h2{font-size:18px;margin:0;font-weight:650}h3{font-size:15px;margin:0;font-weight:650}p{margin:0 0 8px}.muted{color:var(--muted)}.small{font-size:12.5px}.warn{color:var(--warm)}
.top{display:flex;flex-wrap:wrap;align-items:center;gap:0 28px;padding:0 24px;background:var(--panel);border-bottom:1px solid var(--line)}
.identity{display:flex;align-items:center;gap:10px}.brand{width:26px;height:26px;color:var(--accent);flex:none}.version{font-size:12px;color:var(--muted);font-weight:400}
.views{display:flex;flex-wrap:wrap;gap:4px;flex:1 1 auto}
.view-tab{min-height:50px;padding:0 15px;border:0;border-bottom:3px solid transparent;background:none;color:var(--muted);font-weight:600}
.view-tab:hover{color:var(--ink)}.view-tab[aria-selected=true]{color:var(--accent);border-bottom-color:var(--accent)}
.head-sum{font-size:13px;color:var(--muted);padding:8px 0}.head-sum b{color:var(--ink)}
.messages{position:sticky;top:0;z-index:5;max-width:1400px;margin:0 auto;padding:0 24px}
.status{margin:10px 0 0;padding:9px 14px;border-radius:8px;background:var(--panel);border:1px solid var(--line)}.status:empty{display:none}.status.ok{background:var(--ok-soft);border-color:var(--ok)}.status.warn{background:var(--warm-soft);border-color:var(--warm);color:var(--ink)}
.note{background:var(--warm-soft);border:1px solid var(--warm);padding:10px 14px;border-radius:8px;margin:10px 0 0;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
main{max-width:1240px;margin:0 auto;padding:14px 24px 28px}main.mid{max-width:1000px}#view-mesurer{max-width:1400px}.rappel{flex:1 1 420px}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:12px}.pad{padding:16px 18px}
.bar{display:flex;flex-wrap:wrap;align-items:flex-end;gap:10px 16px;margin-bottom:10px}
label.pick{display:flex;flex-direction:column;gap:4px;font-size:13px;color:var(--muted)}label.grow{flex:1 1 280px}
input[type=text],input[type=date],select{padding:7px 9px;border:1px solid var(--line);border-radius:7px;background:var(--panel);font-variant-numeric:tabular-nums}
.bar select,.bar input[type=text]{min-height:42px;font-size:14px;color:var(--ink);width:100%}.bar input.pl-temp{width:130px}
input.n,input.v{width:72px;text-align:right}
input[aria-invalid=true]{border-color:var(--warm);background:var(--warm-soft)}
.btn{min-height:40px;padding:0 16px;border-radius:8px;font-weight:600;border:1px solid var(--line);background:var(--panel)}.btn:hover{border-color:var(--accent)}
.btn.primary{background:var(--accent);border-color:var(--accent);color:var(--accent-ink)}.btn.sent,.btn.sent:disabled{background:var(--ok);border-color:var(--ok);color:var(--ok-ink);opacity:1}.btn:disabled{opacity:.5;cursor:default}
.btn.link{border:0;background:none;color:var(--accent);padding:0 6px;min-height:32px}.btn.danger{background:var(--warm);border-color:var(--warm);color:light-dark(#fff,#2b1306)}
.seg{display:flex;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:var(--panel)}.seg button{min-height:40px;padding:0 14px;border:0;background:none;color:var(--muted);font-weight:600}.seg button[aria-pressed=true]{background:var(--accent-soft);color:var(--ink)}
.rappel{font-size:13px;margin:0;align-self:center;color:var(--muted)}.rappel b{color:var(--ink)}
.duo{display:flex;flex-wrap:wrap;gap:16px;align-items:flex-start}.duo>form{flex:999 1 580px;min-width:0;overflow:hidden}.duo>aside{flex:1 1 340px;position:sticky;top:12px}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
th{font-size:12.5px;font-weight:600;color:var(--muted);text-align:left;padding:8px 6px}td{padding:3px 6px;border-top:1px solid var(--line);vertical-align:middle}
tr.focus td{background:var(--accent-soft)}tr>:first-child{padding-left:16px}
.pl-rows tr{cursor:pointer}td.lab{line-height:1.3}td.lab b{display:inline-block;width:22px;color:var(--accent)}tr.focus td.lab b{color:var(--mark)}td.lab small{display:block;font-size:12px}
td.dev{font-weight:600;white-space:nowrap;min-width:128px;font-size:13px}td.dev .muted{font-weight:400;font-size:12px}
.pl-rows input{height:34px;background:var(--bg)}.pl-rows input.v{border-color:transparent;background:none;color:var(--muted)}.pl-rows input.v:hover,.pl-rows input.v:focus{border-color:var(--line);background:var(--bg)}
.flag{display:inline-block;font-size:11.5px;font-weight:600;padding:1px 7px;border-radius:10px;background:var(--warm-soft);color:var(--warm)}.flag.ok{background:var(--ok-soft);color:var(--ok)}
.actions{display:flex;align-items:center;gap:10px 16px;flex-wrap:wrap;padding:12px 16px;border-top:1px solid var(--line)}
.pl-info{margin:0;padding:10px 16px;border-top:1px solid var(--line);font-size:12.5px;color:var(--muted)}
.chips,.step-nav{display:none}
.step .chips{display:flex;flex-wrap:wrap;gap:6px;padding:16px 18px 0}.chips button{flex:1 1 36px;min-height:40px;border:0;border-radius:8px;background:var(--soft);font-weight:650}.chips button.done{background:var(--accent-soft)}.chips button.on{background:var(--accent);color:var(--accent-ink)}
.step thead{display:none}.step .pl-table,.step .pl-rows{display:block}.step .pl-rows tr{display:none}.step .pl-rows tr.focus{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;padding:20px 18px;cursor:default}.step .pl-rows tr.focus td{border:0;background:none;padding:0}
.step td.lab{grid-column:1/-1;font-size:24px;font-weight:650}.step td.lab b{width:auto;margin-right:12px}.step td.lab small{font-weight:400;font-size:13px;margin-top:4px}
.step td[data-l]::before{content:attr(data-l);display:block;font-size:13px;color:var(--muted);margin-bottom:6px}.step td.want,.step td.dev,.step td.del{grid-column:1/-1;font-size:16px}.step td.want{display:flex;align-items:center;gap:8px}.step td.want::before{margin:0}
.step .pl-rows input.n{width:100%;height:62px;font-size:26px;border-width:2px;border-radius:10px;padding:0 14px}.step .step-nav{display:flex;gap:10px;padding:0 18px 18px}.step .step-nav .primary{padding:0 24px}
aside h2{font-size:16px}.pl-caption{margin:4px 0 8px;color:var(--muted);font-size:13px;min-height:56px}
.plan-fig{display:block;width:100%;max-width:420px;margin:0 auto;height:auto}.plan-fig text{font:12px "Segoe UI",sans-serif;fill:var(--muted)}
.plan-fig .body{fill:var(--soft);stroke:var(--muted);stroke-width:1.3}.plan-fig .bed{stroke:var(--muted);stroke-width:3}.plan-fig .solid{stroke:none;color:var(--ink)}
.plan-fig .lev{cursor:pointer}.plan-fig .cl{stroke:var(--muted);stroke-width:1;stroke-dasharray:7 3 2 3;fill:none;opacity:.55}.plan-fig .lab{font-weight:600}
.plan-fig .on .cl{stroke:var(--mark);stroke-width:2.6;stroke-dasharray:none;opacity:1}.plan-fig .on .lab{fill:var(--mark);font-weight:700;font-size:15px}
.plan-fig .cut{fill:var(--accent-soft);stroke:var(--ink);stroke-width:1.4;fill-rule:evenodd}.plan-fig .jaw{fill:var(--mark)}
.empty ol{margin:8px 0 10px 20px;padding:0}.empty li{margin:6px 0}code{font-size:12px;word-break:break-all}
.work{display:grid;grid-template-columns:240px minmax(0,1fr);gap:16px;align-items:start}.work .duo>form{flex-basis:560px}.work .duo>aside{flex-basis:280px}.work input.n,.pl-rows input.v{width:62px}.step .pl-rows input.v{width:90px}td.del .confirm{flex-wrap:nowrap;white-space:nowrap;gap:0}.work td.dev{min-width:108px;line-height:1.25}.work td.dev .muted{display:block}
.imps{position:sticky;top:12px;max-height:calc(100vh - 24px);overflow-y:auto;padding-bottom:6px}.imps h2{font-size:12.5px;color:var(--muted);padding:12px 16px 4px}
.imp{display:block;width:100%;min-height:52px;padding:7px 14px 7px 12px;border:0;border-left:4px solid transparent;background:none;text-align:left}.imp:hover{background:var(--soft)}.imp[aria-current=true]{background:var(--accent-soft);border-left-color:var(--accent)}.imp b,.imp small{display:block;overflow-wrap:anywhere}.imp small{color:var(--muted);font-size:12.5px}
.imp-head{padding:12px 16px;margin-bottom:12px}.imp-head .row{display:flex;flex-wrap:wrap;gap:4px 14px;align-items:center}.imp-head .row p{flex:1 1 200px;margin:0}.imp-head>p{margin:8px 0 0}
#others{margin-top:16px;overflow-x:auto}#others:empty{display:none}#others h3{padding:12px 16px 4px}
.trash{display:grid;place-items:center;width:40px;height:40px;border:0;border-radius:8px;background:none;color:var(--muted)}.trash:hover{color:var(--warm);background:var(--soft)}td.del{width:44px;padding:0 4px}tr.ask td.dev{display:none}
td.st{font-size:12.5px}td.st small{display:block;color:var(--muted)}td.num{white-space:nowrap}.used{color:var(--ok)}.ign{color:var(--warm)}
.confirm{display:inline-flex;gap:6px;align-items:center;flex-wrap:wrap;color:var(--warm);font-weight:600;font-size:13px}
.own-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px 14px;align-items:end}.own-grid label{display:flex;flex-direction:column;gap:4px;font-size:12.5px;color:var(--muted)}.own-grid .wide{grid-column:span 2}.own-grid .full{grid-column:1/-1}
.own-grid input[type=text],.own-grid input[type=date],.own-grid select{width:100%;min-width:0;color:var(--ink);font-size:14px;min-height:38px}.reads{display:flex;gap:6px}.reads input{text-align:right}.own-grid .actions{padding:0;border:0}
.gap{margin-top:16px}details{margin-top:12px}summary{cursor:pointer;font-weight:600;color:var(--accent);padding:6px 0}
.big{display:flex;flex-wrap:wrap;gap:16px 44px;align-items:center;padding:20px 26px}.big .v{font-size:50px;line-height:1.1;font-weight:650;margin:0}.big .good{color:var(--ok)}.big>p{flex:1 1 340px;font-size:15.5px;margin:0}
.scroll{overflow-x:auto;margin-top:10px}.fils td,.fils th{padding:10px 8px}.fils tr>:first-child{padding-left:18px}.fils tr>:last-child{text-align:right;padding-right:18px}.fils .btn.link{padding:0;font-weight:600;text-align:left}
.tiles{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:8px 0}.tile{border:1px solid var(--line);border-radius:10px;padding:11px 13px;background:var(--panel)}.tile .k,.tile .s{font-size:12px;color:var(--muted)}.tile .v{font-size:22px;font-weight:650;margin:2px 0}.tile.good .v{color:var(--ok)}.tile.bad .v{color:var(--warm)}
ul.list{margin:8px 0 0 20px;padding:0}ul.list li{margin:5px 0}
pre.report{white-space:pre-wrap;font:12px/1.45 ui-monospace,Consolas,monospace;background:var(--soft);border-radius:8px;padding:12px 14px;max-height:340px;overflow:auto;margin:6px 0 0}
.lang-why{font-size:11px;overflow-wrap:anywhere;color:var(--warm);user-select:text}
.test-grid{display:grid;grid-template-columns:minmax(250px,320px) minmax(0,1fr);gap:26px;align-items:start}
.figure{margin:0}.figure svg{width:100%;height:auto;display:block}.figure text{font:11px "Segoe UI",sans-serif;fill:var(--muted)}.figure .t{fill:var(--ink);font-weight:600}
.figure .body{fill:var(--soft);stroke:var(--ink);stroke-width:1.3}.figure .wall{stroke:var(--muted);stroke-dasharray:3 3;fill:none}.figure .bed{stroke:var(--muted);stroke-width:3}.figure .dim{stroke:var(--muted);stroke-width:1.1;fill:none}.figure .ring{fill:none;stroke:var(--ink);stroke-width:1.3}.figure .solid{stroke:none;color:var(--ink)}.figure .mark{fill:var(--mark)}.figure .dim.on,.figure .ring.on{stroke:var(--mark);stroke-width:3}.figure text.on{fill:var(--mark);font-weight:700}
.caption{font-size:13px;background:var(--soft);border-radius:8px;padding:9px 12px;margin-top:10px;min-height:58px}.caption b{display:block}.howto{margin:10px 0 0 16px;padding:0;font-size:12.5px;color:var(--muted)}
.temp{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px}.temp .help{flex-basis:100%;font-size:12.5px;color:var(--muted);margin:0}
.kicker{font-size:12.5px;color:var(--muted);margin:0 0 2px}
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
main .guide{max-width:none;padding:18px 24px 24px}
@media (max-width:1180px){.work{grid-template-columns:minmax(0,1fr)}.imps{position:static;max-height:230px;display:grid;grid-template-columns:repeat(auto-fill,minmax(205px,1fr))}.imps h2{grid-column:1/-1}}
@media (max-width:880px){.test-grid{grid-template-columns:1fr}.tiles,.own-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.duo>aside{position:static}.top,main,.messages{padding-left:14px;padding-right:14px}}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
</style></head>
<body>
<header class="top">
  <div class="identity">
    <svg class="brand" viewBox="0 0 40 40" aria-hidden="true"><ellipse cx="20" cy="10" rx="14" ry="5" fill="none" stroke="currentColor" stroke-width="3"/><path d="M6 10v18c0 2.8 6.3 5 14 5s14-2.2 14-5V10" fill="none" stroke="currentColor" stroke-width="3"/></svg>
    <h1>IsoForma <span class="version">__VERSION__</span></h1>
  </div>
  <div class="views" role="tablist" aria-label="Parties de l'onglet">
    <button class="view-tab" type="button" role="tab" id="tab-mesurer" aria-controls="view-mesurer" aria-selected="true">Mesurer</button>
    <button class="view-tab" type="button" role="tab" id="tab-precision" aria-controls="view-precision" aria-selected="false">Précision</button>
    <button class="view-tab" type="button" role="tab" id="tab-guide" aria-controls="view-guide" aria-selected="false">Guide</button>
    <button class="view-tab" type="button" role="tab" id="tab-reglages" aria-controls="view-reglages" aria-selected="false">Réglages</button>
  </div>
  <span class="head-sum" id="head-sum"></span>
</header>
<div class="messages">
  <p id="status" class="status" role="status" aria-live="polite"></p>
  <p id="lock" class="note" hidden>mesures.csv est ouvert dans LibreOffice Calc. Ferme-le avant d'enregistrer ici, sinon Calc effacera tes saisies quand tu l'enregistreras.</p>
  <div class="note" id="ask-lock" hidden><span class="lock-text"></span><button class="btn" type="button" id="force">Enregistrer quand même</button></div>
</div>

<main id="view-mesurer" role="tabpanel" aria-labelledby="tab-mesurer">
  <div class="bar">
    <p class="rappel"><b>Attends au moins 1 heure</b> que la pièce refroidisse, décollée du plateau. Pied à coulisse remis à zéro, 3 lectures par cote, <b>sans te presser</b> : <b>tes mesures font la précision de la simulation.</b></p>
    <button class="btn" type="button" id="load-piece">Charger la pièce test dans Orca</button>
    <button class="btn" type="button" id="free-open">Ajouter une cote libre</button>
  </div>
  <section id="free-zone" class="panel pad" hidden aria-labelledby="free-title">
    <h3 id="free-title" style="margin-bottom:10px">Une cote mesurée où tu veux</h3>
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
  </section>
  <section id="plan-empty" class="panel pad empty" hidden>
    <h2>Une seule pièce test pour chaque filament</h2>
    <ol>
      <li>Clique sur <b>« Charger la pièce test dans Orca »</b>, juste au-dessus. Garde son nom, <b>isoforma_piece_test.stl</b> : c'est grâce à lui que le plugin la reconnaît.</li>
      <li>Exporte le G-code avec le plugin actif, puis imprime-la.</li>
      <li><b>Attends au moins 1 heure</b> qu'elle refroidisse, pièce décollée.</li>
      <li>Reviens ici : ses 12 cotes à mesurer apparaissent, avec un dessin qui montre où poser le pied à coulisse.</li>
    </ol>
    <p class="muted">Cette seule pièce suffit pour un premier essai réussi sur tes propres pièces. Ensuite, chaque pièce exportée a son plan de mesure ici : <b>mesures-en une de temps en temps</b>, de préférence de plus de 50 mm, et la simulation devient de plus en plus juste.</p>
  </section>
  <div id="work" class="work" hidden>
  <nav id="imps" class="panel imps" aria-label="Mes impressions"></nav>
  <div>
  <div id="imp-head" class="panel imp-head"></div>
  <div class="bar" id="plan-bar">
    <label class="pick" id="p-piece-pick" hidden>Pièce<select id="p-piece"></select></label>
    <label class="pick" title="Celle de ton atelier si la pièce y est depuis 1 heure. 1 °C d'erreur fausse la mesure d'environ 2 % du retrait.">Température de la pièce (°C)<input class="pl-temp" type="text" id="p-temp" inputmode="decimal" autocomplete="off" placeholder="ex. 18,5"></label>
    <div class="seg" role="group" aria-label="Façon de saisir"><button type="button" data-mode="table" aria-pressed="true">Tableau</button><button type="button" data-mode="step" aria-pressed="false">Une à la fois</button></div>
  </div>
  <div id="plan-body" class="duo" hidden>
    <form id="plan-form" class="panel" novalidate aria-label="Cotes à mesurer">
      <div class="chips" id="chips"></div>
      <table class="pl-table">
        <thead><tr><th scope="col">Cote</th><th scope="col">Voulue</th><th scope="col">1</th><th scope="col">2</th><th scope="col">3</th><th scope="col">Écart</th><th scope="col"><span hidden>Supprimer</span></th></tr></thead>
        <tbody id="plan-rows" class="pl-rows"></tbody>
      </table>
      <div class="step-nav"><button class="btn" type="button" data-go="-1">Précédente</button><button class="btn primary" type="button" data-go="1">Cote suivante</button></div>
      <div class="actions">
        <button class="btn primary pl-save" type="submit" id="save-plan">Enregistrer et apprendre</button>
        <span class="small muted" id="plan-hint"></span>
      </div>
      <p class="pl-info" id="plan-info"></p>
    </form>
    <aside class="panel pad" aria-label="Où poser le pied à coulisse">
      <h2 id="plan-title"></h2>
      <p class="pl-caption" id="plan-caption"></p>
      <svg id="plan-svg" class="plan-fig" viewBox="0 0 380 430" role="img" aria-label="Pièce vue de face avec la hauteur choisie, et coupe vue de dessus avec les becs du pied à coulisse"></svg>
    </aside>
  </div>
  <div id="others" class="panel"></div>
  </div>
  </div>
  <p class="muted small gap">Plusieurs copies identiques sur le plateau : un seul plan, mesure l'une d'elles. Une pièce trop compliquée pour le pied à coulisse n'a pas de plan : pas grave, elle est quand même corrigée. <b>Pas besoin de mesurer chaque impression</b> : une pièce bien mesurée de temps en temps suffit.</p>
  <details class="old-tube" id="tour-box" hidden>
    <summary>Ancienne pièce test : le tube de 120 mm</summary>
    <div class="bar" id="groupe-pick"><label class="pick grow">Impression<select id="groupe"></select></label></div>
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
    </form>
  </div>
  </details>
</main>

<main id="view-precision" class="mid" role="tabpanel" aria-labelledby="tab-precision" hidden>
  <section class="panel big"><div><p class="muted" style="margin:0">Erreur vérifiée</p><p class="v" id="cv-v">—</p><p class="muted" style="margin:0" id="cv-s"></p></div><p id="learn-intro"></p></section>
  <p class="muted small" id="cv-help" style="margin-top:10px" hidden><b>L'« Erreur vérifiée » doit baisser avec le temps</b>, à mesure que tu ajoutes de bonnes mesures. Elle peut remonter un peu quand tu mesures une forme nouvelle, puis elle redescend. Elle ne tombe jamais à zéro : une petite part vient de la précision du pied à coulisse.</p>
  <h2 class="gap">Tes filaments</h2>
  <div class="panel scroll" id="fils-box"><table class="fils"><thead><tr><th scope="col">Filament</th><th scope="col">Point de départ</th><th scope="col">Erreur vérifiée</th><th scope="col">Ampleur</th></tr></thead><tbody id="fils"></tbody></table></div>
  <h2 class="gap">Ton imprimante</h2><ul class="list" id="advice"></ul>
  <details id="ignored-box"><summary id="ignored-sum"></summary><ul class="list" id="ignored"></ul></details>
  <details><summary id="tiles-sum">Ce que le plugin a appris, en détail</summary><div class="tiles" id="tiles"></div><pre class="report" id="report"></pre></details>
</main>

<main id="view-guide" class="mid" role="tabpanel" aria-labelledby="tab-guide" hidden>
<section class="panel guide">
<h2>Comment mesurer et taper tes mesures</h2>
__GUIDE__
</section>
</main>

<main id="view-reglages" class="mid" role="tabpanel" aria-labelledby="tab-reglages" hidden>
  <section class="panel pad"><h2>Langue</h2><div class="bar" style="margin:10px 0 0"><label class="pick">Langue de l'onglet<select id="lang"><option value="auto">Automatique (celle d'Orca)</option><option value="fr">Français</option><option value="en">English</option></select></label></div><span id="lang-why" class="lang-why" hidden></span></section>
  <section class="panel pad gap"><h2>Tes fichiers</h2><p class="muted" style="margin-top:6px">Tes mesures sont rangées dans <b>mesures.csv</b>, que tu peux ouvrir dans LibreOffice Calc (séparateur point-virgule). La pièce test, <b>isoforma_piece_test.stl</b>, est dans le même dossier.</p><p><code id="folder"></code></p><button class="btn" type="button" id="open-folder">Ouvrir le dossier</button> <button class="btn" type="button" id="refresh">Rafraîchir</button></section>
  <section class="panel pad gap" aria-labelledby="reset-title"><h2 id="reset-title">Repartir de zéro</h2>
  <p class="muted" style="margin-top:6px">Après un gros changement sur ton imprimante (plateau, buse, autre machine), tes anciennes mesures décrivent une imprimante qui n'existe plus. Ce bouton efface toutes tes mesures : l'apprentissage repart de la physique seule. L'ancien fichier est gardé à côté, sous un nom daté, au cas où. Tes impressions et leurs plans de mesure restent dans les listes.</p>
  <div id="reset-zone"></div></section>
</main>
<script>
(function(){
"use strict";
var $=function(s,r){return (r||document).querySelector(s);};
var $$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s));};
var VIEWS=["mesurer","precision","guide","reglages"];
function showView(name){VIEWS.forEach(function(v){var on=v===name;$("#view-"+v).hidden=!on;$("#tab-"+v).setAttribute("aria-selected",on?"true":"false");});window.scrollTo(0,0);}
VIEWS.forEach(function(v){$("#tab-"+v).addEventListener("click",function(){showView(v);});});
$$(".g-toc a").forEach(function(a){a.addEventListener("click",function(e){e.preventDefault();var t=document.getElementById(a.getAttribute("href").slice(1));if(t)t.scrollIntoView({behavior:"smooth",block:"start"});});});
var S={etat:null,groupe:null,filament:null,drafts:{},busy:false,req:0,linked:false,last:null,confirm:null,planDrafts:{},forget:null,reset:false,exp:null,piece:null,focus:null,suites:[],mode:"table"};
try{if(localStorage.getItem("isoforma_mode")==="step")S.mode="step";}catch(e){}

function esc(v){return String(v==null?"":v).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];});}
function num(v){var s=String(v==null?"":v).trim().replace(/[\s\u00a0\u202f]/g,"").replace(",",".");if(!s)return null;if(!/^\+?(\d+\.?\d*|\.\d+)$/.test(s))return NaN;return parseFloat(s);}
function fmt(v,d){if(v==null||!isFinite(v))return "—";var t=Math.abs(v).toFixed(d==null?2:d).replace(".",",");return (v<0&&Number(t.replace(",","."))!==0?"−":"")+t;}
function sfmt(v,d){if(v==null||!isFinite(v))return "—";var t=fmt(v,d);return (v>0&&t.replace(/[0,]/g,"")!==""?"+":"")+t;}
var statusTimer=0;
function setStatus(t,k){var el=$("#status");clearTimeout(statusTimer);el.textContent=t||"";el.className="status"+(k?" "+k:"");if(k==="ok")statusTimer=setTimeout(setStatus,8000);}
function cote(k){return S.etat.cotes.filter(function(c){return c.cle===k;})[0];}
function group(){return (S.etat&&S.etat.pieces_test||[]).filter(function(g){return g.id_export===S.groupe;})[0];}
function plural(n,one,many){return n+" "+(n>1?many:one);}
function exportOf(id){return S.etat.exports.filter(function(e){return e.id===id;})[0];}

/* ---------- liaison avec Orca ---------- */
var PAGE_LANG="__LANG__";
function send(o){if(S.dead)return false;o.req=++S.req;o.pl=PAGE_LANG;if(o.vue===undefined)o.vue=S.filament;try{window.orca.postMessage(o);return true;}catch(e){setStatus("Pas de liaison avec Orca : "+e,"warn");S.busy=false;setBusy(false);return false;}}
function refresh(){send({action:"etat"});}
function poll(){if(S.dead||!S.linked||S.busy||S.suites.length||document.visibilityState==="hidden")return;send({action:"signature"});}
function connect(){var n=0;setStatus("Chargement de tes mesures…");var t=setInterval(function(){var o=window.orca;if(o&&typeof o.postMessage==="function"&&typeof o.onMessage==="function"){clearInterval(t);S.linked=true;o.onMessage(receive);refresh();setInterval(poll,4000);window.addEventListener("focus",poll);document.addEventListener("visibilitychange",function(){if(document.visibilityState==="visible")poll();});}else if(++n===40){setStatus("En attente d'Orca… Cette page fonctionne dans l'onglet « IsoForma Mesures » d'Orca.","warn");}},100);}
function receive(m){
  if(typeof m==="string"){try{m=JSON.parse(m);}catch(e){return;}}
  if(!m||typeof m!=="object"||S.dead)return;
  if(m.type==="page"&&m.html){swapPage(m.html);return;}
  if(m.type==="signature"){if(S.etat&&m.signature!==S.etat.signature&&!S.busy)refresh();return;}
  /* version 0.18 : l'apprentissage se fait dans un fil a part ; « pret » dit que le resultat attend */
  if(m.type==="calcul"){if(S.pret){S.pret=false;resume(m.suite);}else S.suites.push(m.suite);return;}   /* « pret » peut arriver avant « calcul » */
  if(m.type==="pret"){S.pret=!S.suites.length;S.suites.splice(0).forEach(resume);return;}
  S.busy=false;setBusy(false);
  if(m.type==="etat"){var first=!S.etat;apply(m.etat,m.ok?m.action:null);if(m.message)setStatus(m.message,"ok");else if(first)setStatus("");return;}
  if(m.type==="verrou"){$(".lock-text",$("#ask-lock")).textContent=m.message;$("#ask-lock").hidden=false;setStatus("Pas enregistré : mesures.csv est ouvert dans LibreOffice Calc.","warn");return;}
  if(m.type==="erreur"){setStatus(m.message,"warn");return;}
  if(m.type==="info"){setStatus(m.message,m.ok?"ok":"warn");if(m.verifier)setTimeout(function(){send({action:"verifier_piece",avant:m.avant,encore:!!m.encore});},2500);return;}
}
/* la page n'est pas dans la bonne langue : le plugin renvoie la page entiere, on la remplace */
function resume(s){send({action:"reprendre",suite:s,vue:s.vue||undefined});}
function swapPage(html){var tab=$("[role=tab][aria-selected=true]").id;S.dead=true;try{document.open();document.write(html);document.close();document.getElementById(tab).click();}catch(e){S.dead=false;}}
function setBusy(b){$("#save-test").disabled=b||!testValid();$("#add-own").disabled=b;$("#save-plan").disabled=b||!planValid();}
function hideLocks(){$("#ask-lock").hidden=true;}
function write(payload){S.last=payload;S.busy=true;setBusy(true);hideLocks();setStatus("Enregistrement et apprentissage…","");send(payload);}
$("#force").addEventListener("click",function(){if(!S.last)return;var p=S.last;delete p.req;p.force=true;write(p);});

/* ---------- etat recu ---------- */
function apply(st,wrote){
  if(wrote==="enregistrer_test"&&S.last)delete S.drafts[S.last.id_export];
  if(wrote==="enregistrer_plan"&&S.last)delete S.planDrafts[S.last.id_export+"|"+S.last.piece];
  if(wrote==="supprimer"&&S.last&&S.last.brouillon){var dr=S.planDrafts[S.last.brouillon];if(dr&&dr.vals[S.last.plan])dr.vals[S.last.plan].mesures=["","",""];}
  if(wrote==="ajouter_piece"&&S.last)S.exp=S.last.id_export||"-";
  /* la case ou l'on tape garde le curseur quand la page se met a jour */
  var at=document.activeElement,row=at&&at.closest&&at.closest("#plan-rows tr"),slot=row&&at.dataset?{p:row.dataset.p,s:at.dataset.v?"[data-v]":'[data-r="'+at.dataset.r+'"]'}:null;
  S.etat=st;S.filament=st.filament;
  if(st.langue_choix)$("#lang").value=st.langue_choix;
  if(st.langue_auto){var o=$("#lang").options[0];o.textContent=st.langue_auto;o.title=(st.langue_orca&&st.langue_orca[2])||"";var w=$("#lang-why");w.textContent=st.langue_info?st.langue_info+" || page: "+(navigator.languages||[navigator.language]).join(",")+" html="+(document.documentElement.getAttribute("data-orca-lang")||"-"):"";w.hidden=!st.langue_info;}
  $("#lock").hidden=!st.verrou;
  if(wrote==="oublier"||wrote==="repartir_de_zero"){S.forget=null;S.reset=false;}
  $("#folder").textContent=st.dossier;
  renderGroups();renderPlan();renderOwn(wrote);renderTest();renderLearn();renderReset();
  if(slot){var back=$('#plan-rows tr[data-p="'+slot.p+'"] '+slot.s);if(back)back.focus();}
  if(wrote)hideLocks();
  setBusy(false);
  if(wrote==="enregistrer_plan")markSent($("#save-plan"));
  else if(wrote==="enregistrer_test")markSent($("#save-test"));
  else if(wrote==="ajouter_piece")markSent($("#add-own"));
}
/* le bouton passe au vert une fois les mesures apprises, jusqu'a la prochaine saisie ou un autre choix */
function markSent(btn){if(!btn.dataset.label)btn.dataset.label=btn.textContent;btn.classList.add("sent");btn.textContent="✓ Envoyé à la simulation";}
function clearSent(btn){btn.classList.remove("sent");btn.textContent=btn.dataset.label;}
document.addEventListener("input",function(e){var v=e.target.closest("main");if(v)$$(".btn.sent",v).forEach(clearSent);});
document.addEventListener("change",function(e){if(e.target.tagName==="SELECT")$$(".btn.sent").forEach(clearSent);});

/* ---------- mesurer : le plan de chaque impression ---------- */
function pieces(id){return ((S.etat&&S.etat.plans)||{})[id]||[];}
function cur(){return pieces(S.exp).filter(function(p){return p.nom===S.piece;})[0];}
function planKey(){return S.exp+"|"+S.piece;}
function coteOf(id){var pc=cur();return pc?pc.cotes.filter(function(c){return c.id===id;})[0]:null;}
function fmtV(v){return v==null||v===""?"":(typeof v==="number"?v.toFixed(2).replace(".",","):String(v));}
function isTestName(o){return String(o).toLowerCase().indexOf("orca_thermal_tour")>=0;}
function shortName(o){var n=String(o).toLowerCase();return n.indexOf("isoforma_piece_test")>=0?"Pièce test":(isTestName(o)?"Tube de 120 mm":n.indexOf("orca_thermal_etalon")>=0?"Pièce à étages":String(o).replace(/\.(stl|3mf|step|obj)$/i,""));}
function names(e){var o=e.objets.map(shortName);return o.slice(0,3).join(", ")+(o.length>3?"…":"")||"?";}
function exportLabel(e){return e.date+" · "+names(e)+" · "+(e.filament||e.matiere||"?")+(e.applique?"":" · plugin désactivé");}
function nRead(id){return (S.etat.lectures_par_export||{})[id]||0;}
function planState(id){var t=0,n=nRead(id);pieces(id).forEach(function(p){t+=p.cotes.length;});return n?(t>n?plural(n,"cote","cotes")+" sur "+t:plural(n,"cote","cotes")):(t?"à mesurer":"sans plan");}
/* mesures hors plan de l'impression choisie ; "-" : celles qui ne sont reliees a aucune impression de la liste */
function otherRows(id){
  var inPlan={};pieces(id).forEach(function(p){p.cotes.forEach(function(c){if(c.ligne!=null)inPlan[c.ligne]=1;});});
  return S.etat.mes_pieces.filter(function(r){return id==="-"?!(r.id_export&&exportOf(r.id_export)):r.id_export===id&&!inPlan[r.ligne];}).reverse();
}
function renderPlan(){
  var ex=S.etat.exports,loose=otherRows("-").length;
  if(S.exp==="-"?!loose:!exportOf(S.exp)){var first=ex.filter(function(e){return pieces(e.id).length;})[0]||ex[0];S.exp=first?first.id:(loose?"-":null);S.focus=S.confirm=null;}
  renderImps(loose);
  var ps=pieces(S.exp);
  if(!ps.some(function(p){return p.nom===S.piece;}))S.piece=ps.length?ps[0].nom:null;
  $("#p-piece").innerHTML=ps.map(function(p){return '<option value="'+esc(p.nom)+'"'+(p.nom===S.piece?" selected":"")+">"+esc(shortName(p.nom))+"</option>";}).join("");
  var pc=cur();
  $("#p-piece-pick").hidden=ps.length<2;
  $("#plan-empty").hidden=!!S.exp;$("#work").hidden=!S.exp;$("#plan-bar").hidden=$("#plan-body").hidden=!pc;
  if(!pc)return;
  var d=S.planDrafts[planKey()],e=exportOf(S.exp)||{};
  $("#plan-info").innerHTML="Imprimée le "+esc(e.date)+" avec le filament <b>"+esc(e.filament||"?")+"</b>"+(e.matiere?" ("+esc(e.matiere)+")":"")+", "+(e.applique?"plugin actif.":"plugin désactivé à cet export.")
    +(pc.copies>1?" <b>"+pc.copies+" copies identiques</b> sur le plateau : un seul plan, mesure l'une d'elles, n'importe laquelle.":"")
    +" La cote voulue est lue dans le G-code : corrige-la si ton modèle 3D dit autre chose.";
  $("#plan-rows").innerHTML=pc.cotes.map(function(c){
    var dv=d&&d.vals[c.id],vals=dv?dv.mesures:c.mesures,V=dv?dv.voulue:fmtV(c.voulue);
    var note=c.etat==="ignoree"&&!dv?'<small class="warn">mise de côté : '+esc(c.note)+"</small>":"";
    var cells=[0,1,2].map(function(i){return '<td data-l="Lecture '+(i+1)+'"><input class="n" type="text" inputmode="decimal" autocomplete="off" data-r="'+i+'" value="'+esc(vals[i]||"")+'" aria-label="Cote '+esc(c.id)+", lecture "+(i+1)+'"></td>';}).join("");
    return '<tr data-p="'+esc(c.id)+'"><td class="lab"><b>'+esc(c.id)+"</b>"+esc(c.libelle)+note+'</td><td class="want" data-l="Voulue (mm)"><input class="v" type="text" inputmode="decimal" autocomplete="off" data-v="1" value="'+esc(V)+'" aria-label="Cote '+esc(c.id)+', cote voulue"></td>'+cells+'<td class="dev"></td><td class="del">'+delHtml(c)+"</td></tr>";
  }).join("");
  $("#p-temp").value=d?d.temp:pc.temp;
  var todo=pc.cotes.filter(function(c){return !c.mesures.some(function(m){return m;});})[0];
  if(!coteOf(S.focus))S.focus=(todo||pc.cotes[0]).id;
  $$("#plan-rows tr").forEach(updatePlanRow);
  validatePlan();pick(S.focus);setMode(S.mode);
}
var TRASH='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13M10 11v5M14 11v5"/></svg>';
var SURE='<span class="confirm">Supprimer ?<button class="btn link" type="button" data-yes="1">Oui</button><button class="btn link" type="button" data-no="1">Non</button></span>';
function trash(what){return '<button class="trash" type="button" data-del="1" title="Supprimer cette mesure" aria-label="Supprimer la mesure '+esc(what)+'">'+TRASH+"</button>";}
function delHtml(c){return c.ligne!=null&&c.mesures.some(function(m){return m;})?trash(c.id):"";}
/* poubelle d'une cote du plan : les cases restent dans la ligne, pour garder ce qui est tape ailleurs */
function planDelete(b,tr){
  var c=coteOf(tr.dataset.p),cell=$(".del",tr),ask=!!b.dataset.del;
  if(b.dataset.yes){if(!S.busy)write({action:"supprimer",ligne:c.ligne,texte:c.texte,brouillon:planKey(),plan:c.id});return;}
  tr.classList.toggle("ask",ask);cell.colSpan=ask?2:1;cell.innerHTML=ask?SURE:delHtml(c);$(ask?"[data-no]":"[data-del]",cell).focus();
}
function capturePlan(){var vals={};$$("#plan-rows tr").forEach(function(tr){vals[tr.dataset.p]={voulue:$("[data-v]",tr).value,mesures:$$("[data-r]",tr).map(function(i){return i.value;})};});return {temp:$("#p-temp").value,vals:vals};}
function updatePlanRow(tr){
  var c=coteOf(tr.dataset.p),vals=[],bad=false,V=num($("[data-v]",tr).value);
  $("[data-v]",tr).setAttribute("aria-invalid",V>0?"false":"true");
  $$("[data-r]",tr).forEach(function(i){var v=num(i.value);var inv=v!==null&&!(v>0);i.setAttribute("aria-invalid",inv?"true":"false");if(inv)bad=true;else if(v!==null)vals.push(v);});
  var h="",known=c&&c.etat&&!S.planDrafts[planKey()],ok=known&&c.etat==="utilisee"?' <span class="flag ok" role="img" aria-label="prise en compte" title="prise en compte">✓</span>':"";
  if(bad)h='<span class="warn">nombre illisible</span>';
  else if(vals.length&&V>0){
    var mean=vals.reduce(function(a,b){return a+b;},0)/vals.length,dev=mean-V;
    var typo=Math.abs(dev)>S.etat.seuil_faute_mm,spread=vals.length>1&&(Math.max.apply(null,vals)-Math.min.apply(null,vals))>S.etat.seuil_ecart_mm;
    h='<span class="'+(typo?"warn":"")+'">'+sfmt(dev,2)+' mm</span>'+ok+' <span class="muted">('+sfmt(100*dev/V,2)+" %)</span>";
    if(typo)h+='<br><span class="flag">faute de frappe ?</span>';else if(spread)h+='<br><span class="flag">lectures écartées</span>';
  }
  if(known&&!bad&&c.etat!=="utilisee")h+=(h?"<br>":"")+'<span class="flag">mise de côté</span>';
  $(".dev",tr).innerHTML=h||'<span class="muted">—</span>';
}
function planValid(){
  if(!S.etat||!cur())return false;
  var ok=true;$$("#plan-rows tr").forEach(function(tr){var filled=$$("[data-r]",tr).some(function(i){return num(i.value)>0;});if($$("[data-r]",tr).some(function(i){return i.getAttribute("aria-invalid")==="true";}))ok=false;if(filled&&!(num($("[data-v]",tr).value)>0))ok=false;});
  var t=num($("#p-temp").value);return ok&&(t===null||(t>=0&&t<=45));
}
function validatePlan(){
  var t=num($("#p-temp").value);$("#p-temp").setAttribute("aria-invalid",(t!==null&&!(t>=0&&t<=45))?"true":"false");
  var n=0,rows=$$("#plan-rows tr"),h="";
  rows.forEach(function(tr){var full=$$("[data-r]",tr).some(function(i){return num(i.value)>0;}),id=tr.dataset.p,c=coteOf(id);if(full)n++;h+='<button type="button" data-chip="'+esc(id)+'" class="'+(full?"done ":"")+(id===S.focus?"on":"")+'" aria-label="Cote '+esc(id)+", "+esc(c.libelle)+'">'+esc(id)+"</button>";});
  $("#chips").innerHTML=h;
  $("#plan-hint").textContent=plural(n,"cote remplie","cotes remplies")+" sur "+rows.length+"."+(n&&t===null?" Pense à la température.":"");
  $("#save-plan").disabled=S.busy||!planValid();
}
/* cote choisie : sa ligne, son texte et son dessin */
function pick(id){
  S.focus=id;var c=coteOf(id),pc=cur();if(!c)return;
  $$("#plan-rows tr").forEach(function(tr){tr.classList.toggle("focus",tr.dataset.p===id);});
  $$("#chips button").forEach(function(b){b.classList.toggle("on",b.dataset.chip===id);});
  $("#plan-title").textContent="Cote "+c.id+" : "+fmtV(c.voulue)+" mm";
  $("#plan-caption").innerHTML=esc(c.conseil)+" "+esc(c.raison);
  drawPlan(pc,c);
}
function step(n,focus){var ids=cur().cotes.map(function(c){return c.id;}),i=(ids.indexOf(S.focus)+n+ids.length)%ids.length;pick(ids[i]);if(focus){var f=$('#plan-rows tr[data-p="'+ids[i]+'"] [data-r]');if(f){f.focus();f.select();}}}
function setMode(m){S.mode=m;$("#plan-form").classList.toggle("step",m==="step");$$("[data-mode]").forEach(function(b){b.setAttribute("aria-pressed",b.dataset.mode===m?"true":"false");});try{localStorage.setItem("isoforma_mode",m);}catch(e){}}
function P(x,y){return x.toFixed(1)+" "+y.toFixed(1);}
function drawPlan(pc,c){
  var v=pc.vue||[0,1,0,1,1],x0=v[0],x1=v[1],ztop=Math.max(v[4]||1,0.5),W=380,h="";
  var s=Math.min((W-120)/Math.max(x1-x0,1),170/ztop),L=(W-s*(x1-x0))/2,B=22+ztop*s,bodyD="",outline="";
  function X(x){return L+(x-x0)*s;}function Z(z){return B-z*s;}
  var prof=(pc.profil||[]).slice().sort(function(a,b){return a[0]-b[0];});
  if(!prof.length)prof=(pc.silhouette||[]).map(function(r){return [r[0],r[1],[[r[2],r[3]]]];}).sort(function(a,b){return a[0]-b[0];});
  /* vue de face fidele : chaque morceau de la piece a sa colonne */
  var xr=function(A,C){var p=[];A.concat(C).forEach(function(v){p.push(v[0],v[1]);});p.sort(function(a,b){return a-b;});
    var cov=function(T,x){return T.some(function(v){return v[0]<x&&x<v[1];});},o=[];
    for(var i=0;i+1<p.length;i++){var m=(p[i]+p[i+1])/2;if(p[i+1]-p[i]>1e-6&&cov(A,m)!==cov(C,m)){if(o.length&&Math.abs(o[o.length-1][1]-p[i])<1e-6)o[o.length-1][1]=p[i+1];else o.push([p[i],p[i+1]]);}}return o;};
  var flat=function(T,z){T.forEach(function(v){outline+="M"+P(X(v[0]),Z(z))+"H"+X(v[1]).toFixed(1);});},prev=[],ptop=null;
  prof.forEach(function(r){
    if(ptop!==null&&Math.abs(ptop-r[0])>0.05){flat(xr(prev,[]),ptop);prev=[];}
    flat(xr(prev,r[2]),r[0]);
    r[2].forEach(function(v){var a=X(v[0]).toFixed(1),b=X(v[1]).toFixed(1),y0=Z(r[0]).toFixed(1),y1=Z(r[1]).toFixed(1);bodyD+="M"+a+" "+y0+"H"+b+"V"+y1+"H"+a+"Z";outline+="M"+a+" "+y0+"V"+y1+"M"+b+" "+y0+"V"+y1;});
    prev=r[2];ptop=r[1];
  });
  if(ptop!==null)flat(xr(prev,[]),ptop);
  h+='<path class="body" d="'+bodyD+'" style="stroke:none"/><path class="body" d="'+outline+'" style="fill:none"/><path class="bed" d="M'+P(L-14,B+1.5)+"H"+(X(x1)+14).toFixed(1)+'"/>';
  h+='<text x="'+W/2+'" y="'+(B+18).toFixed(1)+'" text-anchor="middle">vue de face, posée sur le plateau</text>';
  var lines=[];
  pc.cotes.forEach(function(k){if(k.sens==="Z")return;var g=lines.filter(function(l){return Math.abs(l.z-k.z)<1;})[0];if(g)g.ids.push(k.id);else lines.push({z:k.z,ids:[k.id]});});
  lines.sort(function(a,b){return a.z-b.z;});var ly=Infinity;   /* lettres ecartees quand des traits sont proches */
  lines.forEach(function(l){
    var y=l.ids.indexOf(c.id)>=0&&c.sens!=="Z"?Z(c.z):Z(l.z),on=l.ids.indexOf(c.id)>=0;l.ly=Math.min(Z(l.z),ly-13);ly=l.ly;
    h+='<g class="lev'+(on?" on":"")+'" data-p="'+esc(l.ids[0])+'"><path class="cl" d="M'+P(L-14,y)+"H"+(X(x1)+14).toFixed(1)+(Math.abs(l.ly-y)>0.5?"L"+P(X(x1)+20,l.ly):"")+'"/><text class="lab" x="'+(X(x1)+24).toFixed(1)+'" y="'+(l.ly+4).toFixed(1)+'">'+esc(on?c.id:l.ids.join(" "))+"</text></g>";
  });
  pc.cotes.forEach(function(k){if(k.sens!=="Z")return;var xd=L-24;h+='<g class="lev'+(k.id===c.id?" on":"")+'" data-p="'+esc(k.id)+'"><path class="cl" d="M'+P(xd,Z(0))+"V"+Z(ztop).toFixed(1)+"M"+P(xd-5,Z(0))+"h10M"+P(xd-5,Z(ztop))+'h10"/><text class="lab" x="'+(xd-8).toFixed(1)+'" y="'+((Z(0)+Z(ztop))/2+4).toFixed(1)+'" text-anchor="end">'+esc(k.id)+"</text></g>";});
  var H=B+28;
  if(c.coupe&&c.coupe.ext.length){   /* coupe entiere vue de dessus, avec les becs du pied a coulisse */
    var all=[];c.coupe.ext.forEach(function(l){all=all.concat(l);});
    var xs=all.map(function(p){return p[0];}),ys=all.map(function(p){return p[1];}),bx0=Math.min.apply(null,xs),bx1=Math.max.apply(null,xs),by0=Math.min.apply(null,ys),by1=Math.max.apply(null,ys);
    var ss=Math.min((W-90)/Math.max(bx1-bx0,1),180/Math.max(by1-by0,1)),ox=(W-ss*(bx1-bx0))/2,oy=H+18;
    var SX=function(x){return ox+(x-bx0)*ss;},SY=function(y){return oy+(by1-y)*ss;},d="";
    c.coupe.ext.concat(c.coupe.int).forEach(function(l){d+="M"+l.map(function(p){return P(SX(p[0]),SY(p[1]));}).join("L")+"Z";});
    h+='<path class="cut" d="'+d+'"/>';
    var a=[SX(c.contacts[0][0]),SY(c.contacts[0][1])],b=[SX(c.contacts[1][0]),SY(c.contacts[1][1])],len=Math.hypot(a[0]-b[0],a[1]-b[1])||1,ux=(a[0]-b[0])/len,uy=(a[1]-b[1])/len,inn=c.cote==="int";
    var t=inn?Math.min(7,Math.max(2,len/2-1)):9,hl=inn?Math.min(12,Math.max(4,len/3)):24,sg=inn?-1:1;
    [[a,1],[b,-1]].forEach(function(q){var p=q[0],kx=ux*q[1]*sg*t,ky=uy*q[1]*sg*t;h+='<path class="jaw" d="M'+P(p[0]-uy*hl,p[1]+ux*hl)+"L"+P(p[0]+uy*hl,p[1]-ux*hl)+"L"+P(p[0]+uy*hl+kx,p[1]-ux*hl+ky)+"L"+P(p[0]-uy*hl+kx,p[1]+ux*hl+ky)+'Z"/>';});
    if(inn&&len<26)h+='<circle cx="'+((a[0]+b[0])/2).toFixed(1)+'" cy="'+((a[1]+b[1])/2).toFixed(1)+'" r="'+(len/2+11).toFixed(1)+'" style="fill:none;stroke:var(--mark);stroke-width:1.6"/>';   /* petit trou : entoure pour le reperer */
    H=Math.max(oy+ss*(by1-by0),a[1]+Math.abs(ux)*hl+(uy>0?uy*t:0),b[1]+Math.abs(ux)*hl+(uy<0?-uy*t:0))+40;
    h+='<text x="'+W/2+'" y="'+(H-20).toFixed(1)+'" text-anchor="middle">coupe vue de dessus, '+esc(c.ou||(c.bord?"tout en "+c.bord:"à "+fmt(c.z,1)+" mm"))+'</text><text x="'+W/2+'" y="'+(H-4).toFixed(1)+'" text-anchor="middle">l\'avant de l\'imprimante est en bas</text>';
  }
  var svg=$("#plan-svg");svg.setAttribute("viewBox","0 0 "+W+" "+H.toFixed(0));svg.innerHTML=h;
}
function openPlan(id){S.exp=id;S.forget=S.confirm=null;S.piece=null;S.focus=null;hideLocks();renderPlan();var x=exportOf(id);if(x&&x.filament&&x.filament!==S.filament&&S.etat.filaments.indexOf(x.filament)>=0)send({action:"apprendre",vue:x.filament});}
$("#p-piece").addEventListener("change",function(e){S.piece=e.target.value;S.focus=null;hideLocks();renderPlan();});
$("#plan-rows").addEventListener("input",function(e){var tr=e.target.closest("tr");S.planDrafts[planKey()]=capturePlan();updatePlanRow(tr);validatePlan();});
$("#plan-rows").addEventListener("focusin",function(e){var id=e.target.closest("tr").dataset.p;if(id!==S.focus)pick(id);});
$("#plan-rows").addEventListener("click",function(e){var tr=e.target.closest("tr"),b=e.target.closest("button");if(b){planDelete(b,tr);return;}if(tr&&e.target.tagName!=="INPUT")$("[data-r]",tr).focus();});
$("#plan-rows").addEventListener("keydown",function(e){if(e.key!=="Enter")return;e.preventDefault();
  if(S.mode==="step"){var own=$$("[data-r]",e.target.closest("tr")),k=own.indexOf(e.target);if(k>=0&&k<2){own[k+1].focus();own[k+1].select();}else step(1,true);return;}
  var ins=$$("[data-r]",$("#plan-rows")),i=ins.indexOf(e.target);if(i>=0&&i<ins.length-1){ins[i+1].focus();ins[i+1].select();}else $("#save-plan").focus();});
$("#chips").addEventListener("click",function(e){var b=e.target.closest("[data-chip]");if(b)pick(b.dataset.chip);});
$$("[data-go]").forEach(function(b){b.addEventListener("click",function(){step(Number(b.dataset.go),true);});});
$$("[data-mode]").forEach(function(b){b.addEventListener("click",function(){setMode(b.dataset.mode);});});
$("#plan-svg").addEventListener("click",function(e){var g=e.target.closest("[data-p]");if(g)pick(g.dataset.p);});
$("#p-temp").addEventListener("input",function(){S.planDrafts[planKey()]=capturePlan();validatePlan();});
$("#plan-form").addEventListener("submit",function(e){
  e.preventDefault();if(!planValid()||S.busy)return;
  var c=capturePlan(),cotes={};Object.keys(c.vals).forEach(function(k){cotes[k]={voulue:c.vals[k].voulue.trim(),mesures:c.vals[k].mesures.map(function(s){return s.trim();})};});
  write({action:"enregistrer_plan",id_export:S.exp,piece:S.piece,temp:c.temp.trim(),cotes:cotes});
});

/* ---------- liste des impressions, en-tete, mesures hors plan ---------- */
function where(r){if(r.plan)return "plan, cote "+r.plan+" : "+whereRaw(r);return whereRaw(r);}
function whereRaw(r){if(r.sens==="Z")return "hauteur totale";var s={X:"X",Y:"Y",D:"autre direction"}[r.sens]||"?";return (r.hauteur?"à "+r.hauteur+" mm, ":"")+s+", "+(r.cote==="int"?"trou":"extérieur");}
function ownRow(r){
  var st=r.etat==="utilisee"?'<span class="used">oui</span>':(r.etat==="ignoree"?'<span class="ign">mise de côté</span><small>'+esc(r.note)+"</small>":(r.etat==="incomplete"?'<span class="muted">ligne incomplète</span>':'<span class="muted">—</span>'));
  var del=S.confirm===r.ligne?SURE:trash(shortName(r.piece)+" "+where(r));
  return "<tr><td>"+esc(where(r))+(r.id_export&&exportOf(r.id_export)?"":'<small class="muted" style="display:block">'+esc(r.date+" · "+shortName(r.piece))+"</small>")+(r.remarque&&!r.plan?'<small class="muted" style="display:block">'+esc(r.remarque)+"</small>":"")+'</td><td class="num">'+(r.voulue!=null?fmt(r.voulue,2):"—")+'</td><td class="num">'+(r.moyenne!=null?fmt(r.moyenne,3):"—")+'</td><td class="num">'+(r.ecart!=null?sfmt(r.ecart,2):"—")+'</td><td class="st">'+st+'</td><td data-l="'+r.ligne+'">'+del+"</td></tr>";
}
function forgetHtml(id){
  var n=nRead(id);
  if(S.forget===id)return '<span class="confirm">'+(n?(n>1?"Retirer cette impression ? Ses "+n+" cotes déjà tapées seront effacées.":"Retirer cette impression ? Sa cote déjà tapée sera effacée."):"Retirer cette impression des listes ?")+'<button class="btn link" type="button" data-fyes="'+esc(id)+'">Oui, retirer</button><button class="btn link" type="button" data-fno="1">Non</button></span>';
  return '<button class="btn link" type="button" data-fask="'+esc(id)+'" title="Pour une impression annulée : elle disparaît des listes">Retirer cette impression</button>';
}
/* a gauche, les impressions ; a droite, l'en-tete de celle choisie et ses mesures hors plan */
function renderImps(loose){
  var g=[[],[],[]],top=$("#imps").scrollTop;
  var item=function(id,title,sub){return '<button class="imp" type="button" data-imp="'+esc(id)+'" aria-current="'+(id===S.exp)+'"><b>'+esc(title)+"</b><small>"+esc(sub)+"</small></button>";};
  S.etat.exports.forEach(function(e){g[nRead(e.id)?1:(pieces(e.id).length?0:2)].push(item(e.id,names(e),e.date+" · "+planState(e.id)));});
  if(loose)g[1].push(item("-","Autres mesures",plural(loose,"cote","cotes")));
  $("#imps").innerHTML=["À mesurer","Déjà mesurées","Sans plan de mesure"].map(function(t,i){return g[i].length?"<h2>"+t+"</h2>"+g[i].join(""):"";}).join("");
  $("#imps").scrollTop=top;
  var id=S.exp,e=exportOf(id),rows=id?otherRows(id):[],h="";
  if(e){
    h='<div class="row"><h2>'+esc(names(e))+'</h2><p class="muted">'+esc(e.date+" · "+(e.filament||e.matiere||"?")+(e.applique?"":" · plugin désactivé"))+"</p>";
    if(e.objets.some(isTestName)&&$$("#groupe option").some(function(o){return o.value===id;}))h+='<button class="btn" type="button" data-tube="'+esc(id)+'">Voir ses 13 cotes</button>';
    h+=forgetHtml(id)+"</div>";
    if(e.proches)h+='<p class="warn">'+"Des pièces étaient trop proches sur le plateau ("+esc(e.proches[1].map(shortName).join(", "))+") : la simulation les a calculées comme une seule. Écarte-les d'au moins "+esc(e.proches[0])+" mm et réexporte.</p>";
    if(!pieces(id).length&&!e.objets.some(isTestName))h+='<p class="muted">'+"Pas de plan pour cette impression. Pas grave : elle est quand même corrigée.</p>";
  }else h='<h2>Autres mesures</h2><p class="muted">Impression sans le plugin, ou absente de la liste.</p>';
  $("#imp-head").innerHTML=h;
  $("#others").innerHTML=rows.length?(e?"<h3>Autres cotes de cette impression</h3>":"")+'<table><thead><tr><th scope="col">Mesure</th><th scope="col">Voulue</th><th scope="col">Moyenne</th><th scope="col">Écart</th><th scope="col">Prise en compte</th><th scope="col"><span hidden>Supprimer</span></th></tr></thead><tbody>'+rows.map(ownRow).join("")+"</tbody></table>":"";
}
$("#imps").addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;openPlan(b.dataset.imp);$('#imps [aria-current=true]').focus();});
$("#imp-head").addEventListener("click",function(e){
  var b=e.target.closest("button");if(!b)return;var d=b.dataset,f=null;
  if(d.tube){S.groupe=d.tube;$("#groupe").value=d.tube;$("#tour-box").open=true;renderTest();$("#tour-box").scrollIntoView();return;}
  if(d.fask){S.forget=d.fask;f="[data-fno]";}
  else if(d.fno){S.forget=null;f="[data-fask]";}
  else if(d.fyes){if(S.busy)return;S.forget=null;delete S.drafts[d.fyes];write({action:"oublier",id_export:d.fyes});}
  renderImps(otherRows("-").length);if(f)$(f,this).focus();
});
$("#others").addEventListener("click",function(e){
  var b=e.target.closest("button");if(!b)return;var n=Number(b.closest("td").dataset.l),r=S.etat.mes_pieces.filter(function(x){return x.ligne===n;})[0];
  S.confirm=b.dataset.del?n:null;
  if(b.dataset.yes&&r&&!S.busy)write({action:"supprimer",ligne:r.ligne,texte:r.texte});
  renderImps(otherRows("-").length);var td=$('td[data-l="'+n+'"]',this);if(td)$(b.dataset.del?"[data-no]":"[data-del]",td).focus();
});

/* ---------- cote libre ---------- */
function renderOwn(wrote){
  var st=S.etat,sel=$("#o-export"),prev=sel.value,first=!sel.options.length;
  var ex=st.exports.filter(function(e){return !e.objets.length||e.objets.some(function(o){return !isTestName(o);});});
  sel.innerHTML=ex.map(function(e){return '<option value="'+esc(e.id)+'">'+esc(exportLabel(e))+"</option>";}).join("")+'<option value="">Imprimée sans le plugin, ou absente de la liste</option>';
  if(!first&&$$("option",sel).some(function(o){return o.value===prev;}))sel.value=prev;
  var mat=$("#o-matiere");if(!mat.options.length)mat.innerHTML=st.matieres.map(function(m){return "<option>"+esc(m)+"</option>";}).join("");
  exportChanged();
  if(wrote==="ajouter_piece"){$$(".o-read").forEach(function(i){i.value="";});$("#own-dev").textContent="";$("#o-r1").focus();}
}
function exportChanged(){
  var id=$("#o-export").value,e=exportOf(id);
  $("#o-noexport").hidden=!!id;
  var objs=e?e.objets.filter(function(o){return !isTestName(o);}):[];
  $("#o-objets").innerHTML=objs.map(function(o){return '<option value="'+esc(o)+'">';}).join("");
  if(objs.length===1&&!$("#o-piece").value)$("#o-piece").value=objs[0];
  if(!id&&!$("#o-date").value)$("#o-date").value=new Date().toISOString().slice(0,10);
}
$("#o-export").addEventListener("change",exportChanged);
$("#free-open").addEventListener("click",function(){var z=$("#free-zone");z.hidden=!z.hidden;if(!z.hidden){if($$("#o-export option").some(function(o){return o.value===S.exp;})){$("#o-export").value=S.exp;exportChanged();}$("#o-export").focus();}});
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

/* ---------- ancien tube de 120 mm ---------- */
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

/* ---------- precision ---------- */
function tile(k,v,s,cls){return '<div class="tile'+(cls?" "+cls:"")+'"><div class="k">'+esc(k)+'</div><div class="v">'+esc(v)+'</div><div class="s">'+esc(s)+"</div></div>";}
var SQUISH_TXT={attente:"pas encore compensé · il faut 2 impressions qui concordent",ecart:"2 dernières hauteurs trop différentes · pas compensé",rien:"négligeable · rien à compenser",trop:"trop pour être compensé · règle le Z offset"};
function squishTile(E){
  if(!E)return tile("Écrasement 1re couche","—","après une hauteur totale mesurée");
  var sub=E.etat==="actif"?"compensé · couches du bas montées de "+fmt(E.leve,2)+" mm":(SQUISH_TXT[E.etat]||"");
  return tile("Écrasement 1re couche",fmt(E.mm,2)+" mm",sub,E.etat==="actif"?"good":(E.etat==="trop"?"bad":""));
}
function filRow(f){
  var from=f.base==="filament"?"Tes mesures : "+plural(f.n,"cote","cotes")+", "+plural(f.impressions,"impression","impressions"):(f.base==="famille"?"Ce que ton "+f.famille+" a appris":"Simulation brute");
  return "<tr"+(f.filament===S.filament?' class="focus"':"")+'><td><button class="btn link" type="button" data-fil="'+esc(f.filament)+'">'+esc(f.filament)+"</button></td><td>"+esc(from)+"</td><td>"+(f.cv_pct!=null?fmt(f.cv_pct,1)+" %":"—")+"</td><td>"+fmt(f.k,2)+"</td></tr>";
}
function renderLearn(){
  var st=S.etat,L=st.apprentissage,F=L.filament,cv=F&&F.cv_pct!=null?fmt(F.cv_pct,1)+" %":"—",intro;
  $("#head-sum").innerHTML=F?esc(F.filament)+" · "+(F.cv_pct!=null?"erreur vérifiée <b>"+cv+"</b>":(F.mesure?"il faut 2 impressions mesurées":"pas encore mesuré")):"";
  $("#cv-v").textContent=cv;$("#cv-v").classList.toggle("good",!!F&&F.cv_pct!=null&&F.cv_pct<F.objectif);
  $("#cv-s").textContent=F?"objectif : moins de "+fmt(F.objectif,0)+" %":"";
  if(!F)intro="Pas encore d'export avec le plugin : rien à apprendre pour l'instant.";
  else if(F.cv_pct!=null)intro="<b>"+esc(F.filament)+"</b> : sur une impression que la simulation n'a jamais vue, elle se trompe d'environ <b>"+cv+" du retrait</b>"+(F.retrait_100?", soit à peu près <b>"+fmt(F.retrait_100*F.cv_pct/100,2)+" mm sur 100 mm</b>":"")+". Chaque nouvelle pièce bien mesurée aide à la faire baisser.";
  else if(F.mesure)intro="<b>"+esc(F.filament)+"</b> : il faut 2 impressions mesurées de ce filament pour vérifier l'erreur. Tes mesures servent déjà.";
  else if(F.base==="famille")intro="<b>"+esc(F.filament)+"</b> n'est pas encore mesuré : le plugin part de ce qu'ont appris les autres filaments "+esc(F.famille)+".";
  else intro="<b>"+esc(F.filament)+"</b> : pas encore de mesure, le plugin part de la simulation brute. Mesure la pièce test pour qu'il apprenne.";
  $("#learn-intro").innerHTML=intro;
  $("#fils").innerHTML=(L.filaments||[]).map(filRow).join("");var fb=$("#fils-box");fb.hidden=fb.previousElementSibling.hidden=!(L.filaments||[]).length;
  $("#tiles").innerHTML=F?tile("Ampleur du retrait",fmt(F.k,2),"± "+fmt(F.sk,2)+" · 1 = la physique seule")
      +tile("Maintien par le plateau",fmt(F.b,2),"0 = aucun · 1 = le bas garde sa forme collée")
      +tile("Retrait en hauteur",fmt(F.kz,2),"± "+fmt(F.skz,2)+" · 1 = la physique seule")+squishTile(F.ecrasement):"";
  $("#report").textContent=F?(F.rapport||[]).join("\n"):"";
  $("#cv-help").hidden=!F;
  $("#advice").innerHTML=L.conseils.length?L.conseils.map(function(a){a=a.replace(/^(Imprimante|Printer) ?: */,"");return "<li>"+esc(a.charAt(0).toUpperCase()+a.slice(1))+"</li>";}).join(""):"<li>"+(L.n_utilisees?"Rien à régler sur l'imprimante d'après tes mesures.":"Le plugin dira ici s'il voit un réglage à changer (largeur du trait, première couche).")+"</li>";
  $("#ignored-box").hidden=!L.n_ignorees;
  $("#ignored-sum").textContent=plural(L.n_ignorees,"mesure mise de côté","mesures mises de côté");
  $("#ignored").innerHTML=L.ignorees.map(function(x){return "<li>mesures.csv, ligne "+esc(x.ligne)+" : "+esc(x.note)+"</li>";}).join("");
}
$("#fils").addEventListener("click",function(e){var b=e.target.closest("[data-fil]");if(b)send({action:"apprendre",vue:b.dataset.fil});});

/* ---------- reglages ---------- */
function renderReset(){
  var n=S.etat.n_lignes_mesurees||0;
  $("#reset-zone").innerHTML=S.reset?'<span class="confirm">'+(n?(n>1?"Effacer tes "+n+" cotes mesurées et repartir de zéro ?":"Effacer ta cote mesurée et repartir de zéro ?"):"Vider mesures.csv et repartir de zéro ?")+'<button class="btn danger" type="button" data-ryes="1">Oui, tout effacer</button><button class="btn link" type="button" data-rno="1">Non</button></span>':'<button class="btn" type="button" data-rask="1">Repartir de zéro…</button>';
}
$("#reset-zone").addEventListener("click",function(e){
  var b=e.target.closest("button");if(!b||S.busy)return;var d=b.dataset;
  S.reset=!!d.rask;renderReset();
  if(d.rask)$("[data-rno]").focus();
  if(d.ryes){S.drafts={};S.planDrafts={};write({action:"repartir_de_zero"});}
});
$("#refresh").addEventListener("click",function(){setStatus("");refresh();});
$("#load-piece").addEventListener("click",function(){setStatus("Envoi de la pièce test à Orca…");send({action:"charger_piece"});});
$("#open-folder").addEventListener("click",function(){send({action:"ouvrir_dossier"});});
$("#lang").addEventListener("change",function(){send({action:"langue",choix:$("#lang").value});});
connect();
})();
</script>
</body></html>
'''
