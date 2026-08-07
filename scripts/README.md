# Scripts

The core analytical pipeline behind this analysis, as PyQGIS scripts. Each
one maps to a step in the Methodik section of `output/arbeitsprobe.pdf`.

Scoped deliberately to the analysis itself. Loading and verifying source
data, extracting the Rhine for cartography, and the final map styling and
layout are left out, because those are either trivial (loading four files)
or genuinely easier and more appropriate to do by eye in the QGIS GUI. What
is here is the part where scripting actually matters: the reproducible
spatial analysis.

| Script | Does | Depends on |
|---|---|---|
| `01_clip_to_koeln.py` | Load Stadtteile/HQ100/HQextrem, dissolve Stadtteile, clip HQ100/HQextrem to Köln | `data/raw/` |
| `02_filter_bauflaechen.py` | Load FNP, filter to the 8 Bauflächen/Baugebiete categories | `data/raw/` |
| `03_intersect_and_difference.py` | Intersect + difference → Bau_Risikoluecke | 01, 02 |
| `04_aggregate_stadtteile.py` | Aggregate hectares per Stadtteil → CSV | 01, 03 |

Each script is runnable on its own. Running `04_aggregate_stadtteile.py`
pulls in `01` and `03` automatically via `importlib`, so the whole pipeline
reruns from source from any entry point. Steps 1 to 3 memoise their result,
so a step that several others depend on still executes only once per run:
clipping the two NRW-wide flood layers is the expensive part and there is no
reason to do it twice.

## Running

These are standalone PyQGIS scripts. They initialize their own
`QgsApplication` rather than being pasted into the QGIS Python console.
That requires running them with **QGIS's own bundled Python**, not a
system Python, since `qgis.core` is not installable via pip.

```bash
cd scripts
python3 01_clip_to_koeln.py
```

If `import qgis.core` fails, your Python is not seeing QGIS's bindings.
On macOS, QGIS.app bundles Python with hardcoded build-time library paths
that do not always work when invoked directly outside the app bundle. This
is a known packaging quirk, not specific to this code. Two reliable options:

- Run via the **QGIS Python Console** (Plugins → Python Console) instead.
  Paste the script content there; `QgsApplication` init is not needed
  since the console already runs inside an initialized QGIS session.
- Use a `qgis`-enabled conda environment (`conda install -c conda-forge qgis`),
  which gives you a `python` that has `qgis.core` importable directly.

`_qgis_env.py` is shared bootstrap code imported by every script. It is
not meant to be run directly.

## What this doesn't cover

- **Loading and verifying the four source layers.** A few lines, inlined
  directly into `01` and `02` rather than kept as a separate step.
- **Extracting the Rhine polygon from OpenStreetMap.** Cartographic
  context for the map, not part of the Risikolücke calculation itself.
- **Map styling and print layout.** The published map (`output/Map.png`,
  embedded in `output/arbeitsprobe.pdf`) was styled and laid out in the QGIS
  GUI (Layout Designer), the normal, appropriate tool for that kind of
  pixel-level cartographic work.
