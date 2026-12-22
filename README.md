# IsoForma

**Printed parts at the right size, without repeated trials.** Plugin for OrcaSlicer 2.5.

*[Version française : README.fr.md](README.fr.md)*

Plastic shrinks as it cools. IsoForma works out, for every point of your part, how far it will move, and prints it the opposite way in advance. Once cold, the part has the shape and the dimensions of your 3D model. It is automatic: you export your G-code as usual.

Version 0.19.0 · License GNU GPL v3 · Authors: Tesla31 (for the idea) and our friend Claude for the code

## What it does

When you export the G-code, IsoForma:

1. **reads the G-code**: material, nozzle and bed temperatures, enclosure, fan, and the order in which every line is laid down;
2. **simulates the cooling**: how heat flows during the whole print, when each piece of the part sets, and how much it shrinks;
3. **corrects the toolpath**: every point is moved opposite to its predicted movement, and the corrected G-code replaces the original.

It corrects:

- the part that shrinks more at the top than at the bottom, where the bed holds it (the "trapezoid" shape);
- rounds and holes that come out too small (the smaller the round, the more it tightens);
- the bottom and the top of the part that stick out;
- the height lost to the squished first layer.

**It never touches** speeds, temperatures, fan or retraction. Only the position of the lines changes (and the flow, just enough to follow). Your print quality stays the same.

It works with any part and any material (PLA, PETG, ABS, ASA, PC, nylon, PP, fibre-filled), open or enclosed printer.

## It learns from your measurements

IsoForma works without any measurement, from physics and published material values. **Your measurements make it accurate**: they teach it your filament and your printer.

1. Print the **test part** `isoforma_piece_test.stl`, created by the plugin itself: one per filament, about 48 g and 1 h 20 min of printing.
2. **Wait at least 1 hour** for it to cool down, then **take your time** to measure it with a caliper. The **IsoForma Measurements** tab, at the top of Orca's window, shows on a drawing where to measure (12 dimensions).
3. Click **Save and learn**. The plugin adjusts its calculation right away.
4. Then, **from time to time**, measure one of your own parts: the plugin draws a measuring plan for each part it can measure with a caliper. The "Checked error" shown in the tab goes down over time.

A standard 150 mm caliper is enough: the plans only ask for what its jaws can reach.

The tab has four sections: **Measure** (the list of prints, the dimensions to type or delete, and the drawing), **Precision**, **Guide** and **Settings**.

A new filament starts from what its material has already learned: "wood PLA" starts from your measured PLA. A material never measured starts from the raw simulation. Fibre-filled versions (CF, GF) count as separate materials.

## Installing

**By hand**

1. Download [`orca_thermal.py`](orca_thermal.py) (the only file you need).
2. Close Orca. In Orca's data folder, open `orca_plugins/` and create an `orca_thermal` folder in it (on Linux, usually `~/.config/OrcaSlicer/orca_plugins/orca_thermal/`).
3. Put `orca_thermal.py` in it, alone. To update, simply replace this file.
4. Start Orca and turn the plugin on in the Plugins window. On first launch, Orca installs NumPy by itself (Internet needed once). If it asks whether the plugin may "create a thread", answer yes: this lets the plugin learn without freezing Orca.

You can also use **Plugins > Install plugin** in Orca and pick `orca_thermal.py`.

**Before your first export**, in your printer profile:

- turn relative extrusion on ("Use relative E distances");
- turn Arc fitting off;
- set Orca's X-Y compensation of holes and contours back to 0: the plugin already takes care of it.

Exporting takes longer than usual (a few seconds for a small part, a few minutes for a long print): the whole print is simulated. Orca is not frozen.

## Where the plugin keeps its files

The plugin stores everything it needs in a data folder of its own, apart from the program: `orca_plugins/plugin_data/isoforma/` in Orca's data folder. Orca never touches this folder, even when it installs or updates a plugin, so your measurements stay there from one version to the next.

| File | What it is for |
|---|---|
| `isoforma_piece_test.stl` | The test part, one per filament. |
| `mesures.csv` | Your measurements. The Measurements tab writes it for you; it also opens in LibreOffice Calc. |
| `orca_thermal_journal.json` | What the plugin predicted and corrected at each export. Do not edit. |
| `orca_thermal_plans.json` | The measuring plans of your parts. Do not edit. |
| `orca_thermal_rapport.txt` | The last report. |
| `mode_d_emploi_mesures.txt` | A summary of the measuring guide. |

## Files in this repository

| Path | Content |
|---|---|
| `orca_thermal.py` | The plugin, in a single file, ready to install. |
| `docs/presentation_en.pdf`, `docs/presentation.pdf` | Two-page overview (English, French). |
| `docs/guide_mesures_en.pdf`, `docs/guide_mesures.pdf` | Measuring guide, step by step (English, French). |
| `orca_thermal/` | Readable source code of the plugin, split into modules. |
| `tools/` | Builds `orca_thermal.py` from the source (`python3 tools/build_plugin.py`) and the guides from their HTML. |
| `LICENSE` | GNU General Public License v3. |

## Good to know

- Leave at least 3 mm between parts on the bed: any closer, the simulation takes them for a single one. The plugin warns you when this happens.
- Developed and checked on one printer (Klipper) and one PLA, with an error under about 10 % of the shrinkage once measured. Other materials start from physics and published values, then improve with your measurements.
- The "Load the test part into Orca" button is checked on Linux; Windows and macOS still need a real-world check. If it fails, the plugin opens the folder of the part instead.
- Texts in English or French, following Orca's language (or the one chosen in the Settings of the tab).

## Authors and license

Authors: **Tesla31** (for the idea) and our friend **Claude** for the code.

IsoForma is free software, under the [GNU General Public License v3](LICENSE): you can use, study, share and modify it. A modified version you share must stay under the same license, with its source code.
