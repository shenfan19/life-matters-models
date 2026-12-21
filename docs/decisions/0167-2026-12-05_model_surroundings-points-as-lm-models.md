# 0167 — Surroundings: Times and Places as LM Models

**Date**: 2026-12-05
**Status**: ✅ implemented; point 2 superseded by ADR 0181, the folder by ADR 0180

---

## Background

The game The Past Is Yet to Come: A Life described each time and place it can be born into with an environment card of its own format: the households of the place, and year by year the food, water, cold and epidemics people met, each with its evidence. The same facts are wanted by studies and by the engine, and a card could be read by neither. The cards also lived in the game, so a correction to a fact had to be made where the facts are least visible.

## Decision

**1. A point is an LM model.** A point is one place and a span of years, written as an LM model under `models/surroundings/<realm>/<point>.yaml`. A realm is a state, a people or a culture that several points share.

**2. How a point maps to LM format.**
- Parameters: the households of each stratum as `<field>_<stratum>` for share, food, wealth, activity and exposure; the usual ages at marriage; the exposure to pathogens of an ordinary year.
- Inputs: the changes of a year, `food_delta`, `fluid_delta`, `cold_level`, `epidemic_level`, in the input units of a body.
- Equations: bookkeeping only, the food each stratum has after the shock reaches it.
- Plans are the conditions: `history` holds the recorded years, each a level input over its year; `no_shock` is the same years without the recorded shock.
- `metadata.surroundings` holds what is not a quantity: id, realm, status, `visibility`, the years, the shock as its first and last year, the evidence of the strata, the anchors, the strands of the world of the years, the local events recorded; the sources of a point are the top-level `references`, each with the side it comes from and whether it was read in full.

**3. Evidence on every value.** Every value carries `evidence_level`, one of `historical`, `estimate`, `assumption` or `synthetic`, and a `reference`; a reference not yet read against its source ends in `to_check`. `evidence_level` is a convention of this directory; the loader accepts it and does not use it.

**4. Anchors are ranges and are never fitted.** An anchor is a recorded outcome, a metric with its value as `[low, high]`, kept for checking only.

**5. Points in development.** `visibility: dev` marks a point shown only in development views of a game.

**6. Editorial policy.** Accounts of the same event are given side by side with the side each comes from; wars are written from the side of ordinary people; a war is called aggression only where historians broadly agree; times and places whose history is still disputed between present-day states are out of scope; peoples are named as they name themselves today. The policy is in `models/surroundings/README_surroundings.md`.

**7. Games read points through a tool of their own.** The game generates its cards from the points with `tools/sync_facts.mjs`, which stamps each card with the file and revision it came from; `--check` compares without writing.

## Alternatives considered

- A separate repository for facts: the facts are wanted by the engine and by studies, and a second repository would split the vocabulary from the models that read it.
- Keeping the cards in the game: no study and no engine run could use them.
- One plan per stratum instead of suffixed parameters: every shock year would be written once per stratum.

## Scope of impact

- New: `models/surroundings/` with sixteen points and `README_surroundings.md`; a line for it in the repository README.
- Not changed: LM format, the engine, the other model directories.

## Result

- Every point runs with `python cli/main.py --sim-only`; in a shock year the food of each stratum falls by its exposure, in every other year it equals the `no_shock` plan.
- The six cards the game had before were regenerated from points and are equal to the originals field by field.

## Open items

- Whether `evidence_level` becomes part of LM format.
- The name `surroundings` is provisional.
- New points go to `data_past/`, see ADR 0168; the points here stay where they are.
