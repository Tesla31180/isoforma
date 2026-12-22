"""Guide des mesures affiche dans l'onglet (volet « Guide des mesures »). Fichier fabrique par
tools/make_guide_module.py a partir de docs/guide_mesures.html : ne pas le modifier a la main."""

GUIDE_HTML = r'''<nav class="g-toc" aria-label="Sommaire"><ol><li><a href="#g1">Installer le plugin</a></li><li><a href="#g2">1. Les fichiers du plugin</a></li><li><a href="#g3">2. La pièce test, étape par étape</a></li><li><a href="#g4">3. L'onglet Mesures</a></li><li><a href="#g5">4. Tes propres pièces : le plan de mesure</a></li><li><a href="#g6">5. Lire ce que le plugin a appris</a></li><li><a href="#g7">6. mesures.csv avec LibreOffice Calc (facultatif)</a></li><li><a href="#g8">7. Questions fréquentes</a></li></ol></nav>
<p class="sub">Version 0.19.0 · Comment mesurer tes pièces, taper tes mesures dans l'onglet <b>IsoForma Mesures</b> d'Orca et lire ce que le plugin a appris.</p>

<div class="box">
<p><b>En bref.</b> Le plugin prévoit le retrait de chaque pièce par simulation, sans rien te demander. Il marche sans aucune mesure, mais <b>ce sont tes mesures qui le rendent précis</b> : elles lui apprennent ton filament et ton imprimante, corrigent ses valeurs de départ et lui permettent de vérifier lui-même son erreur. Tu les tapes dans l'onglet <b>« IsoForma Mesures »</b>, en haut de la fenêtre principale d'Orca, et il apprend tout de suite, <b>filament par filament</b> (il reconnaît le nom du profil de filament dans Orca). <b>Une seule pièce test par filament</b> : <code>isoforma_piece_test.stl</code>, que le plugin crée lui-même (partie 2). Bien mesurée, elle suffit pour un premier essai réussi sur tes propres pièces. Ensuite, <b>mesure une de tes pièces de temps en temps</b> : le plugin dessine pour elle un plan de mesure, et chaque mesure affine la simulation.</p>
</div>

<div class="box key">
<p><b>Ce qui compte le plus : la qualité de tes mesures.</b> La simulation apprend tout ce que tu lui donnes, le bon comme le mauvais. Trois règles :</p>
<ol>
  <li><b>Prends ton temps pour mesurer.</b> Pied à coulisse propre et remis à zéro, le même geste à chaque fois, sans écraser, et 3 lectures par cote. Une mesure bâclée apprend une erreur au plugin.</li>
  <li><b>Attends que la pièce ait refroidi : au moins 1 heure</b>, décollée du plateau, à la température de la pièce où tu mesures. Une pièce encore tiède paraît plus grande, toujours dans le même sens : c'est l'erreur qui trompe le plus la simulation.</li>
  <li><b>Continue d'ajouter des mesures de temps en temps</b>, une de tes pièces de temps à autre. <b>Pas besoin de mesurer chaque impression</b> : une pièce bien mesurée de temps en temps vaut mieux que beaucoup de mesures faites vite. Plus la simulation a de bonnes mesures, plus elle est juste. Le chiffre <b>« Erreur vérifiée »</b> de l'onglet doit donc <b>baisser avec le temps</b>. Il peut remonter un peu quand tu mesures une forme nouvelle, puis il redescend. Il ne tombe jamais à zéro : une petite part vient de la précision du pied à coulisse.</li>
</ol>
</div>

<h3 class="g-h" id="g1">Installer le plugin</h3>
<ol>
  <li>Ferme Orca.</li>
  <li>Ouvre le dossier des plugins d'Orca, là où sont déjà tes autres plugins : <code>orca_plugins/</code> dans le dossier de données d'Orca (sous Linux, en général <code>~/.config/OrcaSlicer/orca_plugins/</code>).</li>
  <li>Crée-y un dossier <code>orca_thermal</code> s'il n'existe pas, et mets dedans <b>uniquement</b> le fichier <code>orca_thermal.py</code>. Si une ancienne version s'y trouve, remplace-la. Tes mesures et ce que le plugin a appris restent : ils sont rangés à part, dans <code>orca_plugins/plugin_data/isoforma/</code> (partie 1).</li>
  <li>Relance Orca et active le plugin. Au premier chargement, Orca installe NumPy tout seul (il faut Internet une fois).</li>
  <li>L'onglet <b>« IsoForma Mesures »</b> apparaît en haut de la fenêtre principale, à côté de Préparer et Aperçu. S'il n'apparaît pas, augmente le nombre de pages de plugins visibles : <i>Préférences &gt; Général &gt; Plugins</i>, « Visible plugin pages ».</li>
  <li>La première fois, Orca peut demander si le plugin a le droit de « créer un thread » (<i>requesting permission to create a thread</i>). Réponds <b>oui</b> : c'est ce qui lui permet d'apprendre tes mesures sans bloquer Orca, et de charger la pièce test. Orca retient ta réponse.</li>
</ol>
<div class="box"><p><b>Langue.</b> Le plugin suit la langue d'Orca : français quand Orca est en français, anglais sinon. Pour choisir toi-même, ouvre la partie <b>Réglages</b> de l'onglet et change la <b>Langue</b> (Automatique, Français, English). Les rapports, les conseils, la fenêtre de réglages et ce guide suivent ce choix. Le fichier <code>mesures.csv</code> garde les mêmes noms de colonnes dans les deux langues.</p></div>
<div class="box"><p><b>Le zip « code lisible » ne s'installe pas.</b> Il contient le même programme, découpé en fichiers séparés pour pouvoir le lire. Garde-le ailleurs, pas dans le dossier des plugins : le fichier <code>orca_thermal.py</code> contient déjà tout.</p></div>

<div>
<h3 class="g-h" id="g2">1. Les fichiers du plugin</h3>
<p>Le plugin range tout seul les fichiers dont il a besoin dans un dossier de données à lui, à part du programme : <code>orca_plugins/plugin_data/isoforma/</code> dans le dossier de données d'Orca (sous Linux, en général <code>~/.config/OrcaSlicer/orca_plugins/plugin_data/isoforma/</code>). Orca ne touche jamais à ce dossier, même quand il installe ou met à jour un plugin : tes mesures y restent d'une version à l'autre. Tu n'as besoin d'en ouvrir aucun : l'onglet Mesures fait tout.</p>
<table>
  <tr><th style="width:34%">Fichier</th><th>À quoi il sert</th></tr>
  <tr><td class="mono">isoforma_piece_test.stl</td><td>La pièce test, une seule par filament : une boîte à paroi fine de 86 mm autour d'une colonne à étages (partie 2).</td></tr>
  <tr><td class="mono">mesures.csv</td><td>Le tableau de tes mesures. L'onglet Mesures l'écrit pour toi. Tu peux aussi l'ouvrir avec LibreOffice Calc (partie 6).</td></tr>
  <tr><td class="mono">orca_thermal_journal.json</td><td>Ce que le plugin a prévu et corrigé à chaque export. Ne pas modifier : c'est grâce à lui qu'il relie tes mesures au bon export.</td></tr>
  <tr><td class="mono">orca_thermal_plans.json</td><td>Les plans de mesure de tes propres pièces (30 derniers exports), affichés dans l'onglet. Ne pas modifier.</td></tr>
  <tr><td class="mono">orca_thermal_rapport.txt</td><td>Le dernier rapport, aussi affiché en bas de la fenêtre du plugin.</td></tr>
  <tr><td class="mono">mode_d_emploi_mesures.txt</td><td>Un résumé de ce guide.</td></tr>
</table>
</div>

<h3 class="g-h" id="g3">2. La pièce test, étape par étape</h3>
<p><b>D'où elle sort.</b> Tu n'as rien à télécharger : au premier lancement, le plugin crée lui-même le fichier <code>isoforma_piece_test.stl</code> dans son dossier de données. En général : sous Linux <code>~/.config/OrcaSlicer/orca_plugins/plugin_data/isoforma/</code>, sous Windows <code>%APPDATA%\OrcaSlicer\orca_plugins\plugin_data\isoforma\</code> (le dossier AppData est caché), sur Mac <code>~/Library/Application Support/OrcaSlicer/orca_plugins/plugin_data/isoforma/</code>. La partie <b>Réglages</b> de l'onglet affiche le chemin exact, avec un bouton « Ouvrir le dossier ».</p>

<p><b>Pourquoi cette forme.</b> La <b>boîte</b> apprend les parois fines, comme tes boîtes et tes tubes : une pièce pleine seule ne suffit pas à les prévoir. La <b>colonne</b> apprend les pièces pleines et les ronds : ses ronds de 70, 30 et 15 mm, à côté de faces droites, montrent de combien un rond sort plus serré selon sa taille. Le bas, le bord de la boîte et chaque dessus apprennent les bords.</p>

<ol>
  <li><b>Charge-la</b> dans Orca : dans l'onglet IsoForma Mesures, partie <b>Mesurer</b>, clique sur <b>« Charger la pièce test dans Orca »</b> ; elle arrive sur le plateau, dans l'onglet Préparer. Si l'envoi échoue, le plugin ouvre le dossier de la pièce à la place (ou bouton « Ouvrir le dossier » dans Réglages) : glisse le fichier dans Orca, ou importe-le avec <b>Fichier &gt; Importer &gt; Importer 3MF/STL/STEP…</b> (Ctrl+I). Garde son nom : c'est grâce à lui que le plugin la reconnaît.</li>
  <li><b>Choisis le profil de filament</b> à apprendre et règle comme d'habitude, avec le plugin actif.</li>
  <li><b>Exporte</b>, puis <b>imprime</b>. Décolle-la quand le plateau est froid.</li>
  <li><b>Attends au moins 1 heure</b> à la température de la pièce avant de mesurer.</li>
  <li><b>Mesure</b> avec son plan de mesure : dans la partie <b>Mesurer</b>, choisis l'impression dans la liste. Le plan montre ses <b>12 cotes</b> : la boîte dehors (pied à coulisse à plat, à la hauteur indiquée) et dedans (becs intérieurs entre la boîte et le rond de 70 mm), chaque étage de la colonne (70, 45, 30 et 15 mm), le trou, le bas, le haut et la hauteur totale, en X et en Y tour à tour. Clique dans une ligne : le dessin montre où poser le pied à coulisse. Fais jusqu'à 3 lectures par cote et note la <b>température de la pièce</b>.</li>
  <li><b>« Enregistrer et apprendre »</b>. Le plugin apprend tout de suite, et s'en sert dès le prochain export.</li>
</ol>

<div class="box">
<p><b>Ce qu'on peut en attendre.</b> Vérifié sur des mesures réelles, avec une pièce pleine à étages comme la colonne : sans aucune mesure, l'erreur sur une autre pièce pleine était de 30 % du retrait ; après cette seule pièce, 17 % ; avec toutes les mesures de plusieurs jours, 16 %. Une seule pièce bien mesurée donne donc l'essentiel, pour une machine bien réglée. La boîte sert aux parois fines, que la colonne seule apprend mal ; son apport reste à confirmer sur davantage d'impressions. Ensuite, <b>mesure une de tes pièces de temps en temps</b> (partie 4) : chaque mesure affine la simulation, en particulier pour les formes que la pièce test n'a pas.</p>
</div>
<div class="box">
<p><b>Bien mesurer.</b> Pied à coulisse propre et remis à zéro. Évite la couture. Serre toujours de la même façon, sans écraser. La moyenne de 3 lectures est presque deux fois plus précise qu'une seule ; le plugin en déduit aussi ta précision de lecture, et en tient compte. Un pied à coulisse classique de 150 mm suffit : le plan ne propose que ce que ses mâchoires (environ 40 mm) atteignent.</p>
<p><b>Tout en bas</b> : pied à coulisse à plat directement sur la table. <b>Juste au-dessus du bas</b> et <b>juste sous le dessus</b> : le bout fin des mâchoires, à 1 ou 2 mm du bord, sans toucher le bord lui-même. <b>Tout en haut</b> : le dessus des mâchoires au ras du bord. Le plan de mesure dit pour chaque cote où poser le pied à coulisse. Mâchoires à plat, le pied à coulisse lit toujours l'endroit le plus large qu'il touche : le plugin le sait et en tient compte.</p>
<p><b>La température</b> : une pièce mesurée à 26 °C au lieu de 20 °C paraît plus grande d'environ 12 % de son retrait. Un thermomètre d'intérieur suffit, le plugin fait la correction.</p>
</div>

<div class="box">
<p><b>Les bords, pour quoi faire ?</b> <b>Tout en haut</b>, la couche du dessus est remplie par des traits serrés qui chevauchent un peu le mur extérieur (réglage « chevauchement » d'Orca) et le poussent vers l'extérieur. La poussée est forte là où le remplissage plein touche directement le mur extérieur (une seule paroi, comme sur la couche du dessus), faible derrière une paroi intérieure, presque nulle derrière deux : le plugin compte les parois à chaque endroit et rentre le mur d'autant. En plus, les derniers millimètres sous le dessus sortent un peu plus larges que le reste, même là où il n'y a pas de couche pleine : le plugin apprend ce débord sur la mesure « tout en haut » et rentre le haut selon une courbe douce, sur environ 3,5 mm. <b>Tout en bas</b>, les premiers millimètres au-dessus du plateau sortent plus larges (le pied de la pièce) : le plugin apprend ce débord sur la mesure à plat sur la table et le rentre selon une courbe douce, sans marche. La toute première couche n'est pas touchée : c'est la compensation de patte d'éléphant d'Orca qui s'en occupe.</p>
</div>

<div class="box">
<p><b>Un profil Orca par filament.</b> Le plugin reconnaît ton filament au nom de son profil de filament dans Orca. Donne un profil à part à chaque filament qui ne se comporte pas comme les autres : PLA bois, PLA soie, PLA mat… Sinon, leurs mesures se mélangent avec celles de ton PLA normal. Un profil jamais mesuré apprend sa propre valeur dès sa première impression mesurée. En attendant, son point de départ dépend de sa matière :</p>
<ul>
  <li><b>La matière est écrite dans le type ou le nom</b> du profil, même collée à un autre mot (« PLA bois », « PLABOIS », « PLAnatural »), <b>et tu l'as déjà mesurée</b> avec un autre profil : il part de ce que cette matière a appris (environ 85 % de la correction), avec une marge plus large.</li>
  <li><b>Matière jamais mesurée</b> : il part de la simulation brute. Une matière ne profite jamais de ce qu'une autre a appris.</li>
  <li><b>Les versions chargées de fibres</b> (CF, GF) et les différents nylons (PA6, PA12) comptent comme des matières à part : elles ne se rétractent pas du tout pareil.</li>
</ul>
<p><b>Le plateau.</b> Pendant qu'un filament apprend, garde le même réglage de plateau toute l'impression (pour le PLA, 55 à 60 °C) : le maintien du plateau appris dépend de ce réglage.</p>
<p><b>L'équerre entre X et Y</b> est supposée réglée dans Klipper (calibration d'équerre, <code>SET_SKEW</code>). Le plugin ne la compense pas.</p>
</div>

<h3 class="g-h" id="g4">3. L'onglet Mesures</h3>
<p>Ouvre l'onglet <b>« IsoForma Mesures »</b> en haut de la fenêtre d'Orca. Il a quatre parties, en haut de la page :</p>
<ul>
  <li><b>Mesurer</b> : la liste de tes impressions à gauche ; à droite, les cotes de celle que tu choisis, à taper, corriger ou supprimer, avec le dessin juste à côté. C'est aussi là qu'on charge la pièce test.</li>
  <li><b>Précision</b> : l'« Erreur vérifiée », ce que chaque filament a appris et ce que le plugin a vu sur ton imprimante.</li>
  <li><b>Guide</b> : ce guide.</li>
  <li><b>Réglages</b> : la langue, le dossier de tes fichiers et « Repartir de zéro ».</li>
</ul>
<h4>Mesurer, pas à pas</h4>
<p>Les gestes sont les mêmes pour la pièce test et pour tes pièces.</p>
<ol>
  <li><b>À gauche</b>, clique sur l'impression à mesurer. Celles qui attendent leurs mesures sont en haut, les autres en dessous ; la plus récente est proposée d'abord.</li>
  <li><b>Clique dans une case</b> : le dessin, à droite, montre la coupe et où poser le pied à coulisse, et le texte au-dessus dit comment. Tu préfères ne voir qu'une cote ? Clique sur <b>« Une à la fois »</b>.</li>
  <li><b>Tape tes lectures</b>, avec une virgule ou un point. La colonne <b>Écart</b> se remplit tout de suite. « faute de frappe ? » s'affiche si une lecture est très loin de la cote voulue, « lectures écartées » si tes 3 lectures ne se ressemblent pas.</li>
  <li><b>Température</b> : celle de la pièce quand tu mesures (celle de ton atelier si la pièce y est depuis 1 heure).</li>
  <li><b>« Enregistrer et apprendre »</b>. Le bouton passe au <b>vert</b>, « ✓ Envoyé à la simulation » : tes mesures sont enregistrées et apprises. Il redevient normal dès que tu tapes autre chose. Tu peux enregistrer une partie des cotes et compléter plus tard. Chaque cote prise en compte porte un ✓ ; une cote mise de côté le dit, avec la raison.</li>
</ol>
<p>La hauteur totale se compare à la hauteur réellement tranchée par Orca, pas à celle du modèle : une pièce de 40 mm tranchée en couches de 0,24 mm finit à 40,08 mm. L'onglet l'écrit sous la cote, et l'écart se compte depuis là.</p>
<p><b>L'écrasement de la première couche.</b> La hauteur totale dit aussi de combien ta première couche est écrasée : la pièce sort plus basse que la hauteur tranchée, de la même quantité quelle que soit sa taille. Quand les 2 dernières impressions mesurées d'un filament donnent le même écrasement, à 0,04 mm près, le plugin monte d'autant les couches au-dessus de la première, petit à petit sur les premiers millimètres, avec la matière qui va avec. La première couche reste écrasée pour l'accroche, et la pièce sort à la hauteur tranchée. Les traits en X et en Y ne changent pas. Si tu retouches le Z offset, les hauteurs suivantes ne concordent plus : le plugin arrête de compenser jusqu'à ce que 2 nouvelles impressions concordent. Au-delà de 0,30 mm, il ne compense pas et te conseille de régler le Z offset. Pour tomber pile sur la hauteur du modèle, active aussi <b>« Precise Z height »</b> dans Orca (Process, onglet Quality, groupe Precision, en mode Advanced) : sans elle, la pièce s'arrête à la couche la plus proche (40,08 mm pour 40). Orca la dit expérimentale et déconseille de l'utiliser avec une tour de purge. L'onglet montre l'écrasement dans la case <b>« Écrasement 1re couche »</b>.</p>
<p>La partie <b>Précision</b> se met à jour à chaque enregistrement, avec le même texte que le rapport (partie 5). Si LibreOffice Calc a le fichier <code>mesures.csv</code> ouvert, l'onglet refuse d'écrire, pour ne pas perdre ce que tu y as tapé : ferme Calc, ou clique sur « Enregistrer quand même ».</p>

<p><b>Une impression annulée</b> (exportée, lancée puis arrêtée) reste dans la liste en attendant ses mesures : choisis-la dans <b>Mesurer</b>, clique sur <b>« Retirer cette impression »</b> en haut à droite, puis confirme. Ses cotes à remplir et son plan disparaissent ; si tu avais déjà tapé des lectures pour cette impression, la confirmation te dit combien seront effacées.</p>
<p><b>Une mesure à supprimer</b> : clique sur la poubelle au bout de sa ligne, puis confirme.</p>
<p><b>« Repartir de zéro »</b>, dans Réglages : après un gros changement sur ton imprimante (plateau, buse, autre machine), ce bouton efface toutes tes mesures, après confirmation. L'apprentissage repart de la physique seule. Par précaution, l'ancien fichier est gardé dans le dossier de données du plugin, sous un nom daté (<code>mesures_avant_2026-12-06_1652.csv</code> par exemple) : le plugin ne le lit plus, tu peux l'effacer toi-même. Tes impressions et leurs plans de mesure restent dans les listes.</p>

<h3 class="g-h" id="g5">4. Tes propres pièces : le plan de mesure</h3>
<p>À chaque export, le plugin examine chacune de tes pièces couche par couche, comme un scan le long de l'axe Z. Il cherche les endroits mesurables au pied à coulisse : parois droites sur au moins 4 mm de haut, assez près d'un bord pour les mâchoires (38 mm au plus), trous ronds ou rectangulaires ouverts en haut ou en bas (15 mm de profondeur au plus pour les becs intérieurs), largeurs de moins de 150 mm, et la hauteur totale quand le dessus est plat et que les mâchoires l'atteignent (le dessus à 38 mm au plus du bord de la pièce). Parmi elles, il choisit <b>8 cotes au plus</b> (12 pour la pièce test). Il en prend toujours <b>une tout en bas</b> (pièce et pied à coulisse posés à plat sur la table) et <b>une tout en haut</b> (mâchoires au ras du dessus), parce que ces deux endroits débordent presque toujours un peu et se mesurent sans chercher une hauteur. Les autres places vont aux zones droites de la pièce et à la hauteur totale, là où la simulation dit qu'il apprendra le plus. Sur un rond, le plugin sait que les mâchoires se posent sur les petits plats du contour (un rond imprimé est fait de segments droits) et retire lui-même les 0,01 à 0,02 mm que cela fait perdre : tu n'as rien à corriger.</p>
<p><b>Plusieurs pièces sur le plateau.</b> Chaque pièce différente a son propre plan, avec ses propres cotes et ses propres coupes. Plusieurs copies identiques du même modèle n'ont qu'un seul plan : mesure l'une d'elles, n'importe laquelle. Une pièce sans aucun endroit mesurable au pied à coulisse (forme très organique, tout en angles) n'a pas de plan, et le rapport d'export le dit ; elle est quand même corrigée comme les autres. <b>Ce n'est pas grave</b> : tu mesureras une autre de tes pièces une autre fois.</p>
<p><b>Laisse au moins 3 mm entre les pièces.</b> La simulation découpe le plateau en petits cubes de 1 à 2 mm : deux pièces plus proches que ça se touchent dans le calcul, et il les prend pour une seule. Le rapport d'export et l'onglet te préviennent quand cela arrive, et disent de combien les écarter.</p>
<p><b>Les cotes principales et les grandes pièces.</b> Le plan propose d'office les cotes qu'on mesure d'instinct, marquées « Cote principale de la pièce » : le plus grand diamètre ou la plus grande largeur (en X et en Y si elles diffèrent), la hauteur totale et le plus grand trou. Une pièce trop large pour poser les mâchoires sur le côté se mesure <b>par le dessus</b> : la règle du pied à coulisse posée en travers de la pièce, les becs descendus de part et d'autre. Si une partie plus large dépasse au-dessus, le plan dit de la mesurer <b>par le dessous</b>, pièce retournée. Les couches de support glissées entre deux couches de la pièce ne faussent pas le choix des cotes.</p>
<p><b>Juste au-dessus du bas, juste sous le dessus.</b> À côté de la cote tout en bas et de la cote tout en haut, le plan en demande deux autres, dans le même sens : une <b>1 à 2 mm au-dessus de la table</b> et une <b>1 à 2 mm sous le dessus</b>. Prends-les avec le bout fin des mâchoires, sans toucher le bord lui-même. Le bord et la zone juste à côté ne se comportent pas pareil : le bord déborde souvent, alors que la zone voisine peut être en retrait (sous un dessus posé en pont sur le remplissage, par exemple). Avec ces deux lectures, le plugin corrige chaque zone séparément, en plus ou en moins. Tant que tu ne les as pas mesurées, il garde sa correction habituelle.</p>
<p><b>Les ronds.</b> Un rond imprimé sort un peu plus petit que voulu, et d'autant plus qu'il est petit : le fil chaud, posé tendu le long d'une courbe, tire vers le centre de la courbe. Sur les pièces mesurées, un rond de 15 mm perd environ 0,11 mm au diamètre, un rond de 40 mm 0,04 mm, un rond de 120 mm presque rien, alors que les faces droites sortent justes. Le plugin l'apprend dès que tu mesures un rond dans un plan de mesure, puis écarte chaque paroi courbe du centre de sa courbe de ce qu'il faut. Les faces droites et les coins ne bougent pas. Pour bien l'apprendre, mesure une pièce qui a des ronds de tailles différentes et au moins une face droite. Un rond ou un trou <b>plus petit que le plus petit rond extérieur que tu as mesuré</b> (15 mm tant que tu n'en as pas mesuré de plus petit) reçoit la correction de ce rond-là, pas plus : la loi n'est vérifiée que sur les tailles mesurées. Si tu mesures un jour un rond extérieur plus petit, la limite descend toute seule. Un trou mesuré ne la fait pas descendre : un petit trou se resserre moins que la loi ne le dit, sans doute parce que sa paroi est tenue par la matière tout autour.</p>
<p><b>La vérification.</b> Après avoir corrigé le G-code, le plugin vérifie couche par couche que la matière déposée et la place de la pièce n'ont presque pas changé. Une couche hors des limites reste telle quelle et le reste de la pièce est corrigé ; le rapport dit lesquelles. Tout est refusé seulement si plus de 40 couches posent problème.</p>

<h4>Lire le dessin</h4>
<ul>
  <li><b>Vue de face</b> (en haut) : la silhouette fidèle de la pièce, couche par couche (des pieds ou des pointes séparés restent séparés). Chaque trait mixte porte la lettre d'une cote et montre à quelle hauteur la mesurer. Celle que tu mesures est en couleur.</li>
  <li><b>Coupe</b> (en dessous) : la pièce vue de dessus à cette hauteur, l'avant de l'imprimante en bas. Les deux petits blocs de couleur sont les becs du pied à coulisse, là où il faut les poser. Un petit trou est entouré pour le repérer.</li>
  <li><b>Clique dans une ligne</b> du tableau : le dessin passe à cette cote, et le texte dit où poser le pied à coulisse et ce que cette cote apprend au plugin.</li>
</ul>
<h4>Remplir</h4>
<ol>
  <li>Dans <b>Mesurer</b>, choisis l'impression, et la pièce s'il y en a plusieurs (les 12 derniers exports).</li>
  <li>Vérifie la <b>cote voulue</b> : elle est lue dans le G-code. Si ton modèle 3D dit autre chose, corrige-la.</li>
  <li>Tape tes lectures et la température, puis <b>« Enregistrer et apprendre »</b>.</li>
</ol>
<ul>
  <li>Une cote du plan que tu ne peux pas mesurer : laisse-la vide, les autres servent quand même.</li>
  <li>Pour une autre cote, mesurée où tu veux : le bouton <b>« Ajouter une cote libre »</b>, en haut de <b>Mesurer</b>. Donne la hauteur au-dessus du plateau, le sens (X, Y, autre direction, ou hauteur totale), extérieur ou trou, la forme mesurée et la cote voulue. Si tu mesures le diamètre d'un rond (cylindre, trou rond), choisis <b>Forme mesurée : Rond (diamètre)</b> : le plugin sait alors que cette lecture renseigne le resserrement des ronds, et le mot « rond » est noté dans la remarque. Une cote tapée ici à 1 ou 2 mm sous un dessus (ou au-dessus du bas) est reconnue comme une lecture « juste à côté du bord » : donne simplement sa hauteur, par exemple 10,8 mm pour un dessus à 12 mm. Tu peux ainsi mesurer une pièce déjà imprimée, sans la refaire.</li>
  <li>Une pièce de moins de 50 mm apprend peu : son retrait est plus petit que la précision d'un pied à coulisse.</li>
  <li>Une pièce imprimée sans le plugin compte aussi.</li>
</ul>

<h3 class="g-h" id="g6">5. Lire ce que le plugin a appris</h3>
<p>Le rapport (en bas de la fenêtre du plugin, et dans la partie <b>Précision</b> de l'onglet) commence par la partie apprentissage, pour le filament choisi dans Orca. Exemple réel : tes deux premières pièces test en PLA.</p>
<div class="report">Apprentissage : 25 mesure(s) utilisee(s), precision de tes lectures 0.020 mm, ecart
  restant d'une mesure a l'autre 0.040 mm.
  PLA GENERIC Tetris (famille PLA) : 24 largeur(s), 1 hauteur(s), 2 impression(s)
    ampleur du retrait   1.21 +/- 0.09   (1 = physique seule)
    maintien du plateau  -0.04 +/- 0.05   (0 = aucun, 1 = le bas garde sa forme collee)
    retrait en hauteur   1.06 +/- 0.51
    ecart restant sur tes mesures : 6 % du retrait (dont 3 % de precision de lecture)
    incertitude de la prediction : +/- 6 % du retrait
    verification sur 2 impression(s) non utilisee(s) : erreur 13 % du retrait -&gt; objectif
      &lt; 10 % pas encore atteint
    ecrasement de la premiere couche : 0,15 mm, le meme sur les 2 dernieres impressions :
      compense, les couches au-dessus de la premiere montent de 0,15 mm (la premiere reste
      ecrasee pour l'accroche).
  temperature de mesure prise en compte sur 25 ligne(s) (jusqu'a 0.012 mm de correction)
  Imprimante : là où le remplissage plein touche directement la paroi extérieure (une
    seule paroi, comme sur la couche du dessus), il la pousse de 1,40 fois son chevauchement
    (± 0,29, appris sur 4 mesure(s) du haut) ; derrière une paroi intérieure, il ne la
    pousse pas (d'après 2 mesure(s)). Le plugin rentre d'autant les seules couches
    concernées.
  Imprimante : le bas de la pièce (premiers millimètres au-dessus du plateau) déborde de
    0,12 mm par côté (± 0,02, appris sur 4 mesure(s) du bas, pied à coulisse à plat) : le
    plugin le rentre selon une courbe douce qui s'efface vers 3,5 mm de haut. La première
    couche reste réglée par la compensation de patte d'éléphant d'Orca.
  Imprimante : le haut de la pièce (derniers millimètres sous le dessus) déborde de
    0,06 mm par côté (± 0,01, appris sur 6 mesure(s) du haut) : le plugin le rentre selon
    une courbe douce qui s'efface vers 3,5 mm sous le dessus.
  mesures.csv ligne 11 : hauteur d'une impression plus ancienne : seule la dernière pièce
    mesurée compte pour la première couche (le Z offset a pu être réglé depuis). Rien à
    effacer.</div>
<div>
<p>Si tu exportes ensuite avec un profil encore jamais mesuré, par exemple « PLA bois », le haut du rapport devient (exemple inventé) :</p>
<div class="report">  PLA bois (famille PLA) : pas encore mesure ; depart tire des autres filaments PLA mesures :
    ampleur 1.15 +/- 0.17, maintien du plateau 0.00, retrait en hauteur 1.07.
  autres filaments appris : PLA GENERIC Tetris (ampleur 1.17)</div>
</div>
<table>
  <tr><th style="width:30%">Ligne</th><th>Ce que ça veut dire</th></tr>
  <tr><td>écart restant d'une mesure à l'autre</td><td>Ce qui change d'une lecture à l'autre sans que le calcul l'explique. Deux impressions ne sortent jamais tout à fait pareil : le plugin donne à chacune son propre petit écart d'ensemble, pour ne pas le prendre pour un défaut à corriger.</td></tr>
  <tr><td>ampleur du retrait</td><td>Multiplie le retrait calculé par la simulation. 1,21 : ce filament se rétracte 21 % de plus que prévu.</td></tr>
  <tr><td>maintien du plateau</td><td>Part de sa forme « collée » que garde le bas de la pièce une fois décollée. 0 : aucune, 1 : toute.</td></tr>
  <tr><td>retrait en hauteur</td><td>Même idée pour la hauteur. Il se lit mal sur une seule hauteur de pièce : des pièces de hauteurs différentes l'affinent.</td></tr>
  <tr><td>écart restant</td><td>Ce que le calcul n'explique pas dans tes mesures, en pourcentage du retrait. La part « précision de lecture » vient du pied à coulisse.</td></tr>
  <tr><td>incertitude</td><td>Marge sur la prédiction d'une nouvelle pièce, vue par le calcul. Elle compte aussi la variation normale d'une impression à l'autre.</td></tr>
  <tr><td>vérification</td><td>Le test honnête : chaque impression est prédite par un apprentissage fait sans elle. C'est ce chiffre qui doit passer sous 10 %. Il faut au moins 2 impressions mesurées du même filament. <b>Il baisse au fil de tes mesures</b> ; il peut remonter un peu après une forme nouvelle, puis redescend.</td></tr>
  <tr><td>pas encore mesuré</td><td>Le filament choisi n'a pas encore de mesure : il part des autres filaments de la même matière, ou, s'il n'y en a pas, de la simulation brute. La marge (+/-) est plus large.</td></tr>
  <tr><td>Compensation XY en double</td><td>Le plugin corrige déjà le retrait. Si une compensation XY des trous ou du contour est aussi réglée dans Orca, la pièce est corrigée deux fois : il te dit de la remettre à 0. Si tes mesures montrent un vrai défaut de largeur du trait, il te donne au contraire les valeurs à régler.</td></tr>
  <tr><td>écrasement de la première couche</td><td>De combien la pièce sort plus basse que la hauteur tranchée par Orca, à cause de la première couche écrasée. Compensé quand les 2 dernières impressions mesurées donnent le même, à 0,04 mm près : les couches au-dessus de la première montent d'autant. Au-delà de 0,30 mm, change le Z offset de 0,05 mm à la fois. Pour l'ampleur et le reste, seule la hauteur de la dernière pièce mesurée compte (les plus anciennes sont marquées « mise de côté »).</td></tr>
  <tr><td>remplissage plein</td><td>De combien le remplissage plein pousse le mur extérieur, en parts de son chevauchement : une valeur là où il le touche directement (apprise sur le haut de la pièce test, 0,5 au départ), une autre, plus faible, derrière une paroi intérieure. Le plugin rentre ces couches d'autant.</td></tr>
  <tr><td>bas de la pièce</td><td>Le débord des premiers millimètres au-dessus du plateau, appris sur la mesure à plat sur la table. Le plugin le rentre selon une courbe douce.</td></tr>
  <tr><td>haut de la pièce</td><td>Le débord des derniers millimètres sous chaque dessus (le dessus de la pièce, mais aussi une marche ou un rebord), appris sur la mesure « tout en haut ». Le plugin le rentre selon une courbe douce.</td></tr>
  <tr><td>étirement des axes</td><td>Il le compense lui-même, en partant du principe que tes axes sont réglés sur leur valeur théorique.</td></tr>
  <tr><td>température de mesure</td><td>Le rapport dit sur combien de lignes elle a été prise en compte, et te rappelle de la noter quand elle manque.</td></tr>
</table>

<h3 class="g-h" id="g7">6. mesures.csv avec LibreOffice Calc (facultatif)</h3>
<p>L'onglet Mesures suffit. Si tu préfères un tableur, ou pour corriger beaucoup de lignes d'un coup :</p>
<ul>
  <li><b>Ouvrir</b> : double-clique sur <code>mesures.csv</code>. Dans la fenêtre d'import, garde <b>Unicode (UTF-8)</b> et seule la case <b>Point-virgule</b> cochée.</li>
  <li><b>Enregistrer</b> : Ctrl+S, puis <b>« Utiliser le format Texte CSV »</b> (UTF-8, point-virgule). <b>Ferme le fichier</b> ensuite : tant que Calc l'a ouvert, l'onglet refuse d'écrire.</li>
</ul>
<table class="cols">
  <tr><th style="width:24%">Colonne</th><th>Ce qu'il faut y mettre</th></tr>
  <tr><td>date</td><td>Date de l'impression (05/12/2026 ou 2026-12-05, heure facultative). Sert seulement quand id_export est vide.</td></tr>
  <tr><td>matiere</td><td>PLA, PETG, ABS, ASA, TPU… La même que dans Orca.</td></tr>
  <tr><td>piece</td><td>Nom de l'objet dans Orca, ou un morceau du nom.</td></tr>
  <tr><td>hauteur_mm</td><td>Hauteur de la mesure au-dessus du plateau. Vide pour une hauteur totale.</td></tr>
  <tr><td>sens</td><td><b>X</b> ou <b>Y</b> : le long d'un axe de l'imprimante. <b>D</b> : diamètre ou autre direction. <b>Z</b> : hauteur totale de la pièce.</td></tr>
  <tr><td>cote</td><td><b>ext</b> : largeur extérieure. <b>int</b> : trou ou largeur intérieure.</td></tr>
  <tr><td>cote_voulue_mm</td><td>La cote du modèle 3D.</td></tr>
  <tr><td>mesure_1_mm à _3</td><td>Tes lectures au pied à coulisse. Une seule suffit, trois c'est mieux.</td></tr>
  <tr><td>temp_mesure_c</td><td>Température de la pièce où tu mesures, en °C. Vide : celle de l'atelier réglée dans la fenêtre du plugin.</td></tr>
  <tr><td>avec_plugin</td><td>oui / non : la pièce a-t-elle été imprimée avec la compensation ? Utile seulement quand id_export est vide.</td></tr>
  <tr><td>remarque</td><td>Libre. Pour la pièce test, la consigne de mesure y est déjà. Pour une cote hors plan, le mot « rond », « cylindre » ou « diamètre » dit au plugin que la mesure est prise sur un rond.</td></tr>
  <tr><td>id_export</td><td>Rempli par le plugin, à ne pas modifier. Il relie la ligne à l'export exact.</td></tr>
  <tr><td>filament</td><td>Nom du profil de filament dans Orca. Pour tes propres pièces, facultatif : il sépare deux filaments de la même matière.</td></tr>
  <tr><td>plan</td><td>Lettre de la cote dans le plan de mesure (A, B, C…), remplie par le plugin. À ne pas modifier.</td></tr>
</table>

<h3 class="g-h" id="g8">7. Questions fréquentes</h3>
<h4>Une cote est « mise de côté »</h4>
<p>La raison est écrite sous la cote. Souvent une faute de frappe, une lecture sur la couture, ou une mesure très loin de toutes les autres. Corrige-la ou efface-la. « introuvable dans le journal » : la pièce a été exportée sans le plugin, ou son export a été effacé du journal.</p>
<h4>Le rapport me dit de changer le Z offset</h4>
<p>Seulement si ta pièce sort plus de 0,30 mm trop basse ou trop haute : c'est alors un réglage à faire, pas un écrasement voulu. Change-le de 0,05 mm à la fois dans Klipper, puis mesure la hauteur de l'impression suivante. En dessous de 0,30 mm, le plugin compense lui-même l'écrasement de ta première couche (partie 3). Rien à effacer.</p>
<h4>J'ai retouché le Z offset, ou changé de plateau</h4>
<p>Mesure la hauteur totale de tes 2 impressions suivantes. La première est encore compensée avec l'ancien écrasement ; dès que sa hauteur ne concorde plus avec la précédente, le plugin arrête de compenser, et il recommence quand 2 nouvelles impressions donnent le même écrasement.</p>
<h4>Faut-il effacer mes anciennes mesures quand le plugin est mis à jour ?</h4>
<p>Non. Le journal du plugin garde ce que chaque export a vraiment appliqué, et chaque mesure est comparée à ce qui a été imprimé cette fois-là, même par une ancienne version. Une nouvelle version relit simplement toutes tes mesures avec son calcul amélioré.</p>
<h4>Les cases « tout en bas » et « tout en haut » sont difficiles à mesurer</h4>
<p>Pose simplement les mâchoires à plat : tout en bas, le pied à coulisse sur la table ; tout en haut, le dessus des mâchoires au ras du bord. Elles lisent l'endroit le plus large qu'elles touchent, et c'est ce que le plugin attend : il cherche lui-même quelle couche tu as lue. Si le bord sort plus étroit que la paroi juste à côté, tu lis la largeur de la paroi : tape-la quand même.</p>
<h4>Mes mesures de trou ne sont pas précises</h4>
<p>C'est normal : les becs intérieurs d'un pied à coulisse sont peu pratiques, et la lecture sort trop petite dès qu'ils ne sont pas pile sur le diamètre. Le plugin écoute moins les mesures de trou que les mesures extérieures (il leur compte environ 0,04 mm d'incertitude en plus). Tape ce que tu lis, sans chercher le centième.</p>
<h4>Mes axes ont été réglés en mesurant une pièce imprimée</h4>
<p>Remets la valeur théorique de rotation_distance (40 pour une courroie GT2 et une poulie de 20 dents, le pas de la vis pour une vis). Sinon, une partie du retrait du plastique est cachée dans ce réglage, et le plugin compenserait deux fois.</p>
<h4>Je change rotation_distance dans Klipper, la buse, le plateau ou de machine</h4>
<p>Les anciennes mesures décrivent l'ancienne machine : bouton <b>« Repartir de zéro »</b> dans Réglages (partie 3). Pour n'en retirer que quelques-unes : la poubelle au bout de leur ligne, dans <b>Mesurer</b>.</p>
<h4>J'ai annulé une impression : elle attend toujours ses mesures</h4>
<p>Dans <b>Mesurer</b>, clique sur « Retirer cette impression », puis confirme (partie 3). Le calcul n'est pas touché.</p>
<h4>Mesurer beaucoup risque-t-il de dérégler le plugin ?</h4>
<p>Non : plus il a de mesures, plus il est sûr. Il calcule ta précision de lecture, ne prend pas l'écart normal entre deux impressions pour une erreur, et met de côté une mesure qui sort franchement du lot. Les erreurs au hasard se compensent. Ce qui peut le tromper, c'est une erreur <b>toujours dans le même sens</b> : serrer toujours trop fort, mesurer une pièce encore tiède, un pied à coulisse mal remis à zéro. Garde les mêmes gestes, et attends bien 1 heure.</p>
<h4>Faut-il mesurer chaque pièce ?</h4>
<p>Non. Une fois un filament appris avec la pièce test, le plugin s'en sert pour toutes les pièces imprimées avec ce profil. Un plan de mesure rempli de temps en temps affine la simulation, surtout pour les formes que la pièce test n'a pas.</p>
<h4>J'ai renommé mon profil de filament</h4>
<p>Le plugin le voit comme un nouveau filament : il repart de ce que sa matière a appris, donc de l'essentiel de la correction. Remets l'ancien nom pour retrouver tout l'apprentissage.</p>
<h4>Et les supports ?</h4>
<p>Le plugin les voit dans le G-code. Il compte la chaleur qu'ils apportent et leur contact : là où un support qui descend jusqu'au plateau touche la pièce, il la tient, comme le plateau. Mais il ne les calcule pas comme la pièce, puisque tu les enlèves : ils suivent simplement la correction pour rester dessous. Une pièce sans support sort exactement comme avant. Aucune pièce à supports n'a encore été mesurée : si tu en imprimes une, ses mesures sont les bienvenues.</p>
<h4>Et sans aucune mesure ?</h4>
<p>Le plugin fonctionne quand même, avec la physique seule et des valeurs de dilatation tirées d'articles scientifiques. L'ampleur peut alors être fausse de 20 à 30 %. Dès qu'un filament est appris, les autres filaments de la même matière en profitent : un autre PLA part de presque toute sa correction. Une autre matière, elle, part de la simulation brute.</p>
<h4>Quelles matières le plugin connaît-il ?</h4>
<p>PLA, PETG, PCTG, ABS, ASA, HIPS, PC, nylon (PA6, PA12), polypropylène (PP), TPU, et leurs versions chargées de fibres de carbone ou de verre (PLA, PETG, ABS, ASA, PC, nylon, PP). Le plugin lit la matière dans le type de ton profil de filament, même collée à un autre mot (« PLABOIS »), sinon dans le nom du profil. Si le rapport d'export dit « matière inconnue », choisis-la dans la fiche de réglages.</p>
<h4>Nylon et polypropylène : qu'est-ce qui change ?</h4>
<p>Ces deux matières durcissent en cristallisant, et la cristallisation les fait rétrécir en plus : 1,5 à 2,5 % au total, contre 0,4 % pour le PLA. Le plugin suit la cristallisation de chaque zone de la pièce pendant le refroidissement. Ses valeurs de départ viennent d'articles, pas de tes pièces : imprime et mesure la pièce test avec ce filament avant une pièce importante. Pour le nylon, mesure dans l'heure qui suit l'impression : il gonfle ensuite de 0,5 à 1,5 % en reprenant l'humidité de l'air, et le plugin compense la pièce sèche.</p>
<h4>Matières chargées de fibres : qu'est-ce qui change ?</h4>
<p>Les fibres se couchent dans le sens où le filament est déposé. La matière rétrécit peu dans ce sens et environ trois fois plus en travers. Le plugin regarde donc le sens de chaque trait : un contour suivi par des parois rétrécit moins que le remplissage. Comme pour le nylon, les valeurs de départ sont à recaler avec la pièce test.</p>'''
