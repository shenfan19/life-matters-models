# 0180 — One Folder for the History Layers, Their Tools in the Engine, and the Facts Pack

**Date**: 2026-12-17
**Status**: ✅ implemented in the model library, the Reference Engine and The Past Is Yet to Come: A Life
**Supersedes**: the layout of `surroundings/`, `models/data_past/` and the top-level `data_past/` in point 7 of ADR 0178

---

## Background

ADR 0167 wrote points of the surroundings as LM models in `models/surroundings/`, and ADR 0168 and ADR 0178 laid the world grid over them, its layers as LM files in `models/data_past/` and its catalogues, calibration and tools in a top-level `data_past/`. Points and layers are one system: they describe the same quantities at different scales and are ranked by `priority`, points finest. Two folders of LM files for one system, a second folder of the same name for what is not LM, and a library repository holding code did not follow from that.

The tools read the layers through `lm_eval.py`, which evaluated their equations as the engine does for one step, written a second time. The mechanisms were evaluated by a third piece of code in `export_point.py`. Two evaluators of the same equations drift apart.

The one game that reads these files read the library directly, through its own tools and by running `export_point.py`, while ADR 0179 says a game reads the packs and never the library.

## Decision

**1. One folder.** Every LM file of the system is under `models/history/`: points in `points/<realm>/`, and `zones/`, `rules/`, `regions/`, `timelines/`, `institutions/`, `people/` and `mechanisms/` as before. Imports name them from the root, such as `/history/zones/zone_subtropical`. CSV tables follow to `models_csv/history/`. Points and layers are LM files the engine runs on its own; they are not data of a game and do not go under `games/`.

**2. No code in the library.** The top-level `data_past/` is removed. The catalogues `sources.yaml` and `dimensions.yaml`, `calibration/` and `report_coverage.yaml` serve the grid and are kept beside it in `models_bin/grid/`. The tools become the `history` plugin of the Reference Engine, `plugins/history/`.

**3. One evaluator.** The tools read a file merged over its imports with the loader of the engine and evaluate layers with one step of the engine, `history_eval.py`; `lm_eval.py` and the evaluation of the mechanisms in `export_point.py` are removed. To tell which region set a value, a step of the engine records in `fired_equations` the equations whose condition held. Exported cells give the same values as before.

**4. The facts pack.** A game names the points and the grid cells it needs under `facts` in `lm/deploy.yaml`, `points` by library path and `cells` as `[lon, lat, from, to]`. `lm_pack deploy` writes them into `lm/packs/facts/`, a point with its imports merged and a cell exported by the history plugin, each an LM point model, with `pack.json` listing the entries and the sha256 of every library file used. The facts pack is no slot of a runtime and is not listed in `slots.json`. The game makes its own cards from the pack and never reads the library.

**5. Ratings.** Every file of `models/history/` carries `metadata.ratings`; a file not yet rated has every field at 0.0 with the reason that it is not yet rated, and says that for now it is used only by games, for entertainment.

**6. The name.** `.gitignore` ignores every `history/` folder, the debug history of a model (ADR 0141), and makes an exception for `models/history/`.

## Consequences

- LM format 1.1 section 14 names the new folders; the README of the library points to `models/history/README_history.md`, which merges the READMEs of the points and of the grid.
- This decision moves files and changes no field of a point; ADR 0181 rewrites the points in LM format 1.1.
- The Past Is Yet to Come: A Life keeps `lm/deploy.yaml` with its points and cells, makes its cards from `lm/packs/facts/` with `tools/sync_facts.mjs`, and lists its cells for the page in the generated `data/env/index.yaml`. Its cards keep every value; their references name the new folders.
- Historical ADRs keep the old paths.
