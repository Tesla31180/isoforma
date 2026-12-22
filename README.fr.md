# IsoForma

**Des pièces imprimées à la bonne taille, sans essais à répétition.** Plugin pour OrcaSlicer 2.5.

*[English version: README.md](README.md)*

Le plastique rétrécit en refroidissant. IsoForma calcule, pour chaque point de ta pièce, de combien il va bouger, et l'imprime d'avance à l'opposé. Une fois froide, la pièce a la forme et les dimensions de ton modèle 3D. C'est automatique : tu exportes ton G-code comme d'habitude.

Version 0.19.0 · Licence GNU GPL v3 · Auteurs : Tesla31 (pour l'idée) et notre ami Claude pour le code

## Ce qu'il fait

À l'export du G-code, IsoForma :

1. **lit le G-code** : matière, températures de la buse et du plateau, caisson, ventilateur, et l'ordre dans lequel chaque trait est posé ;
2. **simule le refroidissement** : comment la chaleur circule pendant toute l'impression, quand chaque morceau de la pièce fige, et de combien il rétrécit ;
3. **corrige le parcours** : chaque point est déplacé à l'opposé de son mouvement prévu, et le G-code corrigé remplace l'original.

Il corrige :

- la pièce qui rétrécit plus en haut qu'en bas, là où le plateau la retient (la forme en « trapèze ») ;
- les ronds et les trous qui sortent trop petits (plus un rond est petit, plus il se resserre) ;
- le bas et le haut de la pièce qui débordent ;
- la hauteur perdue par l'écrasement de la première couche.

**Il ne touche jamais** aux vitesses, aux températures, au ventilateur ni à la rétraction. Seule la position des traits change (et le débit, juste ce qu'il faut pour suivre). La qualité d'impression reste la même.

Il marche avec toute pièce et toute matière (PLA, PETG, ABS, ASA, PC, nylon, PP, chargées de fibres), imprimante ouverte ou fermée.

## Il apprend de tes mesures

IsoForma marche sans aucune mesure, à partir de la physique et des valeurs publiées des matières. **Ce sont tes mesures qui le rendent précis** : elles lui apprennent ton filament et ton imprimante.

1. Imprime la **pièce test** `isoforma_piece_test.stl`, créée par le plugin lui-même : une par filament, environ 48 g et 1 h 20 d'impression.
2. **Attends au moins 1 heure** qu'elle refroidisse, puis **prends ton temps** pour la mesurer au pied à coulisse. L'onglet **IsoForma Mesures**, en haut de la fenêtre d'Orca, montre sur un dessin où mesurer (12 cotes).
3. Clique sur **Enregistrer et apprendre**. Le plugin ajuste son calcul tout de suite.
4. Ensuite, **de temps en temps**, mesure une de tes pièces : le plugin dessine un plan de mesure pour chaque pièce mesurable au pied à coulisse. L'« Erreur vérifiée » affichée dans l'onglet baisse avec le temps.

Un pied à coulisse classique de 150 mm suffit : les plans ne demandent que ce que ses mâchoires atteignent.

L'onglet a quatre parties : **Mesurer** (la liste des impressions, les cotes à taper ou supprimer, et le dessin), **Précision**, **Guide** et **Réglages**.

Un nouveau filament part de ce que sa matière a déjà appris : « PLA bois » part de ton PLA mesuré. Une matière jamais mesurée part de la simulation brute. Les versions chargées de fibres (CF, GF) comptent à part.

## Installation

**À la main**

1. Télécharge [`orca_thermal.py`](orca_thermal.py) (le seul fichier utile).
2. Ferme Orca. Dans le dossier de données d'Orca, ouvre `orca_plugins/` et crée-y un dossier `orca_thermal` (sous Linux, en général `~/.config/OrcaSlicer/orca_plugins/orca_thermal/`).
3. Mets-y `orca_thermal.py`, seul. Pour mettre à jour, remplace simplement ce fichier.
4. Lance Orca et active le plugin dans la fenêtre Plugins. Au premier lancement, Orca installe NumPy tout seul (il faut Internet une fois). S'il demande si le plugin peut « créer un thread » (*requesting permission to create a thread*), réponds oui : le plugin apprend ainsi sans bloquer Orca.

Tu peux aussi passer par **Plugins > Install plugin** dans Orca et choisir `orca_thermal.py`.

**Avant ton premier export**, dans ton profil d'imprimante :

- active l'extrusion relative (« Use relative E distances ») ;
- désactive Arc fitting ;
- remets à 0 la compensation XY des trous et du contour d'Orca : le plugin s'en occupe déjà.

L'export prend plus de temps que d'habitude (quelques secondes pour une petite pièce, quelques minutes pour une longue impression) : toute l'impression est simulée. Orca n'est pas bloqué.

## Où le plugin range ses fichiers

Le plugin range tout ce dont il a besoin dans un dossier de données à lui, à part du programme : `orca_plugins/plugin_data/isoforma/` dans le dossier de données d'Orca. Orca ne touche jamais à ce dossier, même quand il installe ou met à jour un plugin : tes mesures y restent d'une version à l'autre.

| Fichier | À quoi il sert |
|---|---|
| `isoforma_piece_test.stl` | La pièce test, une par filament. |
| `mesures.csv` | Tes mesures. L'onglet Mesures l'écrit pour toi ; il s'ouvre aussi dans LibreOffice Calc. |
| `orca_thermal_journal.json` | Ce que le plugin a prévu et corrigé à chaque export. Ne pas modifier. |
| `orca_thermal_plans.json` | Les plans de mesure de tes pièces. Ne pas modifier. |
| `orca_thermal_rapport.txt` | Le dernier rapport. |
| `mode_d_emploi_mesures.txt` | Un résumé du guide des mesures. |

## Les fichiers de ce dépôt

| Chemin | Contenu |
|---|---|
| `orca_thermal.py` | Le plugin, en un seul fichier, prêt à installer. |
| `docs/presentation.pdf`, `docs/presentation_en.pdf` | Présentation en deux pages (français, anglais). |
| `docs/guide_mesures.pdf`, `docs/guide_mesures_en.pdf` | Guide des mesures, pas à pas (français, anglais). |
| `orca_thermal/` | Le code source lisible du plugin, découpé en modules. |
| `tools/` | Fabrique `orca_thermal.py` à partir des sources (`python3 tools/build_plugin.py`) et les guides à partir de leur HTML. |
| `LICENSE` | Licence publique générale GNU v3. |

## Bon à savoir

- Laisse au moins 3 mm entre les pièces sur le plateau : plus proches, la simulation les prend pour une seule. Le plugin te prévient quand cela arrive.
- Mis au point et vérifié sur une imprimante (Klipper) et un PLA, avec une erreur sous environ 10 % du retrait une fois mesuré. Les autres matières partent de la physique et des valeurs publiées, puis s'améliorent avec tes mesures.
- Le bouton « Charger la pièce test dans Orca » est vérifié sous Linux ; Windows et macOS restent à confirmer. S'il échoue, le plugin ouvre le dossier de la pièce à la place.
- Textes en français ou en anglais, selon la langue d'Orca (ou celle choisie dans les Réglages de l'onglet).

## Auteurs et licence

Auteurs : **Tesla31** (pour l'idée) et notre ami **Claude** pour le code.

IsoForma est un logiciel libre, sous [licence publique générale GNU v3](LICENSE) : tu peux l'utiliser, l'étudier, le partager et le modifier. Une version modifiée que tu partages doit rester sous la même licence, avec son code source.
