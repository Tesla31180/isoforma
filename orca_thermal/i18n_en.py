"""Traductions anglaises : texte francais du code -> texte anglais. Voir i18n.py.
Les %s, %d, %.2f... doivent rester les memes, dans le meme ordre."""

EN = {
    # ------------------------------------------------------------------ export : messages et rapport
    "aucune couche modifiee": "no layer changed",
    "%d couches modifiees (murs %+.3f a %+.3f mm, trous %+.3f a %+.3f mm), %d boucles dont %d trous, %d sommets de remplissage suivis":
        "%d layers changed (walls %+.3f to %+.3f mm, holes %+.3f to %+.3f mm), %d loops including %d holes, %d infill points moved along",
    "couche avec deplacements relatifs (G91)": "layer with relative moves (G91)",
    "mur avec arc G2/G3": "wall with a G2/G3 arc",
    "mur non ferme": "open wall",
    "boucle degeneree": "degenerate loop",
    "mur interieur loin de tout mur exterieur": "inner wall far from any outer wall",
    "cote matiere indetermine": "material side unknown",
    "boucle trop petite pour la compensation": "loop too small for the compensation",
    "depart de boucle sans deplacement (debut garde)": "loop start without a move (start kept)",
    "couche avec arcs G2/G3": "layer with G2/G3 arcs",
    "%s : +%.3f mm au plus loin du centre (x%.5f)": "%s: +%.3f mm at the farthest point from the centre (x%.5f)",
    "deplacements relatifs (G91) : hauteurs laissees telles quelles": "relative moves (G91): heights left as they are",
    "aucun ;LAYER_CHANGE trouve": "no ;LAYER_CHANGE found",
    "extrusion relative (M83) introuvable avant la premiere couche": "relative extrusion (M83) not found before the first layer",
    "'Arc fitting' active (G2/G3)": "'Arc fitting' is enabled (G2/G3)",
    "nombre de couches different : %d -> %d": "layer count changed: %d -> %d",
    "couche %d : extrusion %.4f -> %.4f mm": "layer %d: extrusion %.4f -> %.4f mm",
    "couche %d : contour deplace de plus de %.2f mm": "layer %d: outline moved by more than %.2f mm",
    "Matiere": "Material",
    "Buse": "Nozzle",
    "Plateau": "Bed",
    "Imprimante": "Printer",
    "Air autour de la piece": "Air around the part",
    "Piece (atelier)": "Room (workshop)",
    "Figeage (Tg/Vicat)": "Setting point (Tg/Vicat)",
    "Cristallisation": "Crystallisation",
    "Fibres": "Fibres",
    "Dilatation": "Thermal expansion",
    "Retrait deja compense par Orca": "Shrinkage already compensated by Orca",
    "Retrait en hauteur deja compense par Orca": "Height shrinkage already compensated by Orca",
    "fiche": "settings",
    "defaut": "default",
    "matiere": "material",
    "ouverte": "open",
    "fermee": "enclosed",
    "la plus rapide vers %.0f degC, %.0f %% de cristal au plus, retrait propre jusqu'a %.2f %%":
        "fastest near %.0f degC, %.0f %% crystal at most, own shrinkage up to %.2f %%",
    "dilatation %.0f le long du trait, %.0f en travers, %.0f a travers les couches (e-6/K)":
        "expansion %.0f along the line, %.0f across it, %.0f through the layers (e-6/K)",
    "inconnue (%s), PLA par defaut": "unknown (%s), PLA used by default",
    "calcul piece collee non converge : effet de l'adherence non disponible":
        "stuck-part calculation did not converge: bed adhesion effect not available",
    "calcul mecanique mal converge (residu %.1e)": "mechanical calculation poorly converged (residual %.1e)",
    "aucun trait d'objet a simuler": "no object line to simulate",
    "IsoForma : fichier deja traite, laisse tel quel.": "IsoForma: file already processed, left as it is.",
    "Donnees utilisees :": "Data used:",
    "IsoForma : aucune correction necessaire, G-code non modifie.": "IsoForma: no correction needed, G-code not changed.",
    "Calcul rapide (modele par couche) :": "Quick calculation (per-layer model):",
    "Simulation physique :": "Physical simulation:",
    "  par hauteur : temperature de figeage (moyenne, 5-95 %), retrait, correction maximale":
        "  by height: setting temperature (mean, 5-95 %), shrinkage, largest correction",
    "IsoForma %s - %s": "IsoForma %s - %s",
    "IsoForma : G-code non modifie (%s).": "IsoForma: G-code not changed (%s).",
    "  Attention : matiere inconnue, valeurs du PLA utilisees. Choisis la matiere dans la fiche.":
        "  Warning: unknown material, PLA values used. Choose the material in the plugin settings.",
    "  Nylon : mesure la piece dans l'heure qui suit l'impression. Elle gonfle ensuite de 0,5 a 1,5 % en reprenant l'humidite de l'air ; le plugin compense la piece seche.":
        "  Nylon: measure the part within an hour after printing. It then swells by 0.5 to 1.5 % as it takes moisture from the air; the plugin compensates the dry part.",
    "IsoForma : matiere souple, G-code non modifie.": "IsoForma: flexible material, G-code not changed.",
    "IsoForma : mode rapport, G-code non modifie (jusqu'a %.3f mm prevu).":
        "IsoForma: report mode, G-code not changed (up to %.3f mm predicted).",
    "IsoForma : verification echouee, G-code non modifie (%s).": "IsoForma: check failed, G-code not changed (%s).",
    "  grille de %.2f mm (%d x %d x %d cellules), %d pas de temps, %.0f min d'impression + %.0f min de refroidissement":
        "  %.2f mm grid (%d x %d x %d cells), %d time steps, %.0f min of printing + %.0f min of cooling",
    "  calcul : thermique %.0f s, mecanique %.0f s (%d elements, piece libre et piece collee)":
        "  calculation: thermal %.0f s, mechanical %.0f s (%d elements, free part and stuck part)",
    "  supports : %.1f cm3, comptes pour leur chaleur et leur contact (ils tiennent la piece sur %d point(s)"
    " du calcul), mais pas calcules comme la piece":
        "  supports: %.1f cm3, counted for their heat and their contact (they hold the part at %d point(s) of the"
        " calculation), but not computed like the part itself",
    "Attention : pièces trop proches, écarte-les d'au moins %d mm.":
        "Warning: parts too close together, move them at least %d mm apart.",
    "Attention : des pièces sont trop proches sur le plateau (%s). La simulation les calcule comme une seule pièce et se trompe sur leur retrait : écarte-les d'au moins %d mm, puis réexporte.":
        "Warning: some parts are too close together on the bed (%s). The simulation treats them as a single part and gets their shrinkage wrong: move them at least %d mm apart, then export again.",
    "  retrait en hauteur predit : %.2f %% (ce qui reste a se retracter a la fin de l'impression)":
        "  predicted height shrinkage: %.2f %% (what is left to shrink when the print ends)",
    "Couches pleines (le remplissage plein pousse les parois vers le dehors) :":
        "Solid layers (solid infill pushes the walls outwards):",
    "  la premiere couche est laissee a la compensation de patte d'elephant d'Orca":
        "  the first layer is left to Orca's elephant foot compensation",
    "Pied de la piece (les premiers millimetres au-dessus du plateau sortent plus larges) :":
        "Bottom of the part (the first millimetres above the bed come out wider):",
    "Haut de la piece (les derniers millimetres sous chaque dessus sortent plus larges) :":
        "Top of the part (the last millimetres under each top surface come out wider):",
    "  Valeurs de depart estimees pour cette matiere (pas de mesure publiee complete) : imprime et mesure la piece test avec ce filament pour les recaler.":
        "  Starting values are estimates for this material (no complete published measurement): print and measure the test part with this filament to adjust them.",
    "  ampleur forcee dans la fiche : %.2f": "  strength forced in the settings: %.2f",
    "Matiere souple (figeage sous la temperature de l'atelier) : pas de compensation.":
        "Flexible material (sets below room temperature): no compensation.",
    "  aucune correction utile (toutes sous %.2f mm)": "  no useful correction (all under %.2f mm)",
    "  correction a partir de la couche %d (z %.2f mm)": "  correction from layer %d (z %.2f mm)",
    "  maximum +%.3f mm au point le plus eloigne du centre, couche %d (z %.2f mm)":
        "  maximum +%.3f mm at the farthest point from the centre, layer %d (z %.2f mm)",
    "  %d couche(s) trop rapides pour refroidir (chaleur > 1) : retrait plus fort pris en compte":
        "  %d layer(s) too fast to cool down (heat > 1): stronger shrinkage taken into account",
    "  retrait moyen predit : %.2f %% (de %.2f a %.2f %% selon la hauteur)":
        "  predicted mean shrinkage: %.2f %% (from %.2f to %.2f %% depending on height)",
    "  le retrait compte la dilatation et la cristallisation ; la temperature de figeage ci-dessous est une equivalence (retrait fige / dilatation)":
        "  shrinkage includes thermal expansion and crystallisation; the setting temperature below is an equivalent (frozen shrinkage / expansion)",
    "  matiere chargee de fibres : le retrait suit le sens des traits (%.1f fois la moyenne en travers du trait, %.1f fois le long, %.1f fois a travers les couches)":
        "  fibre-filled material: shrinkage follows the line direction (%.1f times the mean across the line, %.1f times along it, %.1f times through the layers)",
    "  soulevement prevu du dessous : %.2f mm (warping, non compensable en XY : adherence, plateau, caisson)":
        "  predicted lift of the underside: %.2f mm (warping, cannot be compensated in XY: adhesion, bed, enclosure)",
    "  %d points de deplacement hors de la piece laisses tels quels": "  %d travel points outside the part left as they are",
    "Plan de mesure (onglet Mesures, partie « Mesurer ») : %s (%.1f s)":
        "Measuring plan (Measurements tab, section \"Measure\"): %s (%.1f s)",
    "Pas de plan de mesure pour %s : aucun endroit mesurable au pied à coulisse. La pièce est quand même corrigée. Pas grave : tu mesureras une autre pièce une autre fois.":
        "No measuring plan for %s: no place can be measured with a caliper. The part is still corrected. No problem: you will measure another part another time.",
    " (%d copies identiques, un seul plan)": " (%d identical copies, one plan only)",
    "  debord appris de la mesure a plat sur la table : %.3f mm par cote au plateau ; %d couche(s) rentree(s) selon une courbe douce, de %.3f mm (2e couche) a rien vers %.1f mm de haut":
        "  overhang learned from the reading taken flat on the table: %.3f mm per side at the bed; %d layer(s) pulled in along a smooth curve, from %.3f mm (2nd layer) down to nothing around %.1f mm high",
    "  debord appris de la mesure du haut : %.3f mm par cote au ras du dessus ; %d couche(s) rentree(s) selon une courbe douce, jusqu'a %.3f mm":
        "  overhang learned from the reading at the top: %.3f mm per side flush with the top; %d layer(s) pulled in along a smooth curve, up to %.3f mm",
    "NumPy indisponible : calcul rapide utilise a la place de la simulation.":
        "NumPy not available: quick calculation used instead of the simulation.",
    "Zones juste au-dessus du bas et juste sous le dessus (apprises de tes mesures a 1-2 mm du bord) : %+.3f mm par cote en bas, %+.3f en haut (+ = rentre en plus, - = rentre moins).":
        "Zones just above the bottom and just under the top (learned from your readings 1-2 mm from the edge): %+.3f mm per side at the bottom, %+.3f at the top (+ = pulled in more, - = pulled in less).",
    "Parois courbes (un rond sort plus petit, d'autant plus qu'il est petit) : %d couches, points ecartes du centre de la courbe de %.2f / rayon (jusqu'a %.3f mm).":
        "Curved walls (a round comes out smaller, the more so the smaller it is): %d layers, points moved away from the centre of the curve by %.2f / radius (up to %.3f mm).",
    "corrections manuelles : ": "manual corrections: ",
    "Corrections manuelles : ": "Manual corrections: ",
    "  si le bas garde toute sa forme collee (maintien 1) : jusqu'a %.2f %% de retrait en moins en bas":
        "  if the bottom keeps its full stuck shape (hold 1): up to %.2f %% less shrinkage at the bottom",
    "  matiere qui cristallise : %.0f %% de la cristallisation possible est faite en moyenne (de %.0f a %.0f %% selon l'endroit)":
        "  crystallising material: %.0f %% of the possible crystallisation is done on average (from %.0f to %.0f %% depending on the place)",
    "Plan de mesure impossible (%s).": "Measuring plan not possible (%s).",
    "  plein contre la paroi de surface (1 paroi), %d couche(s) : poussee %.2f fois le chevauchement (%s), soit jusqu'a %.3f mm par cote, compensee":
        "  solid infill against the surface wall (1 wall), %d layer(s): push of %.2f times the overlap (%s), i.e. up to %.3f mm per side, compensated",
    "  plein derriere une paroi interieure (2 parois ou plus), %d couche(s) : %.2f fois le chevauchement (%s), soit jusqu'a %.3f mm par cote%s":
        "  solid infill behind an inner wall (2 walls or more), %d layer(s): %.2f times the overlap (%s), i.e. up to %.3f mm per side%s",
    "Simulation impossible (%s) : calcul rapide utilise.": "Simulation not possible (%s): quick calculation used.",
    "simulation : %d couches corrigees point par point (jusqu'a %.3f mm)":
        "simulation: %d layers corrected point by point (up to %.3f mm)",
    "  hauteur : correction sous %.2f mm, laissee telle quelle": "  height: correction under %.2f mm, left as it is",
    "%d couches agrandies (jusqu'a +%.3f mm)": "%d layers enlarged (up to +%.3f mm)",
    "Piece test reconnue : %d lignes a remplir ajoutees dans mesures.csv (export %s).":
        "Test part recognised: %d lines to fill in added to mesures.csv (export %s).",
    ", remplissage avant les parois": ", infill before walls",
    "hauteurs etirees de %.2f %% (%+.3f mm au sommet)": "heights stretched by %.2f %% (%+.3f mm at the top)",
    "appris des mesures du haut": "learned from the top readings",
    "valeur de depart, a apprendre avec le haut de la piece test": "starting value, to be learned with the top of the test part",
    "appris des mesures": "learned from readings",
    "valeur de depart prudente": "cautious starting value",
    "IsoForma : plugin desactive dans ses reglages.": "IsoForma: plugin turned off in its settings.",
    "IsoForma : erreur, G-code non modifie (%s)": "IsoForma: error, G-code not changed (%s)",
}

# ------------------------------------------------------------------ apprentissage : rapport et conseils
EN.update({
    " (%s, ampleur %.2f).": " (%s, strength %.2f).",
    "  couche %4d  z %7.2f  %5.1f s  chaleur %.2f  maintien %.2f  +%.3f mm":
        "  layer %4d  z %7.2f  %5.1f s  heat %.2f  hold %.2f  +%.3f mm",
    "  couche %4d  z %7.2f  figeage %5.1f C (%5.1f-%5.1f)  retrait %.2f %%  %.3f mm":
        "  layer %4d  z %7.2f  setting %5.1f C (%5.1f-%5.1f)  shrinkage %.2f %%  %.3f mm",
    "  %d couche(s) concernee(s), chevauchement %.0f %% (dessus/dessous %.0f %%)%s":
        "  %d layer(s) concerned, overlap %.0f %% (top/bottom %.0f %%)%s",
    ", compensee": ", compensated",
    " : rien a compenser": ": nothing to compensate",
    "%s : %d cotes": "%s: %d dimensions",
    "%s : %d cote": "%s: %d dimension",
    "  note : ": "  note: ",
    "IsoForma : ": "IsoForma: ",
    "Impression à retirer illisible.": "Unreadable print to remove.",
    "Cette impression n'est déjà plus dans les listes : rafraîchis la page.":
        "This print is already gone from the lists: refresh the page.",
    "Impression retirée des listes.": "Print removed from the lists.",
    "%d cote(s) déjà tapée(s) effacée(s).": "%d dimension(s) already typed deleted.",
    "Mesures remises à zéro : l'apprentissage repart de la physique seule.":
        "Readings reset: learning starts again from physics alone.",
    "L'ancien fichier est gardé à côté, sous le nom %s (le plugin ne le lit plus).":
        "The old file is kept alongside, under the name %s (the plugin no longer reads it).",
    "Automatique (Orca : %s)": "Automatic (Orca: %s)",
    "Automatique (langue d'Orca non lue ; système : %s)": "Automatic (Orca's language not read; system: %s)",
    "Automatique (celle d'Orca)": "Automatic (same as Orca)",
    "Réponse d'Orca : %s": "Orca's answer: %s",
    "%s : %s%s (%s)": "%s: %s%s (%s)",
    "Piece (atelier)": "Room (workshop)",
    "Figeage (Tg/Vicat)": "Setting point (Tg/Vicat)",

    "matière inconnue (export introuvable dans le journal) : mesure ignorée":
        "unknown material (export not found in the log): reading ignored",
    "mesure aberrante (écart de %s mm avec la prédiction faite sans elle) : signalée, pas prise en compte":
        "outlier reading (%s mm away from the prediction made without it): flagged, not used",
    "%s (famille %s)": "%s (%s family)",
    "Apprentissage : pas encore de mesure exploitable, prediction physique seule (ampleur 1,00, maintien du plateau 0, retrait en hauteur 1,00).":
        "Learning: no usable reading yet, physical prediction only (strength 1.00, bed hold 0, height shrinkage 1.00).",
    "Imprimante : sans compensation, les contours sortent %s de %s mm par côté (largeur du trait). Dans Orca, règle « Compensation XY du contour » à %s mm et « Compensation XY des trous » à %s mm":
        "Printer: without compensation, outlines come out %s by %s mm per side (line width). In Orca, set \"X-Y contour compensation\" to %s mm and \"X-Y hole compensation\" to %s mm",
    "de 0,05 mm à la fois": "by 0.05 mm at a time",
    "de %s mm": "by %s mm",
    "Imprimante : là où le remplissage plein touche directement la paroi extérieure (une seule paroi, comme sur la couche du dessus), il la pousse de %s fois son chevauchement (± %s, %s)":
        "Printer: where solid infill touches the outer wall directly (a single wall, as on the top layer), it pushes it by %s times its overlap (± %s, %s)",
    "juste au-dessus du bas (1 à 2 mm du plateau)": "just above the bottom (1 to 2 mm from the bed)",
    "juste sous le dessus (1 à 2 mm sous le dessus)": "just under the top (1 to 2 mm below the top surface)",
    "export %s introuvable dans le journal du plugin : mesure ignorée": "export %s not found in the plugin log: reading ignored",
    "écart de plus de 5 %% avec la cote voulue (%s / %s) : faute de frappe ?":
        "more than 5 %% away from the intended dimension (%s / %s): typing mistake?",
    "hauteur totale : export introuvable dans le journal, ou fait en calcul rapide : mesure ignorée":
        "total height: export not found in the log, or made with the quick calculation: reading ignored",
    "retrait en hauteur prévu nul : mesure ignorée": "predicted height shrinkage is zero: reading ignored",
    "trop près du plateau pour apprendre": "too close to the bed to learn from",
    "hauteur d'une impression plus ancienne : seule la dernière pièce mesurée compte pour la première couche (le Z offset a pu être réglé depuis). Rien à effacer.":
        "height of an older print: only the last measured part counts for the first layer (the Z offset may have been adjusted since). Nothing to delete.",
    "Apprentissage : %d mesure(s) utilisee(s), precision de tes lectures %.3f mm, ecart restant d'une mesure a l'autre %.3f mm.":
        "Learning: %d reading(s) used, precision of your readings %.3f mm, remaining scatter from one reading to the next %.3f mm.",
    "  %s : %d largeur(s), %d hauteur(s), %d impression(s)": "  %s: %d width(s), %d height(s), %d print(s)",
    "    ampleur du retrait   %.2f +/- %.2f   (1 = physique seule)": "    shrinkage strength   %.2f +/- %.2f   (1 = physics alone)",
    "    maintien du plateau  %.2f +/- %.2f   (0 = aucun, 1 = le bas garde sa forme collee)":
        "    bed hold             %.2f +/- %.2f   (0 = none, 1 = the bottom keeps its stuck shape)",
    "    retrait en hauteur   %.2f +/- %.2f": "    height shrinkage     %.2f +/- %.2f",
    "    verification : il faut au moins 2 impressions mesurees de ce filament":
        "    check: at least 2 measured prints of this filament are needed",
    "  autres filaments appris : ": "  other filaments learned: ",
    "%s (ampleur %.2f)": "%s (strength %.2f)",
    "  temperature de mesure prise en compte sur %d ligne(s) (%s)": "  measuring temperature taken into account on %d line(s) (%s)",
    "jusqu'a %.3f mm de correction": "up to %.3f mm of correction",
    "  temperature de mesure non notee sur %d ligne(s) : supposee egale a celle de l'atelier de la fiche (%.0f degC). Note-la dans la colonne temp_mesure_c : 1 degC d'ecart fausse la mesure d'environ 2 %% du retrait.":
        "  measuring temperature not noted on %d line(s): assumed equal to the room temperature of the settings (%.0f degC). Note it in the temp_mesure_c column: 1 degC of difference skews the reading by about 2 %% of the shrinkage.",
    "  %s ligne %s : %s": "  %s line %s: %s",
    " (actuellement %s et %s)": " (currently %s and %s)",
    " (si tu changes rotation_distance dans Klipper, retire les anciennes lignes de mesures.csv).":
        " (if you change rotation_distance in Klipper, remove the old lines from mesures.csv).",
    " ; derrière une paroi intérieure, il ne la pousse pas (d'après %d mesure(s)). Le plugin rentre d'autant les seules couches concernées.":
        "; behind an inner wall, it does not push it (from %d reading(s)). The plugin pulls in only the layers concerned, by that amount.",
    " ; derrière une paroi intérieure, de %s fois (± %s, %s). Le plugin rentre ces couches d'autant.":
        "; behind an inner wall, by %s times (± %s, %s). The plugin pulls these layers in by that amount.",
    "Imprimante : le bas de la pièce ne déborde pas (d'après %d mesure(s) du bas, pied à coulisse à plat) : rien à rentrer.":
        "Printer: the bottom of the part does not stick out (from %d bottom reading(s), caliper laid flat): nothing to pull in.",
    "Imprimante : le haut de la pièce ne déborde pas (d'après %d mesure(s) du haut) : rien à rentrer.":
        "Printer: the top of the part does not stick out (from %d top reading(s)): nothing to pull in.",
    "Imprimante : les ronds sortent plus petits que voulu, d'autant plus qu'ils sont petits (%s mm² ± %s, appris sur %d mesure(s) de paroi courbe) : un rond de 15 mm perd %s mm au diamètre, un rond de 40 mm %s mm. Le plugin écarte chaque paroi courbe du centre de sa courbe d'autant ; les faces droites ne bougent pas.":
        "Printer: rounds come out smaller than intended, the more so the smaller they are (%s mm² ± %s, learned from %d curved-wall reading(s)): a 15 mm round loses %s mm on its diameter, a 40 mm round %s mm. The plugin moves each curved wall away from the centre of its curve by that amount; straight faces do not move.",
    "température de mesure %s °C hors limites (0 à 45) : mesure ignorée": "measuring temperature %s °C out of range (0 to 45): reading ignored",
    "modele simplifie": "simplified model",
    "impression introuvable dans le journal du plugin : mesure ignorée (si elle a été imprimée sans le plugin, choisis « Imprimée sans le plugin » dans l'onglet Mesures, ou mets non dans la colonne avec_plugin)":
        "print not found in the plugin log: reading ignored (if it was printed without the plugin, choose \"Printed without the plugin\" in the Measurements tab, or put non in the avec_plugin column)",
    "    ecart restant sur tes mesures : %.0f %% du retrait (dont %.0f %% de precision de lecture)":
        "    remaining error on your readings: %.0f %% of the shrinkage (of which %.0f %% is reading precision)",
    "    incertitude de la prediction : +/- %.0f %% du retrait": "    prediction uncertainty: +/- %.0f %% of the shrinkage",
    "objectif < %.0f %% pas encore atteint": "goal < %.0f %% not reached yet",
    "objectif < %.0f %% atteint": "goal < %.0f %% reached",
    "    verification sur %d impression(s) non utilisee(s) : erreur %.0f %% du retrait -> %s":
        "    check on %d print(s) left out: error %.0f %% of the shrinkage -> %s",
    "plus larges": "wider",
    "plus étroits": "narrower",
    "tes contours": "your outlines",
    "Compensation XY du contour": "X-Y contour compensation",
    "Compensation XY des trous": "X-Y hole compensation",
    "tes trous": "your holes",
    "grands": "large",
    "petits": "small",
    "larges": "wide",
    "étroits": "narrow",
    "Imprimante : étirement des axes appris et compensé par le plugin : ": "Printer: axis stretch learned and compensated by the plugin: ",
    "valeur de départ": "starting value",
    "Imprimante : le bas de la pièce (premiers millimètres au-dessus du plateau) déborde de %s mm par côté (± %s, appris sur %d mesure(s) du bas, pied à coulisse à plat) : le plugin le rentre selon une courbe douce qui s'efface vers 3,5 mm de haut. La première couche reste réglée par la compensation de patte d'éléphant d'Orca.":
        "Printer: the bottom of the part (first millimetres above the bed) sticks out by %s mm per side (± %s, learned from %d bottom reading(s), caliper laid flat): the plugin pulls it in along a smooth curve that fades out around 3.5 mm high. The first layer is still handled by Orca's elephant foot compensation.",
    "Imprimante : le haut de la pièce (derniers millimètres sous le dessus) déborde de %s mm par côté (± %s, appris sur %d mesure(s) du haut) : le plugin le rentre selon une courbe douce qui s'efface vers 3,5 mm sous le dessus.":
        "Printer: the top of the part (last millimetres under the top surface) sticks out by %s mm per side (± %s, learned from %d top reading(s)): the plugin pulls it in along a smooth curve that fades out around 3.5 mm below the top.",
    "Imprimante : %s, la pièce %s de %s mm par côté (± %s, d'après tes mesures à cet endroit) : le plugin %s d'autant sur cette zone.":
        "Printer: %s, the part %s by %s mm per side (± %s, from your readings there): the plugin %s by that amount in this zone.",
    "Imprimante : les ronds ne sortent pas plus petits que les faces droites (d'après %d mesure(s) de paroi courbe) : rien à corriger.":
        "Printer: rounds do not come out smaller than straight faces (from %d curved-wall reading(s)): nothing to correct.",
    "hauteur %s mm hors de la pièce exportée : mesure ignorée": "height %s mm is outside the exported part: reading ignored",
    "  %s : pas encore mesure ; depart tire %s : ampleur %.2f +/- %.2f, maintien du plateau %.2f, retrait en hauteur %.2f.":
        "  %s: not measured yet; starting point taken %s: strength %.2f +/- %.2f, bed hold %.2f, height shrinkage %.2f.",
    "  %s : pas encore mesure, valeurs physiques (les defauts de l'imprimante appris servent quand meme).":
        "  %s: not measured yet, physical values (the printer errors already learned are still used).",
    "la meme que celle de l'atelier : rien a corriger": "same as the room temperature: nothing to correct",
    "plus haute": "taller",
    "plus basse": "shorter",
    "pas assez écrasée": "not squished enough",
    "trop écrasée": "squished too much",
    "Descends": "Lower",
    "Monte": "Raise",
    "appris sur %d mesure(s) du haut": "learned from %d top reading(s)",
    "valeur prudente : la paroi intérieure encaisse l'essentiel": "cautious value: the inner wall takes most of the push",
    "des autres filaments %s mesures": "from the other measured %s filaments",
    "Imprimante : « %s » est à %s mm dans Orca, alors que tes mesures montrent que %s sortent à la bonne taille sans elle (le plugin corrige déjà le retrait). Remets-la à 0 : sinon %s sortent %s mm trop %s.":
        "Printer: \"%s\" is set to %s mm in Orca, but your readings show that %s come out at the right size without it (the plugin already corrects shrinkage). Set it back to 0: otherwise %s come out %s mm too %s.",
    "appris sur %d mesure(s)": "learned from %d reading(s)",
    "déborde": "sticks out",
    "est rentrée": "is pulled in",
    "la rentre": "pulls it in",
    "la ressort": "pushes it back out",
    # ------------------------------------------------------------------ piece test
    "tout en bas (pied de la pièce) : pied à coulisse à plat sur la table, sans la pièce de 1 €":
        "very bottom (foot of the part): caliper laid flat on the table, without the coin",
    "bas : pied à coulisse à plat, posé sur une pièce de 1 € pour passer au-dessus du pied de la pièce":
        "bottom: caliper laid flat on a coin (about 2 mm thick) to clear the foot of the part",
    "milieu": "middle",
    "bas": "bottom",
    "haut": "top",
    "haut : mâchoires juste sous le bord": "top: jaws just under the rim",
    "tout en haut (couche du dessus) : dessus des mâchoires au ras du bord": "very top (top layer): top of the jaws flush with the rim",
    "hauteur totale : moyenne de 4 points autour du bord": "total height: average of 4 points around the rim",
    "trou %s : becs intérieurs juste sous le bord": "hole %s: inside jaws just under the rim",
    "extérieur %s, %s": "outside %s, %s",
    # ------------------------------------------------------------------ plan de mesure
    "la largeur du trait (elle décale l'extérieur et les trous en sens inverse)":
        "the line width (it shifts outside sizes and holes in opposite directions)",
    "l'étirement de l'axe X": "the stretch of the X axis",
    "l'étirement de l'axe Y": "the stretch of the Y axis",
    "la première couche (Z offset)": "the first layer (Z offset)",
    "la poussée du remplissage plein sur la paroi": "the push of solid infill on the wall",
    "le débord du bas de la pièce": "how much the bottom of the part sticks out",
    "le débord du haut de la pièce": "how much the top of the part sticks out",
    "la zone juste au-dessus du bas de la pièce": "the zone just above the bottom of the part",
    "la zone juste sous le dessus de la pièce": "the zone just under the top of the part",
    "le resserrement des ronds (plus ils sont petits, plus ils sortent petits)":
        "the tightening of rounds (the smaller they are, the smaller they come out)",
    "l'ampleur du retrait de ce filament": "the shrinkage strength of this filament",
    "le maintien par le plateau (le bas se retracte moins)": "the hold of the bed (the bottom shrinks less)",
    "le retrait en hauteur": "the height shrinkage",
    "par l'avant": "from the front",
    "par l'arrière": "from the back",
    "par la gauche": "from the left",
    "par la droite": "from the right",
    "en haut": "from the top",
    "en dessous": "from underneath",
    "tout en bas": "very bottom",
    "tout en haut": "very top",
    "près du bas": "near the bottom",
    "sous le dessus": "under the top",
    "Hauteur totale : jauge de profondeur ou mâchoires, en 4 points du dessus plat ; note la moyenne.":
        "Total height: depth rod or jaws, at 4 points of the flat top; note the average.",
    "Mâchoires extérieures entre %s et %s mm du plateau (n'importe où dans cette bande), amenées %s, dans le sens %s.":
        "Outside jaws between %s and %s mm above the bed (anywhere in this band), brought in %s, along %s.",
    "Hauteur totale": "Total height",
    "Extérieur, sens %s, à %s mm": "Outside, along %s, at %s mm",
    "pièce retournée, ": "part turned over, ",
    "Becs intérieurs dans le trou, %sà environ %s mm de son ouverture (%s), dans le sens %s.":
        "Inside jaws in the hole, %sabout %s mm from its opening (%s), along %s.",
    "Tout en bas : pièce et pied à coulisse posés à plat sur la table, mâchoires amenées %s, dans le sens %s.":
        "Very bottom: part and caliper laid flat on the table, jaws brought in %s, along %s.",
    "Juste au-dessus du bas : avec le bout fin des mâchoires, 1 à 2 mm au-dessus de la table (au-dessus du bord du bas, sans le toucher), mâchoires amenées %s, dans le sens %s.":
        "Just above the bottom: with the thin tip of the jaws, 1 to 2 mm above the table (above the bottom edge, without touching it), jaws brought in %s, along %s.",
    "Juste sous le dessus : avec le bout fin des mâchoires, 1 à 2 mm sous le dessus de la pièce (sous le bord du haut, sans le toucher), mâchoires amenées %s, dans le sens %s.":
        "Just under the top: with the thin tip of the jaws, 1 to 2 mm below the top of the part (under the top edge, without touching it), jaws brought in %s, along %s.",
    "Tout en haut : dessus des mâchoires au ras du dessus de la pièce, mâchoires amenées %s, dans le sens %s.":
        "Very top: top of the jaws flush with the top of the part, jaws brought in %s, along %s.",
    "Trou, sens %s, à %s mm": "Hole, along %s, at %s mm",
    "Juste au-dessus du bas (1 à 2 mm de la table), sens %s": "Just above the bottom (1 to 2 mm from the table), along %s",
    "Juste sous le dessus (1 à 2 mm plus bas), sens %s": "Just under the top (1 to 2 mm lower), along %s",
    "Tout en bas (pied de la pièce), sens %s": "Very bottom (foot of the part), along %s",
    "Tout en haut (au ras du dessus), sens %s": "Very top (flush with the top), along %s",
    "Tout en haut (couche du dessus), sens %s": "Very top (top layer), along %s",
    "Apprend surtout ": "Mostly teaches ",
    " et ": " and ",
    # ------------------------------------------------------------------ onglet : messages
    "mesures.csv est ouvert dans LibreOffice Calc. Ferme-le avant d'enregistrer ici : sinon, quand tu l'enregistreras dans Calc, il effacera ce que tu as tapé ici.":
        "mesures.csv is open in LibreOffice Calc. Close it before saving here: otherwise, when you save it in Calc, it will erase what you typed here.",
    "%s (%g mm), sens %s": "%s (%g mm), along %s",
    "Trou en %s (%g mm), sens %s": "Hole, %s (%g mm), along %s",
    "Pas encore de mesure exploitable pour l'apprentissage.": "No usable reading for learning yet.",
    "Choisis l'impression de la pièce test.": "Choose the print of the test part.",
    "Mesures illisibles.": "Readings could not be read.",
    "Cette impression n'est plus dans mesures.csv. Rafraîchis la page.": "This print is no longer in mesures.csv. Refresh the page.",
    "Impression introuvable dans le journal du plugin. Rafraîchis la page.": "Print not found in the plugin log. Refresh the page.",
    "Donne le nom de la pièce (celui de l'objet dans Orca).": "Give the name of the part (the object's name in Orca).",
    "Choisis le sens de la mesure.": "Choose the direction of the reading.",
    "Donne la cote voulue, celle du modèle 3D, en mm.": "Give the intended dimension, the one of the 3D model, in mm.",
    "Tape au moins une lecture du pied à coulisse.": "Type at least one caliper reading.",
    "Plan de mesure introuvable pour cette pièce. Rafraîchis la page.": "Measuring plan not found for this part. Refresh the page.",
    "Ligne à supprimer illisible.": "The line to delete could not be read.",
    "Apprentissage refait sur %d mesure(s).": "Learning redone on %d reading(s).",
    " %d mise(s) de côté : la raison est dans « Précision ».": " %d set aside: the reason is in “Precision”.",
    "Enregistré : %d cote(s) sur %d.": "Saved: %d of %d dimension(s).",
    "Mesure ajoutée.": "Reading added.",
    "Action inconnue : %s": "Unknown action: %s",
    "J'ai ouvert le dossier de la pièce test : glisse %s dans la fenêtre d'Orca, ou importe-le avec Ctrl+I.":
        "I opened the test piece folder: drag %s into the Orca window, or import it with Ctrl+I.",
    "Importe la pièce avec Ctrl+I, depuis ce dossier : %s": "Import the part with Ctrl+I, from this folder: %s",
    "Dossier du plugin ouvert : choisis %s.": "Plugin folder opened: pick %s.",
    "Impossible d'ouvrir le dossier. Son chemin : %s": "Could not open the folder. Its path: %s",
    "Pièce test envoyée à Orca…": "Test part sent to Orca…",
    "Orca n'a pas pu recevoir la pièce.": "Orca could not receive the part.",
    "La pièce test est sur le plateau, dans l'onglet Préparer. Garde son nom : c'est grâce à lui que le plugin la reconnaît.":
        "The test part is on the plate, in the Prepare tab. Keep its name: that is how the plugin recognises it.",
    "Pièce envoyée à Orca. Si elle n'apparaît pas dans l'onglet Préparer, clique sur « Ouvrir le dossier ».":
        "Part sent to Orca. If it does not appear in the Prepare tab, click “Open the folder”.",
    "Température illisible ou hors limites (0 à 45 °C) : « %s ».": "Temperature unreadable or out of range (0 to 45 °C): \"%s\".",
    "Valeur illisible (%s). Tape un nombre, avec une virgule ou un point.": "Unreadable value (%s). Type a number, with a comma or a point.",
    "Donne la hauteur de la mesure au-dessus du plateau, en mm.": "Give the height of the reading above the bed, in mm.",
    "Lecture illisible : %s. Tape un nombre, avec une virgule ou un point.": "Unreadable reading: %s. Type a number, with a comma or a point.",
    "Date illisible (exemple : 2026-12-04).": "Unreadable date (example: 2026-12-04).",
    "Choisis la matière.": "Choose the material.",
    "mesures.csv a changé entre-temps : rafraîchis la page puis recommence.": "mesures.csv changed in the meantime: refresh the page and try again.",
    "Ligne supprimée.": "Line deleted.",
    "Message illisible.": "Unreadable message.",
    "cote %s : cote voulue « %s »": "dimension %s: intended dimension \"%s\"",
    "plan %s : %s": "plan %s: %s",
    "Plan de mesure enregistré : %d cote(s).": "Measuring plan saved: %d dimension(s).",
    "Erreur du plugin : %s": "Plugin error: %s",
    "cote %s : « %s »": "dimension %s: \"%s\"",
    "rond": "round",
    # version 0.16
    "  ronds et trous de moins de %.0f mm de diametre corriges comme un rond de %.0f mm (plus petit rond exterieur mesure : la loi n'est pas verifiee en dessous).":
        "  rounds and holes under %.0f mm in diameter corrected like a %.0f mm round (smallest outer round measured: the law is not checked below it).",
    "%d couche(s) laissee(s) telle(s) quelle(s) par la verification": "%d layer(s) left as they were by the check",
    "Cote principale de la pièce. ": "Main dimension of the part. ",
    "Verification : %d couche(s) laissee(s) telle(s) quelle(s), le correctif y changeait trop la matiere deposee (couches %s). Le reste de la piece est corrige.":
        "Check: %d layer(s) left as they were, the correction changed the laid material too much there (layers %s). The rest of the part is corrected.",
    "couche refusee par la verification, laissee telle quelle": "layer refused by the check, left as it was",
    "par le dessous (pièce retournée, règle posée en travers)": "from below (part flipped over, caliper beam laid across it)",
    "par le dessus (règle du pied à coulisse posée en travers de la pièce)": "from above (caliper beam laid across the part)",
    # version 0.17.2 : ecrasement de la premiere couche
    "Imprimante : ta dernière pièce mesurée sort %s de %s mm (première couche %s), trop pour que le plugin le compense (au plus %s mm). %s la buse %s (Z offset).":
        "Printer: your last measured part comes out %s by %s mm (first layer %s), too much for the plugin to make up for (at most %s mm). %s the nozzle %s (Z offset).",
    "ecrasement de la premiere couche : %s sur la derniere impression mesuree. Pas encore compense : il faut 2 impressions de ce filament qui donnent le meme, a %s mm pres.":
        "first layer squish: %s on the last measured print. Not made up for yet: 2 prints of this filament must give the same, within %s mm.",
    "ecrasement de la premiere couche : %s puis %s mm sur les 2 dernieres impressions, trop different (Z offset retouche ?) : pas compense. La prochaine impression mesuree tranchera.":
        "first layer squish: %s then %s mm on the last 2 prints, too different (Z offset adjusted?): not made up for. The next measured print will decide.",
    "ecrasement de la premiere couche : %s, le meme sur les 2 dernieres impressions : negligeable, rien a compenser.":
        "first layer squish: %s, the same on the last 2 prints: negligible, nothing to make up for.",
    "ecrasement de la premiere couche : %s, le meme sur les 2 dernieres impressions : compense, les couches au-dessus de la premiere montent de %s mm (la premiere reste ecrasee pour l'accroche).":
        "first layer squish: %s, the same on the last 2 prints: made up for, the layers above the first one are raised by %s mm (the first one stays squished for adhesion).",
    "ecrasement de la premiere couche : %s, trop pour etre compense (au plus %s mm) : regle le Z offset.":
        "first layer squish: %s, too much to be made up for (at most %s mm): adjust the Z offset.",
    "couches du bas montees de %.2f mm (ecrasement de la premiere couche)":
        "bottom layers raised by %.2f mm (first layer squish)",
    "  Astuce : active « Precise Z height » dans Orca (Process, onglet Quality, groupe Precision, mode Advanced). Sans elle, la piece s'arrete a la couche la plus proche (58,08 mm au lieu de 58 avec des couches de 0,24 mm) et la hauteur ne tombe pas pile.":
        "  Tip: turn on \"Precise Z height\" in Orca (Process, Quality tab, Precision group, Advanced mode). Without it, the part stops at the nearest layer (58.08 mm instead of 58 with 0.24 mm layers) and the height is not exact.",
})
