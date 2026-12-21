# 0168 — data_past: Dimensions, a World Grid, and Mechanisms as LM Models

**Date**: 2026-12-05
**Status**: 🚧 first draft implemented

---

## Background

Points (ADR 0167) describe one place and a span of years each, from sources read one by one. A life can be born anywhere, so every place and every year needs surroundings, made by one rule that is the same everywhere and refined where sources say more. Before 1950 there are few outcome statistics that cover the world in one form, but there are causes that do: climate reconstructions from tree rings and other proxies, gridded population and land use, catalogues of outbreaks. LM format holds models, not tables; one dimension over the land of the world at two degrees and the years 100 to 1900 is about seven million values, which cannot be written as regimens.

## Decision

**1. Data in its own format, mechanisms in LM format.** `data_past/` sits beside `models/`. Tables, grids and timelines use the format described in `data_past/README_data_past.md`; the transfers from data to the inputs of a body are LM models in `data_past/mechanisms/`. Both use the variable names, units and evidence levels of LM format and of `models/surroundings`.

**2. Dimensions, defined once.** `dimensions.yaml` lists every dimension with its category, kind (yearly, background, timeline, rule), unit, default, the LM variables it writes and its status. A dimension is `active` only when it has a value for every cell and every year of the grid. Dimensions are sorted by cause; their effects reach a body only through the variables they write, so that they combine in the body.

**3. Layers, from coarse to fine.** Zone defaults by climate zone; global sources through rules; regions that override a dimension where history knows better than a global source; points; stories. A finer layer may change only a dimension already defined.

**4. The grid.** Land cells of two degrees from the Natural Earth outline, 4,252 cells, years 100 to 1900. A yearly dimension is a file of one signed byte per cell and year with a scale; a background dimension is a file of one float per cell and century. `grid.json` gives for each its file, layout, source, coverage and how it was derived. Raw source files are not kept in the repository; `tools/build_grid.py` reads them from a folder and writes the derived values, which are kept. The grid is never edited by hand and is regenerated and committed as a whole only when a global source is added or replaced; regions, points and timelines are hand-written plain text laid over it, and a correction to the grid is written there.

**5. The first dimensions.** Dryness and warmth from the Last Millennium Reanalysis 2.1, standardized per cell; plague outbreaks from the digitized Biraben inventory, zero where the catalogue does not reach and marked as such; population, urban population, cropland, rice and grazing land from HYDE 3.2.1 per century; growing season, staple, stores, pathogen load, work and household templates by rule; staple regions as boxes where crop types in HYDE before 1960 are allocated by model.

**6. Timelines.** Dated arrivals of crops and of medicine, region by region, each with its evidence and reference, in `timelines/`. They are drafted and not yet active: a rule for places without a record and the channel of medicine into a body are still to be set.

**7. Export to a point.** `tools/export_point.py` turns any cell and span of years into an LM point model in the form of ADR 0167, evaluating the equations of the mechanisms as written in their files, so every formula lives in one place.

**8. Calibration beside the data.** `calibration/points.yaml` lists the weather shocks the points record; `tools/check_shock_years.py` checks the grid against them. `calibration/metrics.yaml` names the metrics of anchors, maps the names points used to them, and says which are computed; `tools/collect_anchors.py` gathers the anchors of all points into one table. The coefficients of a mechanism are set once for every place and year; anchors check them and are never fitted.

## Alternatives considered

- Writing the grid as LM regimens: millions of entries per dimension, and the engine would read a table through a mechanism meant for a schedule.
- A format of its own with no link to LM: the data could not be run by the engine or cited by a study.
- Putting the mechanisms under `models/references`: they belong with the data they read and are still drafts.

## Scope of impact

- New: `data_past/` with `README_data_past.md`, `sources.yaml`, `dimensions.yaml`, `rules/`, `regions/`, `timelines/`, `mechanisms/`, `grid/`, `calibration/`, `report_coverage.yaml` and five tools.
- Not changed: `models/`, LM format, the engine.

## Result

- Twelve dimensions are active and have a value for every cell and year.
- The two mechanisms run in the engine; an exported cell runs as a point.
- Of the 25 weather shock years the points record, the grid marks 21 in the year or the year next to it; any year is so marked by the same window 28 per cent of the time.
- The 39 anchors of the points file under 16 metrics.

## Open items

- The coefficients of the mechanisms are not calibrated; exported shocks are smaller than those the points give.
- Staple regions as polygons; tree-ring drought atlases in place of the reanalysis where they exist; subsistence and stratification from D-PLACE; polities from Seshat.
- References ending in `to_check` in the timelines and regions.
