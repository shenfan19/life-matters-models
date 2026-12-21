# 0181 — Points in LM Format 1.1 Without `metadata.surroundings`

**Date**: 2026-12-17
**Status**: ✅ implemented in the model library, the Reference Engine and The Past Is Yet to Come: A Life
**Supersedes**: point 2 of ADR 0167, the field `metadata.surroundings`

---

## Background

ADR 0167 wrote a point in LM format 1.0, when an equation could read neither the year nor the place and had no tables. What did not fit, the years, the shock, the strata, the anchors, the facts of the years and the local events, went into one field, `metadata.surroundings`. LM format 1.1 (ADR 0178) gives equations the year and tables, and it was decided that metadata holds notes only, variables only declare, and every value that changes with time or place is set by an equation under a condition.

## Decision

**1. Metadata holds notes.** `metadata.surroundings` is removed. The id of a point is `metadata.name` and its realm is its folder. `metadata.description` gains `place`, the place in words, `strata`, the strata in order, and `strata_source`, the evidence and reference of the strata as a whole. `metadata.status` and `metadata.visibility` stay as notes for the people and games that show a point. `metadata.location` and `metadata.period` are no longer used.

**2. Years are parameters.** `first_year` and `last_year` give the span of the point, `shock_first` and `shock_last` the recorded shock when there is one.

**3. The recorded years are tables of equations.** The changes of a year, `food_delta`, `fluid_delta`, `cold_level` and `epidemic_level`, become states. An equation `ordinary_year` sets them to 0 one priority above the tables; an equation `recorded_<change>` per change is a table by `year`, a row a recorded year with its value, `evidence_level` and `reference`. A row of a table equation may carry `evidence_level`, text like `reference` and `note`. The tables apply while the input `recorded` is 1; the plan `no_shock` sets it to 0, and the plan `history` writes nothing.

**4. Strata from a template.** A point whose strata are those of a template of `rules/` imports it and writes only what differs.

**5. Facts of the years in references.** The facts by strand and the local events become entries of `references` with a `strand`: `economy`, `polity`, `military`, `health`, `daily`, or `local` for the local events. An equation never reads them; a fact an equation needs is a variable.

**6. Anchors beside the grid.** The anchors of a point, recorded outcomes kept for checking only and never fitted, and the calibration target of the synthetic reference point move to `models_bin/grid/calibration/anchors.yaml`, written by hand. A point computes no deaths, so an anchor is no variable of it. `collect_anchors.py` is removed. The facts pack of `lm_pack` carries the anchors with the entry of each point.

**7. Generated cells alike.** `plugins/history/export_point.py` writes a grid cell in the same form; its background goes to `metadata.description.grid_background`.

## Consequences

- The sixteen points are rewritten; their values, evidence and references are unchanged. The cards of The Past Is Yet to Come: A Life keep every value; in one year of `fayum_165` with two references, the references are now joined in the order of the changes.
- LM format 1.1 §3.4 admits `evidence_level` in rows and §7 admits facts with a `strand`; the README of `models/history` describes the new form.

## Open items

- The place of a point is still a description: a condition by `near(lonlat, ...)` that lets a point lie over the layers of the grid is not yet written, because the points carry no coordinates.
- Two notes in metadata still hold values: `description.strata_source` gives the evidence of the strata as a whole, and `description.grid_background` of a grid cell gives the numbers its background was made from. Whether they become variables, or the evidence of each stratum parameter, is open.
