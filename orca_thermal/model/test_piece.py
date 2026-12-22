"""Piece test d'apprentissage : tube creux de 120 mm de diametre, paroi 3 mm, 40 mm de haut.

Pourquoi cette forme :
  - assez grande pour que le retrait (environ 0,45 mm sur 120 mm en PLA) se lise au pied a
    coulisse : 10 % du retrait = 0,045 mm, plus de deux fois la precision d'un pied a coulisse ;
  - ronde : pas de coins qui se soulevent, pas de faces qui se creusent, meme retrait dans
    toutes les directions ;
  - une cote exterieure ET un trou : la largeur du trait decale l'une vers le haut et l'autre vers
    le bas, alors que le retrait les reduit toutes les deux : on peut separer les deux effets ;
  - trois hauteurs de mesure : le bas, tenu par le plateau, ne se retracte pas comme le haut ;
  - les deux bords (versions 0.8 et 0.8.2). Tout en haut : la couche du dessus sort plus large que la
    partie creuse, son remplissage plein poussant directement la paroi (model/solid_layers.py) ; sa
    mesure apprend cette poussee. Tout en bas : les premiers millimetres au-dessus du plateau sortent
    plus larges (pied de la piece) ; la mesure a plat sur la table apprend ce debord.
Quand on exporte un objet dont le nom contient KEY, le plugin ajoute les 13 lignes a remplir dans
mesures.csv ; l'onglet Mesures d'Orca les presente sous forme de formulaire.
"""
import math
import struct

from ..i18n import T

KEY = "orca_thermal_tour"
STL_NAME = "orca_thermal_tour_120.stl"
D_OUT, WALL, HEIGHT = 120.0, 3.0, 40.0
EDGE_LOW, EDGE_HIGH = 0.4, 39.6      # cases des bords : pied de la piece, couche du dessus
EDGE_BAND = 1.2                      # mm : epaisseur prise en compte au bord (contact des machoires)
LOW_Z = 3.0                          # case « bas » : pied a coulisse pose sur une piece de 1 euro
COIN = 2.33                          # mm : epaisseur d'une piece de 1 euro
FACET = 0.018                        # mm : le rond Ø120 est tranche en ~180 segments droits, le pied a coulisse lit les plats
JAW = 3.0                            # mm : epaisseur des machoires d'un pied a coulisse (bande touchee)
GUIDE_NAME = "mode_d_emploi_mesures.txt"


def mesh(d_out=D_OUT, wall=WALL, h=HEIGHT, n=360):
    """Triangles (liste de 3 sommets) d'un tube ferme, normales vers l'exterieur (sens direct)."""
    ro, ri = d_out / 2.0, d_out / 2.0 - wall
    pts = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    tris = []
    for i in range(n):
        c0, s0 = pts[i]
        c1, s1 = pts[(i + 1) % n]
        o0b, o1b = (ro * c0, ro * s0, 0.0), (ro * c1, ro * s1, 0.0)
        o0t, o1t = (ro * c0, ro * s0, h), (ro * c1, ro * s1, h)
        i0b, i1b = (ri * c0, ri * s0, 0.0), (ri * c1, ri * s1, 0.0)
        i0t, i1t = (ri * c0, ri * s0, h), (ri * c1, ri * s1, h)
        tris += [(o0b, o1b, o1t), (o0b, o1t, o0t)]        # paroi exterieure
        tris += [(i0b, i1t, i1b), (i0b, i0t, i1t)]        # paroi interieure (normale vers l'axe)
        tris += [(o0t, o1t, i1t), (o0t, i1t, i0t)]        # dessus
        tris += [(o0b, i1b, o1b), (o0b, i0b, i1b)]        # dessous
    return tris


def _normal(a, b, c):
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    L = math.sqrt(sum(x * x for x in n)) or 1.0
    return tuple(x / L for x in n)


def write_stl(path, tris=None):
    tris = tris if tris is not None else mesh()
    with open(path, "wb") as f:
        f.write(b"IsoForma - piece test tube 120 x 40 mm".ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        for a, b, c in tris:
            f.write(struct.pack("<3f", *_normal(a, b, c)))
            for p in (a, b, c):
                f.write(struct.pack("<3f", *p))
            f.write(b"\0\0")
    return path


def edge_side(piece, z):
    """'bas' ou 'haut' si la mesure est une case de bord de la piece test, sinon None."""
    if KEY not in (piece or "").lower() or z is None:
        return None
    if z <= EDGE_BAND:
        return "bas"
    if z >= HEIGHT - EDGE_BAND:
        return "haut"
    return None


def jaw_band(piece, z):
    """(bas, haut) de la bande touchee par les machoires pour une case de la piece test dont la lecture
    est le plus large de la bande (pied a coulisse a plat), sinon None :
      tout en bas : a plat sur la table, jusqu'a la piece de 1 euro de la case suivante ;
      bas (3 mm)  : a plat sur la piece de 1 euro ;
      tout en haut : dessus des machoires au ras du bord."""
    if KEY not in (piece or "").lower() or z is None:
        return None
    if z <= EDGE_BAND:
        return (0.0, COIN)
    if abs(z - LOW_Z) < 0.5:
        return (COIN, COIN + JAW)
    if z >= HEIGHT - EDGE_BAND:
        return (HEIGHT - EDGE_BAND, HEIGHT + 1.0)
    return None


def template_rows(id_export, date_str, matiere, piece, filament=""):
    """Les 13 lignes a remplir dans mesures.csv pour un export de la piece test."""
    base = {"date": date_str, "matiere": matiere, "filament": filament, "piece": piece, "avec_plugin": "",
            "id_export": id_export}
    rows = []
    heights = ((EDGE_LOW, T("tout en bas (pied de la pièce) : pied à coulisse à plat sur la table, sans la"
                          " pièce de 1 €")),
               (LOW_Z, T("bas : pied à coulisse à plat, posé sur une pièce de 1 € pour passer au-dessus du pied"
                       " de la pièce")),
               (20, T("milieu")),
               (37, T("haut : mâchoires juste sous le bord")),
               (EDGE_HIGH, T("tout en haut (couche du dessus) : dessus des mâchoires au ras du bord")))
    for z, where in heights:
        for sens in ("X", "Y"):
            rows.append(dict(base, hauteur_mm=z, sens=sens, cote="ext", cote_voulue_mm=int(D_OUT),
                             remarque=T("extérieur %s, %s") % (sens, where)))
    for sens in ("X", "Y"):
        rows.append(dict(base, hauteur_mm=37, sens=sens, cote="int", cote_voulue_mm=int(D_OUT - 2 * WALL),
                         remarque=T("trou %s : becs intérieurs juste sous le bord") % sens))
    rows.append(dict(base, hauteur_mm="", sens="Z", cote="ext", cote_voulue_mm=int(HEIGHT),
                     remarque=T("hauteur totale : moyenne de 4 points autour du bord")))
    return rows


GUIDE = """IsoForma - mesures apres impression
=========================================

Le plugin apprend de tes mesures pour corriger son calcul. Plus tu mesures de pieces
(et de matieres) differentes, plus il devient juste. Le plus simple : l'onglet
"IsoForma Mesures" dans la fenetre principale d'Orca (formulaire, apprentissage
immediat). Les mesures y sont enregistrees dans mesures.csv, que tu peux aussi remplir
avec LibreOffice Calc : a l'ouverture, garde "Point-virgule" coche comme separateur, puis
enregistre au meme format (Conserver le format actuel).

1. La piece test (une seule, pour chaque filament)
   - D'ou elle sort : le plugin la cree tout seul dans son dossier, le meme que ce fichier :
     isoforma_piece_test.stl. Pour la charger : bouton "Charger la piece test dans Orca"
     de l'onglet IsoForma Mesures, ou dans Orca : Fichier > Importer > Importer 3MF/STL/STEP...
     (Ctrl+I), puis va dans ce dossier. Garde son nom : c'est grace a lui que le plugin la
     reconnait.
   - Une boite carree de 86 mm a paroi fine (3 mm, 10 mm de haut) autour d'une colonne a etages :
     rond de 70 mm, carre de 45 mm, ronds de 30 et 15 mm, 44 mm de haut, trou de 8 mm au centre.
     La boite apprend les parois fines (boites, tubes), la colonne les pieces pleines et les ronds.
   - Reglages habituels de la matiere, plugin actif. Exporte, imprime, decolle-la quand le
     plateau est froid et ATTENDS AU MOINS 1 HEURE a temperature de la piece avant de mesurer :
     une piece encore tiede parait plus grande et trompe la simulation.
   - Elle se mesure avec son plan de mesure (12 cotes), dans la partie "Mesurer" de
     l'onglet : le dessin montre ou poser le pied a coulisse pour chaque cote.
   - Cette seule piece suffit pour un premier essai reussi sur tes propres pieces. Ensuite,
     CONTINUE de mesurer une de tes pieces de temps en temps : la simulation devient de plus
     en plus juste, et le chiffre "Erreur verifiee" de l'onglet Mesures doit baisser avec le
     temps (il peut remonter un peu apres une forme nouvelle, puis redescend).

2. Comment mesurer
   - PRENDS TON TEMPS : tes mesures font la precision de la simulation. Une mesure baclee lui
     apprend une erreur. Le meme geste a chaque fois, sans ecraser, 3 lectures par cote.
   - Pied a coulisse propre, ferme a zero avant de commencer. Un pied a coulisse classique de
     150 mm suffit : le plan ne propose que ce que ses machoires (environ 40 mm) atteignent.
   - Le plan de mesure dit pour chaque cote ou poser le pied a coulisse : hauteur, sens (X ou
     Y), machoires exterieures ou becs interieurs. Clique dans une ligne : le dessin le montre.
   - Tout en bas : pied a coulisse a plat sur la table. Les machoires
     touchent alors le pied de la piece, plus large : le plugin apprend ce debord et le rentre.
     Tout en haut : dessus des machoires au ras du bord. Elles touchent la couche du dessus, que
     son remplissage plein pousse vers le dehors.
     Machoires a plat, le pied a coulisse lit toujours l'endroit le plus large qu'il touche : le
     plugin en tient compte.
   - Fais 3 lectures par cote (dans l'onglet Mesures d'Orca, ou colonnes mesure_1_mm a 3) en retirant
     le pied a coulisse entre chaque. Le plugin fait la moyenne et en deduit ta precision.
   - Note la temperature de la piece ou tu mesures (onglet Mesures ou colonne temp_mesure_c, un thermometre
     d'interieur suffit). Une piece mesuree a 26 degC au lieu de 20 paraît plus grande
     d'environ 12 % de son retrait : le plugin la ramene a la temperature de la fiche.
   - Evite la couture.
   - Mesurer beaucoup ne derange pas le plugin : plus il a de mesures, plus il est sur. Ce qui
     peut le tromper, c'est une erreur toujours dans le meme sens : serrer toujours trop fort,
     mesurer une piece encore tiede, un pied a coulisse mal remis a zero. Et apres un gros
     changement sur l'imprimante (plateau, buse, autre machine), les anciennes mesures
     decrivent une imprimante qui n'existe plus : bouton "Repartir de zero" dans la partie
     "Reglages" de l'onglet (l'ancien fichier est garde a cote, sous un nom date).
   - Une impression annulee attend toujours ses mesures dans la liste : bouton "Retirer de
     la liste", dans la partie "Mes impressions" de l'onglet.

3. Tes propres pieces
   Le plus simple : la partie "Mesurer" de l'onglet Mesures d'Orca. A chaque
   export, le plugin y dessine un plan de mesure de chaque piece (vue de face et coupes, comme
   sur un plan de CAO) avec jusqu'a 8 cotes (12 pour la piece test) choisies pour lui apprendre le plus : endroit, sens,
   becs exterieurs ou interieurs, et pourquoi. Tape tes lectures a cote du dessin. Une cote du
   plan que tu ne peux pas mesurer : laisse-la vide. Pour une autre cote : "Ajouter une
   cote libre", dans "Mes impressions". Dans
   mesures.csv, ajoute une ligne par cote : date, matiere, filament (nom du profil dans Orca, facultatif),
   nom de la piece dans Orca, hauteur de la mesure (mm), sens (X, Y, D pour un diametre
   quelconque, Z pour une hauteur totale), cote (ext ou int pour un trou), cote voulue, tes
   lectures, la temperature au moment de la mesure, avec_plugin (oui / non).
   Une piece de moins de 50 mm apprend peu : son retrait est plus petit que la precision
   d'un pied a coulisse.
   Plusieurs copies identiques sur le plateau : un seul plan, mesure l'une d'elles. Une piece
   trop compliquee pour le pied a coulisse (forme organique, tout en angles) n'a pas de plan :
   pas grave, elle est quand meme corrigee, et tu mesureras une autre piece une autre fois.
   Pas besoin de mesurer chaque impression : une piece bien mesuree de temps en temps suffit.
   Laisse au moins 3 mm entre les pieces : plus proches, la simulation les prend pour une seule.

4. Ce que le plugin apprend (onglet Mesures d'Orca, et rapport dans la fenetre du plugin)
   - l'ampleur du retrait de chaque filament (chaque profil de filament d'Orca apprend a
     part, en partant de ce que sa matiere a deja appris, ou de la simulation brute : donne un profil a part a ton
     PLA bois ou a ton PLA soie pour qu'ils ne se melangent pas avec ton PLA normal) ;
   - le maintien du plateau (le bas, colle, se retracte moins) ;
   - le retrait en hauteur ;
   - la poussee du remplissage plein sur les parois (mesure "tout en haut") :
     forte la ou il touche directement la paroi exterieure (une seule paroi, comme sur la couche
     du dessus), faible derriere une paroi interieure, presque nulle derriere deux ;
   - le debord du pied de la piece, les premiers millimetres au-dessus du plateau (case "tout
     en bas") : le plugin le rentre selon une courbe douce ;
   - les defauts propres a ton imprimante : largeur du trait et premiere couche (il te
     donne le reglage a changer), etirement des axes (il le compense). Il part du principe
     que tes axes (et leur equerre) sont regles dans Klipper, rotation_distance sur sa valeur
     theorique : si tu les as
     regles en mesurant une piece imprimee, remets la valeur theorique.
   Il signale aussi une compensation faite deux fois (Compensation XY des trous ou du contour
   reglee dans Orca alors que le plugin corrige deja), et le Z offset a changer, par pas de
   0,05 mm (rien a effacer : seule la hauteur de la derniere piece mesuree compte).
   Tes anciennes mesures restent utiles d'une version du plugin a l'autre : le journal garde
   ce que chaque export a vraiment applique, et chaque mesure lui est comparee.
   Deux impressions ne sortent jamais tout a fait pareil : le plugin en tient compte et ne
   prend pas cet ecart pour un defaut a corriger.
   Il affiche aussi l'erreur restante, et la verifie sur des impressions qu'il n'a pas
   utilisees pour apprendre (il faut au moins 2 impressions mesurees du meme filament).
"""


GUIDE_NAME_EN = "measuring_instructions.txt"
GUIDE_EN = """IsoForma - measuring after printing
=======================================

The plugin learns from your readings to correct its calculation. The more different parts
(and materials) you measure, the more accurate it gets. The easiest way: the
"IsoForma Measurements" tab in Orca's main window (form, immediate learning). The
readings are stored there in mesures.csv, which you can also fill in with LibreOffice
Calc: when opening it, keep "Semicolon" ticked as the separator, then save in the same
format (Keep current format).

1. The test part (only one, for each filament)
   - Where it comes from: the plugin creates it by itself in its folder, the same as this
     file: isoforma_piece_test.stl. To load it: "Load the test part into Orca" button in the
     IsoForma Measurements tab, or in Orca: File > Import > Import 3MF/STL/STEP...
     (Ctrl+I), then go to this folder. Keep its name: that is how the plugin recognises it.
   - A 86 mm square thin-walled box (3 mm wall, 10 mm high) around a stepped column: 70 mm
     round, 45 mm square, 30 and 15 mm rounds, 44 mm high, 8 mm hole in the centre. The box
     teaches thin walls (boxes, tubes), the column solid parts and rounds.
   - Usual settings for the material, plugin on. Export, print, remove it when the bed is
     cold and WAIT AT LEAST 1 HOUR at room temperature before measuring: a part that is still
     warm looks bigger and misleads the simulation.
   - It is measured with its measuring plan (12 dimensions), in the "Measure" section of
     the tab: the drawing shows where to put the caliper for each one.
   - This single part is enough for a successful first try on your own parts. After that,
     KEEP measuring one of your parts from time to time: the simulation gets more and more
     accurate, and the "Checked error" figure in the Measurements tab should go down over time
     (it can go up a little after a new shape, then comes back down).

2. How to measure
   - TAKE YOUR TIME: your readings make the simulation precise. A rushed reading teaches it an
     error. The same gesture every time, without squeezing, 3 readings per dimension.
   - Clean caliper, closed at zero before starting. A standard 150 mm caliper is enough: the
     plan only offers what its jaws (about 40 mm) can reach.
   - The measuring plan says for each dimension where to put the caliper: height, direction
     (X or Y), outside jaws or inside jaws. Click in a row: the drawing shows it.
   - Very bottom: caliper laid flat on the table. The jaws then touch
     the foot of the part, which is wider: the plugin learns this overhang and pulls it in.
     Very top: top of the jaws flush with the rim. They touch the top layer, which its
     solid infill pushes outwards.
     With the jaws laid flat, the caliper always reads the widest place it touches: the
     plugin takes this into account.
   - Take 3 readings per dimension (in the Measurements tab of Orca, or columns mesure_1_mm
     to 3), removing the caliper between each. The plugin averages them and works out your
     precision.
   - Note the temperature of the room where you measure (Measurements tab or column
     temp_mesure_c, an indoor thermometer is enough). A part measured at 26 degC instead of
     20 looks larger by about 12 % of its shrinkage: the plugin brings it back to the
     temperature of the settings.
   - Avoid the seam.
   - Measuring a lot does not upset the plugin: the more readings it has, the surer it is.
     What can mislead it is an error always in the same direction: always squeezing too
     hard, measuring a part that is still warm, a caliper not set back to zero. And after a
     big change on the printer (bed, nozzle, another machine), the old readings describe a
     printer that no longer exists: "Start from scratch" button in the "Settings"
     section of the tab (the old file is kept alongside, under a dated name).
   - A cancelled print still waits for its readings in the list: "Remove from the list"
     button, in the "My prints" section of the tab.

3. Your own parts
   The easiest way: the "Measure" section of the Measurements tab of Orca. At each
   export, the plugin draws there a measuring plan of each part (front view and sections,
   like a CAD drawing) with up to 8 dimensions (12 for the test part) chosen to teach it the most: place,
   direction, outside or inside jaws, and why. Type your readings next to the drawing. A
   dimension of the plan that you cannot measure: leave it empty. For another dimension:
   "Add a free dimension", in "My prints". In mesures.csv, add
   one line per dimension: date, matiere (material), filament (profile name in Orca,
   optional), name of the part in Orca, height of the reading (mm), sens (X, Y, D for any
   diameter, Z for a total height), cote (ext, or int for a hole), intended dimension, your
   readings, the temperature when measuring, avec_plugin (oui = yes / non = no).
   A part smaller than 50 mm teaches little: its shrinkage is smaller than the precision
   of a caliper.
   Several identical copies on the bed: only one plan, measure any one of them. A part too
   complicated for a caliper (organic shape, all angles) has no plan: no problem, it is still
   corrected, and you will measure another part another time.
   No need to measure every print: one part measured well from time to time is enough.
   Leave at least 3 mm between parts: any closer, the simulation takes them for a single one.

4. What the plugin learns (Measurements tab of Orca, and report in the plugin window)
   - the shrinkage strength of each filament (each Orca filament profile learns
     separately, starting from what its material has already learned, or from the raw simulation: give your wood PLA or
     your silk PLA a profile of its own so that they do not get mixed with your normal PLA);
   - the hold of the bed (the bottom, stuck, shrinks less);
   - the height shrinkage;
   - the push of solid infill on the walls ("very top" reading): strong where
     it touches the outer wall directly (a single wall, as on the top layer), weak behind
     an inner wall, almost none behind two;
   - the overhang of the foot of the part, the first millimetres above the bed ("very
     bottom" box): the plugin pulls it in along a smooth curve;
   - the tightening of rounds: the smaller a round is, the smaller it comes out; the
     plugin moves curved walls away from their centre accordingly;
   - the errors specific to your printer: line width and first layer (it gives you the
     setting to change), axis stretch (it compensates it). It assumes that your axes (and
     their squareness) are set in Klipper, with rotation_distance at its theoretical value:
     if you tuned them by measuring a printed part, put the theoretical value back.
   It also reports a compensation done twice (X-Y hole or contour compensation set in Orca
   while the plugin already corrects), and the Z offset to change, in steps of 0.05 mm
   (nothing to delete: only the height of the last measured part counts).
   Your old readings stay useful from one plugin version to the next: the log keeps what
   each export really applied, and each reading is compared with it.
   Two prints never come out exactly the same: the plugin takes this into account and does
   not mistake this difference for an error to correct.
   It also shows the remaining error, and checks it on prints it did not use for learning
   (at least 2 measured prints of the same filament are needed).
"""


def write_guide(path, lang="fr"):
    with open(path, "w", encoding="utf-8") as f:
        f.write(GUIDE_EN if lang == "en" else GUIDE)
    return path
