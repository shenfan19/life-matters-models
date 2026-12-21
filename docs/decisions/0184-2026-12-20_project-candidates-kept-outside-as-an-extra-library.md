# 0184 — Candidate Models Kept outside the Repository as an Extra Library

**Date**: 2026-12-20
**Status**: ✅ implemented
**Amends**: ADR 0155 point 7, ADR 0182 point 4

---

## Background

ADR 0182 left open whether the model files under `models/plans/` go to `main`. ADR 0183 lets the Reference Engine mount extra model libraries beside this one.

## Decision

**1. `models/plans/` leaves the repository.** The candidate models, the stages `lv2_yaml/` and `lv3_review/` with their folders, are kept by the author outside this repository, as an extra library of the same layout under `plans/`. `models/plans/` is removed from `fan` and does not reach `main`.

**2. Running a candidate.** A candidate is run by mounting that library (ADR 0183). Its imports of this library, such as `references/...`, resolve here without change.

**3. Promotion.** A candidate enters this library by moving its model files into a folder of `models/`. No file of this library imports a candidate.

## Consequences

- The first snapshot of `fan` into `main` carries no candidate models.
- ADR 0155 keeps the stages and their names; their folders are no longer in this repository.
