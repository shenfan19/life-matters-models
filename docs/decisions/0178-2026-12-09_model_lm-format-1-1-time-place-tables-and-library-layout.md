# 0178 — LM Format 1.1: Time and Place in Equations, Table Equations, Citation Keys and the Layout of the Library

**Date**: 2026-12-09
**Status**: ✅ implemented in the Reference Engine; the browser core of the games pending

---

## Background

The library and several games write data about people, places, years and institutions. LM format 1.0 had no symbol for the calendar year or the place of a run, no way for an equation to take its values from a table, and no rule for where the data of a game lives. Values that depend on the year were written as dated regimens, which belong to the configuration of a run and cannot depend on a place, and the data of each game was kept in its own formats.

## Decision

LM format 1.1 is written as `docs/LM_format_1.1.md`, beside 1.0. A 1.0 file is a valid 1.1 file.

**1. What each block holds.** `metadata` holds notes no computation reads. `variables` declares each quantity and gives only constants of the run and initial or default values. `equations` sets every value that depends on a condition. `simulation` configures one run. A value is written where what it depends on is set: one number for the run in `variables` as a parameter, a choice of the person in regimens as an input, anything else in equations as a state (ADR 0176).

**2. Time and place are symbols of the equations.** `year` is the calendar year of the current step and `lonlat` the place of the run as `[longitude, latitude]`. `in_box` and `near` judge the place. A place is judged by coordinates, never by the name of a country or region. Arrays of numbers are allowed as values for positions and ranges.

**3. Layers by priority.** Files that describe the same quantity at different scales are layered by `priority`: grid mechanisms 40, climate zones 30, regions 20, points 10; within a file a base equation sets the ordinary value one above the equations that override it.

**4. Table equations.** An equation may carry `rows` with `key`, `fill` and `data`; each row assigns the state variables it names, and `data` may name a CSV file with the same columns.

**5. Imports from outside the library.** A path that starts with `/` names a file of the model library from its root, for files kept in the `lm/` folder of a game repository.

**6. Citation keys.** A `references` entry may carry an `id`; `reference` fields then name keys. A value that matches no key is read as text.

**7. Layout of the library and the data of games.** Beside `models/`, which holds every LM file and stays the root of imports, the library repository has `models_csv/` for the CSV tables of table equations at the same relative paths as their YAML files, and `models_bin/` for binary data read only by tools; the world grid moves from `data_past/grid/` to `models_bin/grid/` and is kept in the repository. Layer files written in 1.1 go under `models/data_past/`. Facts and anything two games could share go into the library; fictional people and the rules of one game go into the `lm/` folder of the game; text and play stay in the files of the game, matched by `metadata.name`.

## Consequences

- The Reference Engine reads `year`, `lonlat` and `simulation.lonlat`, `in_box`, `near`, array values, table equations inline and from `models_csv/`, and `/` imports; a model that uses them runs on the reference solver, which the fast and compiled solvers hand it to. `references` stays documentation.
- Every LM file of the library is under `models/`. The layers of `data_past` are LM files in `models/data_past/`: the climate zones, each importing its strata template; `rules/background_from_hyde.yaml`; one file per staple region; one file per crop or medicine in `timelines/`; and the mechanisms. The top-level `data_past/` keeps the catalogues, the calibration data, the reports and the tools, which read the layers through `tools/lm_eval.py` and the grid from `models_bin/grid/`, kept in the repository. Exported cells give the same values as before the move.
- The type rule of ADR 0176 is part of 1.1.
