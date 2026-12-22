"""Guide des mesures en anglais, affiche dans l'onglet quand la langue est l'anglais. Fichier fabrique par
tools/make_guide_module.py a partir de docs/guide_mesures_en.html : ne pas le modifier a la main."""

GUIDE_HTML_EN = r'''<nav class="g-toc" aria-label="Sommaire"><ol><li><a href="#g1">Installing the plugin</a></li><li><a href="#g2">1. The plugin files</a></li><li><a href="#g3">2. The test part, step by step</a></li><li><a href="#g4">3. The Measurements tab</a></li><li><a href="#g5">4. Your own parts: the measuring plan</a></li><li><a href="#g6">5. Reading what the plugin has learned</a></li><li><a href="#g7">6. mesures.csv with LibreOffice Calc (optional)</a></li><li><a href="#g8">7. Frequently asked questions</a></li></ol></nav>
<p class="sub">Version 0.19.0 · How to measure your parts, enter your readings in the <b>IsoForma Measurements</b> tab of Orca and read what the plugin has learned.</p>

<div class="box">
<p><b>In short.</b> The plugin predicts the shrinkage of each part by simulation, without asking you anything. It works without any reading, but <b>your readings are what make it precise</b>: they teach it your filament and your printer, correct its starting values and let it check its own error. You type them in the <b>“IsoForma Measurements”</b> tab, at the top of Orca's main window, and it learns right away. It learns <b>filament by filament</b>, recognising the name of the filament profile in Orca. <b>A single test part per filament</b>: <code>isoforma_piece_test.stl</code>, which the plugin creates by itself (section 2). Measured well, it is enough for a successful first try on your own parts. After that, <b>measure one of your parts from time to time</b>: the plugin draws a measuring plan for it, and each reading refines the simulation.</p>
</div>

<div class="box key">
<p><b>What matters most: the quality of your readings.</b> The simulation learns everything you give it, the good and the bad. Three rules:</p>
<ol>
  <li><b>Take your time to measure.</b> Clean caliper set back to zero, the same gesture every time, without squeezing, and 3 readings per dimension. A rushed reading teaches the plugin an error.</li>
  <li><b>Wait until the part has cooled down: at least 1 hour</b>, off the bed, at the temperature of the room where you measure. A part that is still warm looks bigger, always in the same direction: this is the error that misleads the simulation most.</li>
  <li><b>Keep adding readings from time to time</b>, one of your parts now and then. <b>No need to measure every print</b>: one part measured well from time to time is worth more than many readings taken quickly. The more good readings the simulation has, the more accurate it gets. The <b>“Checked error”</b> figure in the Measurements tab should therefore <b>go down over time</b>. It can go up a little when you measure a new shape, then it comes back down. It never reaches zero: a small part comes from the precision of the caliper.</li>
</ol>
</div>

<h3 class="g-h" id="g1">Installing the plugin</h3>
<ol>
  <li>Close Orca.</li>
  <li>Open Orca's plugin folder, where your other plugins already are: <code>orca_plugins/</code> in Orca's data folder (on Linux, usually <code>~/.config/OrcaSlicer/orca_plugins/</code>).</li>
  <li>Create an <code>orca_thermal</code> folder there if it does not exist, and put <b>only</b> the file <code>orca_thermal.py</code> in it. If an older version is there, replace it. Your readings and what the plugin has learned stay: they are stored apart, in <code>orca_plugins/plugin_data/isoforma/</code> (section 1).</li>
  <li>Start Orca again and turn the plugin on. On first load, Orca installs NumPy by itself (Internet is needed once).</li>
  <li>The <b>“IsoForma Measurements”</b> tab appears at the top of the main window, next to Prepare and Preview. If it does not, raise the number of visible plugin pages: <i>Preferences &gt; General &gt; Plugins</i>, “Visible plugin pages”.</li>
  <li>The first time, Orca may ask whether the plugin is allowed to “create a thread” (<i>requesting permission to create a thread</i>). Answer <b>yes</b>: this is what lets it learn your readings without freezing Orca, and load the test part. Orca remembers your answer.</li>
</ol>
<div class="box"><p><b>Language.</b> The plugin follows Orca's language: French when Orca is in French, English otherwise. To choose yourself, open the <b>Settings</b> section of the tab and change the <b>Language</b> (Automatic, Français, English). Reports, advice, the settings window and this guide follow that choice. The file <code>mesures.csv</code> keeps the same column names in both languages.</p></div>
<div class="box"><p><b>The “readable code” zip is not for installing.</b> It contains the same program, split into separate files so that it can be read. Keep it elsewhere, not in the plugin folder: the file <code>orca_thermal.py</code> already contains everything.</p></div>

<div>
<h3 class="g-h" id="g2">1. The plugin files</h3>
<p>The plugin stores the files it needs by itself in a data folder of its own, apart from the program: <code>orca_plugins/plugin_data/isoforma/</code> in Orca's data folder (on Linux, usually <code>~/.config/OrcaSlicer/orca_plugins/plugin_data/isoforma/</code>). Orca never touches this folder, even when it installs or updates a plugin: your readings stay there from one version to the next. You do not need to open any of them: the Measurements tab does everything.</p>
<table>
  <tr><th style="width:34%">File</th><th>What it is for</th></tr>
  <tr><td class="mono">isoforma_piece_test.stl</td><td>The test part, a single one per filament: a thin-walled 86 mm box around a stepped column (section 2).</td></tr>
  <tr><td class="mono">mesures.csv</td><td>The table of your readings. The Measurements tab writes it for you. You can also open it with LibreOffice Calc (section 6).</td></tr>
  <tr><td class="mono">orca_thermal_journal.json</td><td>What the plugin predicted and corrected at each export. Do not edit: this is how it links your readings to the right export.</td></tr>
  <tr><td class="mono">orca_thermal_plans.json</td><td>The measuring plans of your own parts (last 30 exports), shown in the tab. Do not edit.</td></tr>
  <tr><td class="mono">orca_thermal_rapport.txt</td><td>The last report, also shown at the bottom of the plugin window.</td></tr>
  <tr><td class="mono">measuring_instructions.txt</td><td>A summary of this guide.</td></tr>
</table>
</div>

<h3 class="g-h" id="g3">2. The test part, step by step</h3>
<p><b>Where it comes from.</b> You have nothing to download: on first start, the plugin itself creates the file <code>isoforma_piece_test.stl</code> in its data folder. Usually: on Linux <code>~/.config/OrcaSlicer/orca_plugins/plugin_data/isoforma/</code>, on Windows <code>%APPDATA%\OrcaSlicer\orca_plugins\plugin_data\isoforma\</code> (the AppData folder is hidden), on Mac <code>~/Library/Application Support/OrcaSlicer/orca_plugins/plugin_data/isoforma/</code>. The <b>Settings</b> section of the tab shows the exact path, with an “Open the folder” button.</p>

<p><b>Why this shape.</b> The <b>box</b> teaches thin walls, like your boxes and tubes: a solid part alone is not enough to predict them. The <b>column</b> teaches solid parts and rounds: its 70, 30 and 15 mm rounds, next to straight faces, show how much tighter a round comes out depending on its size. The bottom, the rim of the box and each top surface teach the edges.</p>

<ol>
  <li><b>Load it</b> into Orca: in the IsoForma Measurements tab, <b>Measure</b> section, click <b>“Load the test part into Orca”</b>; it lands on the plate, in the Prepare tab. If sending fails, the plugin opens the part's folder instead (or use the “Open the folder” button in Settings): drag the file into Orca, or import it with <b>File &gt; Import &gt; Import 3MF/STL/STEP…</b> (Ctrl+I). Keep its name: that is how the plugin recognises it.</li>
  <li><b>Choose the filament profile</b> to learn and set things up as usual, with the plugin on.</li>
  <li><b>Export</b>, then <b>print</b>. Remove it when the bed is cold.</li>
  <li><b>Wait at least 1 hour</b> at room temperature before measuring.</li>
  <li><b>Measure</b> with its measuring plan: in the <b>Measure</b> section, choose the print in the list. The plan shows its <b>12 dimensions</b>: the box outside (caliper laid flat, at the height shown) and inside (inside jaws between the box and the 70 mm round), each level of the column (70, 45, 30 and 15 mm), the hole, the bottom, the top and the total height, along X and Y in turn. Click in a row: the drawing shows where to place the caliper. Take up to 3 readings per dimension and note the <b>temperature of the room</b>.</li>
  <li><b>“Save and learn”</b>. The plugin learns right away, and uses it from the next export on.</li>
</ol>

<div class="box">
<p><b>What to expect.</b> Checked on real readings, with a solid stepped part like the column: with no reading at all, the error on another solid part was 30 % of the shrinkage; after this single part, 17 %; with all the readings of several days, 16 %. A single part measured well therefore gives the essential, for a well-tuned machine. The box is there for thin walls, which the column alone learns badly; its benefit is still to be confirmed on more prints. After that, <b>measure one of your parts from time to time</b> (section 4): each reading refines the simulation, especially for shapes the test part does not have.</p>
</div>
<div class="box">
<p><b>Measuring well.</b> Clean caliper, set to zero. Avoid the seam. Always squeeze the same way, without crushing. The average of 3 readings is almost twice as precise as a single one; the plugin also works out your reading precision from it, and takes it into account. A standard 150 mm caliper is enough: the plan only offers what its jaws (about 40 mm) can reach.</p>
<p><b>Very bottom</b>: caliper laid flat directly on the table. <b>Just above the bottom</b> and <b>just under the top</b>: the thin tip of the jaws, 1 or 2 mm from the edge, without touching the edge itself. <b>Very top</b>: the top of the jaws flush with the edge. The measuring plan says for each dimension where to place the caliper. With the jaws laid flat, the caliper always reads the widest place it touches: the plugin knows this and takes it into account.</p>
<p><b>Temperature</b>: a part measured at 26 °C instead of 20 °C looks larger by about 12 % of its shrinkage. An indoor thermometer is enough, the plugin makes the correction.</p>
</div>

<div class="box">
<p><b>Why measure the edges?</b> <b>At the very top</b>, the top layer is filled with tight lines that overlap the outer wall a little (Orca's “overlap” setting) and push it outwards. The push is strong where solid infill touches the outer wall directly (a single wall, as on the top layer), weak behind an inner wall, almost none behind two: the plugin counts the walls at each place and pulls the wall in by that amount. In addition, the last millimetres under the top come out a little wider than the rest, even where there is no solid layer: the plugin learns this overhang from the “very top” reading and pulls the top in along a smooth curve, over about 3.5 mm. <b>At the very bottom</b>, the first millimetres above the bed come out wider (the foot of the part): the plugin learns this overhang from the reading taken flat on the table and pulls it in along a smooth curve, without a step. The very first layer is not touched: Orca's elephant foot compensation takes care of it.</p>
</div>

<div class="box">
<p><b>One Orca profile per filament.</b> The plugin recognises your filament by the name of its filament profile in Orca. Give a profile of its own to each filament that does not behave like the others: wood PLA, silk PLA, matte PLA… Otherwise, their readings get mixed with those of your normal PLA. A profile that has never been measured learns its own value from its first measured print. Until then, its starting point depends on its material:</p>
<ul>
  <li><b>The material is written in the type or the name</b> of the profile, even stuck to another word (“PLA wood”, “PLAWOOD”, “PLAnatural”), <b>and you have already measured it</b> with another profile: it starts from what this material has learned (about 85 % of the correction), with a wider margin.</li>
  <li><b>Material never measured</b>: it starts from the raw simulation. A material never uses what another one has learned.</li>
  <li><b>Fibre-filled versions</b> (CF, GF) and the different nylons (PA6, PA12) count as separate materials: they do not shrink the same way at all.</li>
</ul>
<p><b>The bed.</b> While a filament is being learned, keep the same bed setting for the whole print (for PLA, 55 to 60 °C): the bed hold that is learned depends on this setting.</p>
<p><b>Squareness between X and Y</b> is assumed to be set in Klipper (skew calibration, <code>SET_SKEW</code>). The plugin does not compensate it.</p>
</div>

<h3 class="g-h" id="g4">3. The Measurements tab</h3>
<p>Open the <b>“IsoForma Measurements”</b> tab at the top of Orca's window. It has four sections, at the top of the page:</p>
<ul>
  <li><b>Measure</b>: the list of your prints on the left; on the right, the dimensions of the one you choose, to type, correct or delete, with the drawing right next to them. This is also where you load the test part.</li>
  <li><b>Precision</b>: the “Checked error”, what each filament has learned and what the plugin has seen on your printer.</li>
  <li><b>Guide</b>: this guide.</li>
  <li><b>Settings</b>: the language, the folder of your files and “Start from scratch”.</li>
</ul>
<h4>Measuring, step by step</h4>
<p>The steps are the same for the test part and for your own parts.</p>
<ol>
  <li><b>On the left</b>, click the print to measure. Those waiting for their readings are at the top, the others below; the most recent one is offered first.</li>
  <li><b>Click in a box</b>: the drawing, on the right, shows the section and where to place the caliper, and the text above says how. Prefer to see a single dimension? Click <b>“One at a time”</b>.</li>
  <li><b>Type your readings</b>, with a comma or a point. The <b>Deviation</b> column fills in right away. “typing mistake?” shows up if a reading is very far from the intended dimension, “readings far apart” if your 3 readings do not agree.</li>
  <li><b>Temperature</b>: that of the room when you measure (your workshop's if the part has been there for 1 hour).</li>
  <li><b>“Save and learn”</b>. The button turns <b>green</b>, “✓ Sent to the simulation”: your readings are saved and learned. It goes back to normal as soon as you type something else. You can save some of the dimensions and complete them later. Each dimension that is used carries a ✓; a dimension set aside says so, with the reason.</li>
</ol>
<p>The total height is compared with the height really sliced by Orca, not with that of the model: a 40 mm part sliced in 0.24 mm layers ends at 40.08 mm. The tab writes it under the dimension, and the deviation is counted from there.</p>
<p><b>First layer squish.</b> The total height also tells how much your first layer is squished: the part comes out shorter than the sliced height, by the same amount whatever its size. When the last 2 measured prints of a filament give the same squish, within 0.04 mm, the plugin raises the layers above the first one by that amount, little by little over the first millimetres, with the matching material. The first layer stays squished for adhesion, and the part comes out at the sliced height. The X and Y lines do not change. If you adjust the Z offset, the next heights no longer agree: the plugin stops making up for it until 2 new prints agree. Beyond 0.30 mm, it does not make up for it and advises you to adjust the Z offset. To land exactly on the model height, also turn on <b>“Precise Z height”</b> in Orca (Process, Quality tab, Precision group, in Advanced mode): without it, the part stops at the nearest layer (40.08 mm for 40). Orca calls it experimental and advises against using it with a prime tower. The tab shows the squish in the <b>“First layer squish”</b> box.</p>
<p>The <b>Precision</b> section is updated at each save, with the same text as the report (section 5). If LibreOffice Calc has the file <code>mesures.csv</code> open, the tab refuses to write, so as not to lose what you typed there: close Calc, or click “Save anyway”.</p>

<p><b>A cancelled print</b> (exported, started then stopped) stays in the list waiting for its readings: choose it in <b>Measure</b>, click <b>“Remove this print”</b> at the top right, then confirm. Its dimensions to fill in and its plan disappear; if you had already typed readings for this print, the confirmation tells you how many will be deleted.</p>
<p><b>A reading to delete</b>: click the bin at the end of its line, then confirm.</p>
<p><b>“Start from scratch”</b>, in Settings: after a big change on your printer (bed, nozzle, another machine), this button deletes all your readings, after confirmation. Learning starts again from physics alone. As a precaution, the old file is kept in the plugin's data folder under a dated name (<code>mesures_avant_2026-12-06_1652.csv</code> for example): the plugin no longer reads it, you can delete it yourself. Your prints and their measuring plans stay in the lists.</p>

<h3 class="g-h" id="g5">4. Your own parts: the measuring plan</h3>
<p>At each export, the plugin examines each of your parts layer by layer, like a scan along the Z axis. It looks for places that can be measured with a caliper: walls that are straight over at least 4 mm of height, close enough to an edge for the jaws (38 mm at most), round or rectangular holes open at the top or bottom (15 mm deep at most for the inside jaws), widths under 150 mm, and the total height when the top is flat and the jaws can reach it (the top at most 38 mm from the edge of the part). Among them, it chooses <b>8 dimensions at most</b> (12 for the test part). It always takes <b>one at the very bottom</b> (part and caliper laid flat on the table) and <b>one at the very top</b> (jaws flush with the top), because these two places almost always stick out a little and can be measured without looking for a height. The other places go to the straight zones of the part and to the total height, where the simulation says it will learn the most. On a round, the plugin knows that the jaws rest on the small flats of the outline (a printed round is made of straight segments) and removes the 0.01 to 0.02 mm this loses by itself: you have nothing to correct.</p>
<p><b>Several parts on the bed.</b> Each different part has its own plan, with its own dimensions and its own sections. Several identical copies of the same model have only one plan: measure any one of them. A part with no place that a caliper can measure (very organic shape, all angles) has no plan, and the export report says so; it is still corrected like the others. <b>That is no problem</b>: you will measure another of your parts another time.</p>
<p><b>Leave at least 3 mm between parts.</b> The simulation cuts the bed into small cubes of 1 to 2 mm: two parts closer than that touch each other in the calculation, which takes them for a single one. The export report and the tab warn you when this happens, and say how far apart to move them.</p>
<p><b>Main dimensions and large parts.</b> The plan always offers the dimensions you would measure by instinct, marked “Main dimension of the part”: the largest diameter or width (in X and in Y if they differ), the total height and the largest hole. A part too wide to put the jaws on its side is measured <b>from above</b>: the caliper beam laid across the part, the jaws lowered on either side. If a wider part sticks out above, the plan says to measure it <b>from below</b>, part flipped over. Support layers slipped between two layers of the part do not spoil the choice of dimensions.</p>
<p><b>Just above the bottom, just under the top.</b> Next to the dimension at the very bottom and the one at the very top, the plan asks for two more, in the same direction: one <b>1 to 2 mm above the table</b> and one <b>1 to 2 mm under the top</b>. Take them with the thin tip of the jaws, without touching the edge itself. The edge and the zone right next to it do not behave the same: the edge often sticks out, while the neighbouring zone can be pulled in (under a top surface bridged over the infill, for example). With these two readings, the plugin corrects each zone separately, more or less. As long as you have not measured them, it keeps its usual correction.</p>
<p><b>Rounds.</b> A printed round comes out a little smaller than intended, and the more so the smaller it is: the hot filament, laid under tension along a curve, pulls towards the centre of the curve. On the parts measured so far, a 15 mm round loses about 0.11 mm on its diameter, a 40 mm round 0.04 mm, a 120 mm round almost nothing, while straight faces come out right. The plugin learns this as soon as you measure a round, then moves each curved wall away from the centre of its curve by what is needed. Straight faces and corners do not move. To learn it well, measure a part that has rounds of different sizes and at least one straight face. A round or a hole <b>smaller than the smallest outer round you have measured</b> (15 mm as long as you have not measured a smaller one) gets the correction of that round, no more: the law is only checked on the sizes measured. If you measure a smaller outer round one day, the limit goes down by itself. A measured hole does not lower it: a small hole tightens less than the law says, most likely because its wall is held by the material all around it.</p>
<p><b>The check.</b> After correcting the G-code, the plugin checks layer by layer that the laid material and the place of the part have barely changed. A layer outside the limits stays as it was and the rest of the part is corrected; the report says which ones. Everything is refused only if more than 40 layers have a problem.</p>

<h4>Reading the drawing</h4>
<ul>
  <li><b>Front view</b> (top): the faithful silhouette of the part, layer by layer (separate feet or tips stay separate). Each dash-dot line carries the letter of a dimension and shows at what height to measure it. The one you are measuring is in colour.</li>
  <li><b>Section</b> (below): the part seen from above at that height, front of the printer at the bottom. The two small coloured blocks are the caliper jaws, where you have to place them. A small hole is circled so you can spot it.</li>
  <li><b>Click in a row</b> of the table: the drawing switches to that dimension, and the text says where to place the caliper and what this dimension teaches the plugin.</li>
</ul>
<h4>Filling it in</h4>
<ol>
  <li>In <b>Measure</b>, choose the print, and the part if there are several (the last 12 exports).</li>
  <li>Check the <b>intended dimension</b>: it is read from the G-code. If your 3D model says otherwise, correct it.</li>
  <li>Type your readings and the temperature, then <b>“Save and learn”</b>.</li>
</ol>
<ul>
  <li>A dimension of the plan that you cannot measure: leave it empty, the others are still useful.</li>
  <li>For another dimension, measured wherever you like: the <b>“Add a free dimension”</b> button, at the top of <b>Measure</b>. Give the height above the bed, the direction (X, Y, other direction, or total height), outside or hole, the measured shape and the intended dimension. If you measure the diameter of a round (cylinder, round hole), choose <b>Measured shape: Round (diameter)</b>: the plugin then knows that this reading tells it about the tightening of rounds, and the word “round” is written in the note. A dimension typed here 1 or 2 mm under a top surface (or above the bottom) is recognised as a reading “right next to the edge”: just give its height, for example 10.8 mm for a top at 12 mm. This way you can measure a part that is already printed, without printing it again.</li>
  <li>A part smaller than 50 mm teaches little: its shrinkage is smaller than the precision of a caliper.</li>
  <li>A part printed without the plugin counts too.</li>
</ul>

<h3 class="g-h" id="g6">5. Reading what the plugin has learned</h3>
<p>The report (at the bottom of the plugin window, and in the <b>Precision</b> section of the tab) starts with the learning section, for the filament chosen in Orca. Real example: two test parts in PLA.</p>
<div class="report">Learning: 25 reading(s) used, precision of your readings 0.020 mm, remaining scatter
  from one reading to the next 0.040 mm.
  PLA GENERIC Tetris (PLA family): 24 width(s), 1 height(s), 2 print(s)
    shrinkage strength   1.21 +/- 0.09   (1 = physics alone)
    bed hold             -0.04 +/- 0.05   (0 = none, 1 = the bottom keeps its stuck shape)
    height shrinkage     1.06 +/- 0.51
    remaining error on your readings: 6 % of the shrinkage (of which 3 % is reading precision)
    prediction uncertainty: +/- 6 % of the shrinkage
    check on 2 print(s) left out: error 13 % of the shrinkage -&gt; goal &lt; 10 % not reached yet
    first layer squish: 0.15 mm, the same on the last 2 prints: made up for, the layers
      above the first one are raised by 0.15 mm (the first one stays squished for adhesion).
  measuring temperature taken into account on 25 line(s) (up to 0.012 mm of correction)
  Printer: where solid infill touches the outer wall directly (a single wall, as on the top
    layer), it pushes it by 1.40 times its overlap (± 0.29, learned from 4 top reading(s));
    behind an inner wall, it does not push it (from 2 reading(s)). The plugin pulls in only
    the layers concerned, by that amount.
  Printer: the bottom of the part (first millimetres above the bed) sticks out by 0.12 mm
    per side (± 0.02, learned from 4 bottom reading(s), caliper laid flat): the plugin pulls
    it in along a smooth curve that fades out around 3.5 mm high. The first layer is still
    handled by Orca's elephant foot compensation.
  Printer: the top of the part (last millimetres under the top surface) sticks out by
    0.06 mm per side (± 0.01, learned from 6 top reading(s)): the plugin pulls it in along a
    smooth curve that fades out around 3.5 mm below the top.
  mesures.csv line 11: height of an older print: only the last measured part counts for the
    first layer (the Z offset may have been adjusted since). Nothing to delete.</div>
<div>
<p>If you then export with a profile that has never been measured, for example “Wood PLA”, the top of the report becomes (made-up example):</p>
<div class="report">  Wood PLA (PLA family): not measured yet; starting point taken from the other measured
    PLA filaments: strength 1.15 +/- 0.17, bed hold 0.00, height shrinkage 1.07.
  other filaments learned: PLA GENERIC Tetris (strength 1.17)</div>
</div>
<table>
  <tr><th style="width:30%">Line</th><th>What it means</th></tr>
  <tr><td>remaining scatter from one reading to the next</td><td>What changes from one reading to the next without the calculation explaining it. Two prints never come out exactly the same: the plugin gives each one its own small overall offset, so as not to mistake it for an error to correct.</td></tr>
  <tr><td>shrinkage strength</td><td>Multiplies the shrinkage calculated by the simulation. 1.21: this filament shrinks 21 % more than predicted.</td></tr>
  <tr><td>bed hold</td><td>Share of its “stuck” shape that the bottom of the part keeps once removed. 0: none, 1: all of it.</td></tr>
  <tr><td>height shrinkage</td><td>Same idea for the height. It is hard to read from a single part height: parts of different heights refine it.</td></tr>
  <tr><td>remaining error</td><td>What the calculation does not explain in your readings, as a percentage of the shrinkage. The “reading precision” share comes from the caliper.</td></tr>
  <tr><td>uncertainty</td><td>Margin on the prediction of a new part, as seen by the calculation. It also includes the normal variation from one print to the next.</td></tr>
  <tr><td>check</td><td>The honest test: each print is predicted by a learning run made without it. This is the figure that must get under 10 %. At least 2 measured prints of the same filament are needed. <b>It goes down as you add readings</b>; it can go up a little after a new shape, then comes back down.</td></tr>
  <tr><td>not measured yet</td><td>The chosen filament has no reading yet: it starts from the other filaments of the same material, or, if there are none, from the raw simulation. The margin (+/-) is wider.</td></tr>
  <tr><td>X-Y compensation done twice</td><td>The plugin already corrects shrinkage. If an X-Y hole or contour compensation is also set in Orca, the part is corrected twice: it tells you to set it back to 0. If your readings show a real line width error, it gives you the values to set instead.</td></tr>
  <tr><td>first layer squish</td><td>How much shorter the part comes out than the height sliced by Orca, because of the squished first layer. Made up for when the last 2 measured prints give the same, within 0.04 mm: the layers above the first one are raised by that amount. Beyond 0.30 mm, change the Z offset by 0.05 mm at a time. For the strength and the rest, only the height of the last measured part counts (older ones are marked “set aside”).</td></tr>
  <tr><td>solid infill</td><td>By how much solid infill pushes the outer wall, in shares of its overlap: one value where it touches it directly (learned on the top of the test part, 0.5 at the start), another, smaller one behind an inner wall. The plugin pulls these layers in by that amount.</td></tr>
  <tr><td>bottom of the part</td><td>The overhang of the first millimetres above the bed, learned from the reading taken flat on the table. The plugin pulls it in along a smooth curve.</td></tr>
  <tr><td>top of the part</td><td>The overhang of the last millimetres under each top surface (the top of the part, but also a step or a ledge), learned from the “very top” reading. The plugin pulls it in along a smooth curve.</td></tr>
  <tr><td>rounds</td><td>How much rounds tighten: the smaller the round, the more it loses. The plugin moves each curved wall away from the centre of its curve by that amount.</td></tr>
  <tr><td>axis stretch</td><td>It compensates it itself, assuming your axes are set to their theoretical value.</td></tr>
  <tr><td>measuring temperature</td><td>The report says on how many lines it was taken into account, and reminds you to note it when it is missing.</td></tr>
</table>

<h3 class="g-h" id="g7">6. mesures.csv with LibreOffice Calc (optional)</h3>
<p>The Measurements tab is enough. If you prefer a spreadsheet, or to correct many lines at once:</p>
<ul>
  <li><b>Open</b>: double-click <code>mesures.csv</code>. In the import window, keep <b>Unicode (UTF-8)</b> and only the <b>Semicolon</b> box ticked.</li>
  <li><b>Save</b>: Ctrl+S, then <b>“Use Text CSV Format”</b> (UTF-8, semicolon). <b>Close the file</b> afterwards: as long as Calc has it open, the tab refuses to write.</li>
</ul>
<p>The column names are in French and are the same whatever the language of the plugin.</p>
<table class="cols">
  <tr><th style="width:24%">Column</th><th>What to put in it</th></tr>
  <tr><td>date</td><td>Date of the print (05/12/2026 or 2026-12-05, time optional). Only used when id_export is empty.</td></tr>
  <tr><td>matiere</td><td>Material: PLA, PETG, ABS, ASA, TPU… The same as in Orca.</td></tr>
  <tr><td>piece</td><td>Name of the object in Orca, or part of the name.</td></tr>
  <tr><td>hauteur_mm</td><td>Height of the reading above the bed. Empty for a total height.</td></tr>
  <tr><td>sens</td><td>Direction. <b>X</b> or <b>Y</b>: along a printer axis. <b>D</b>: diameter or other direction. <b>Z</b>: total height of the part.</td></tr>
  <tr><td>cote</td><td><b>ext</b>: outside width. <b>int</b>: hole or inside width.</td></tr>
  <tr><td>cote_voulue_mm</td><td>The dimension of the 3D model.</td></tr>
  <tr><td>mesure_1_mm to _3</td><td>Your caliper readings. One is enough, three is better.</td></tr>
  <tr><td>temp_mesure_c</td><td>Temperature of the room where you measure, in °C. Empty: the workshop temperature set in the plugin window.</td></tr>
  <tr><td>avec_plugin</td><td>oui (yes) / non (no): was the part printed with the compensation? Only useful when id_export is empty.</td></tr>
  <tr><td>remarque</td><td>Free note. For the test part, the measuring instruction is already there. For a dimension outside a plan, the word “round”, “cylinder” or “diameter” tells the plugin that the reading was taken on a round.</td></tr>
  <tr><td>id_export</td><td>Filled in by the plugin, do not edit. It links the line to the exact export.</td></tr>
  <tr><td>filament</td><td>Name of the filament profile in Orca. For your own parts, optional: it separates two filaments of the same material.</td></tr>
  <tr><td>plan</td><td>Letter of the dimension in the measuring plan (A, B, C…), filled in by the plugin. Do not edit.</td></tr>
</table>

<h3 class="g-h" id="g8">7. Frequently asked questions</h3>
<h4>A dimension is “set aside”</h4>
<p>The reason is written under the dimension. Often a typing mistake, a reading on the seam, or a reading very far from all the others. Correct it or delete it. “not found in the log”: the part was exported without the plugin, or its export was deleted from the log.</p>
<h4>The report tells me to change the Z offset</h4>
<p>Only if your part comes out more than 0.30 mm too short or too tall: then it is a setting to fix, not a wanted squish. Change it by 0.05 mm at a time in Klipper, then measure the height of the next print. Below 0.30 mm, the plugin makes up for the squish of your first layer itself (section 3). Nothing to delete.</p>
<h4>I adjusted the Z offset, or changed the bed</h4>
<p>Measure the total height of your next 2 prints. The first one is still made up for with the old squish; as soon as its height no longer agrees with the previous one, the plugin stops making up for it, and starts again when 2 new prints give the same squish.</p>
<h4>Should I delete my old readings when the plugin is updated?</h4>
<p>No. The plugin log keeps what each export really applied, and each reading is compared with what was printed that time, even by an older version. A new version simply reads all your readings again with its improved calculation.</p>
<h4>The “very bottom” and “very top” boxes are hard to measure</h4>
<p>Just lay the jaws flat: at the very bottom, the caliper on the table; at the very top, the top of the jaws flush with the rim. They read the widest place they touch, and that is what the plugin expects: it works out which layer you read by itself. If the edge comes out narrower than the wall right next to it, you read the width of the wall: type it anyway.</p>
<h4>My hole readings are not precise</h4>
<p>That is normal: the inside jaws of a caliper are awkward, and the reading comes out too small as soon as they are not exactly on the diameter. The plugin listens less to hole readings than to outside readings (it gives them about 0.04 mm of extra uncertainty). Type what you read, without chasing the hundredth.</p>
<h4>My axes were tuned by measuring a printed part</h4>
<p>Put the theoretical value of rotation_distance back (40 for a GT2 belt and a 20-tooth pulley, the screw lead for a leadscrew). Otherwise, part of the plastic's shrinkage is hidden in this setting, and the plugin would compensate twice.</p>
<h4>I change rotation_distance in Klipper, the nozzle, the bed or the machine</h4>
<p>The old readings describe the old machine: <b>“Start from scratch”</b> button in Settings (section 3). To remove only a few: the bin at the end of their line, in <b>Measure</b>.</p>
<h4>I cancelled a print: it is still waiting for its readings</h4>
<p>In <b>Measure</b>, click “Remove this print”, then confirm (section 3). The calculation is not affected.</p>
<h4>Can measuring a lot throw the plugin off?</h4>
<p>No: the more readings it has, the surer it is. It works out your reading precision, does not mistake the normal difference between two prints for an error, and sets aside a reading that is clearly off. Random errors cancel out. What can mislead it is an error <b>always in the same direction</b>: always squeezing too hard, measuring a part that is still warm, a caliper not set back to zero. Keep the same gestures, and do wait 1 hour.</p>
<h4>Do I have to measure every part?</h4>
<p>No. Once a filament is learned with the test part, the plugin uses it for all the parts printed with that profile. A measuring plan filled in from time to time refines the simulation, especially for shapes the test part does not have.</p>
<h4>I renamed my filament profile</h4>
<p>The plugin sees it as a new filament: it starts again from what its material has learned, so from most of the correction. Put the old name back to recover all the learning.</p>
<h4>What about supports?</h4>
<p>The plugin sees them in the G-code. It counts the heat they bring and their contact: where a support that goes down to the bed touches the part, it holds it, like the bed. But it does not compute them like the part, since you remove them: they simply follow the correction to stay underneath. A part without supports comes out exactly as before. No part with supports has been measured yet: if you print one, its readings are welcome.</p>
<h4>And without any reading?</h4>
<p>The plugin still works, with physics alone and expansion values taken from scientific papers. The strength can then be off by 20 to 30 %. As soon as one filament is learned, the other filaments of the same material benefit: another PLA starts from almost all of its correction. Another material starts from the raw simulation.</p>
<h4>Which materials does the plugin know?</h4>
<p>PLA, PETG, PCTG, ABS, ASA, HIPS, PC, nylon (PA6, PA12), polypropylene (PP), TPU, and their versions filled with carbon or glass fibres (PLA, PETG, ABS, ASA, PC, nylon, PP). The plugin reads the material in the type of your filament profile, even stuck to another word (“PLAWOOD”), otherwise in the name of the profile. If the export report says “unknown material”, choose it in the settings window.</p>
<h4>Nylon and polypropylene: what changes?</h4>
<p>These two materials harden by crystallising, and crystallisation makes them shrink further: 1.5 to 2.5 % in total, against 0.4 % for PLA. The plugin follows the crystallisation of each zone of the part during cooling. Its starting values come from papers, not from your parts: print and measure the test part with this filament before an important part. For nylon, measure within an hour after printing: it then swells by 0.5 to 1.5 % as it takes moisture from the air, and the plugin compensates the dry part.</p>
<h4>Fibre-filled materials: what changes?</h4>
<p>The fibres lie down in the direction in which the filament is laid. The material shrinks little in that direction and about three times more across it. The plugin therefore looks at the direction of each line: an outline followed by walls shrinks less than the infill. As for nylon, the starting values should be adjusted with the test part.</p>'''
