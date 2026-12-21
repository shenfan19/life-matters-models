# 0182 — Candidate Tracking Kept Outside the Repository, and `main` Updated as a Snapshot of `fan`

**Date**: 2026-12-17
**Status**: ✅ implemented: `fan` reached `main` as one snapshot commit on 2026-12-20, and `fan` was then removed; point 4 decided by ADR 0184
**Amends**: ADR 0155, where each candidate under `models/plans/` kept its tracking file beside its models

---

## Background

ADR 0155 gave every candidate model a folder under `models/plans/<stage>/<candidate>/` whose first file is a tracking file, the record of how the candidate was screened and worked on. The repository is moving from publishing selected folders of `fan` into `main` towards publishing `fan` as a whole. A tracking file is a working record of the author, not part of the library, and some candidate folders and models are not to be published at all.

## Decision

**1. Tracking files outside.** The tracking file of a candidate is kept by the author outside this repository, in a folder of the same stages and names. `models/plans/<stage>/<candidate>/` keeps the model files only. When a candidate changes stage, its folder moves here and its tracking file moves there.

**2. Withheld files outside.** Models and candidates that are not to be published are kept by the author outside this repository, not in a folder of `fan` excluded from `main`. The folder `models/sensitive/`, the stage `models/plans/lv9_drop/` and one candidate of `models/plans/lv2_yaml/` were moved out.

**3. `main` as a snapshot.** `fan` reaches `main` as one commit that takes the files of `fan` as they are, without the history of `fan`. `fan` is not pushed. This replaces the selective checkout of folders in the publishing workflow. After the first snapshot `fan` is removed and `main` is the only branch: work is committed to `main` directly.

**4. `models/plans/` and `main`.** Whether the model files left under `models/plans/` go to `main` is decided before the first snapshot; until then point 7 of ADR 0155 stands and `models/plans/` stays on `fan`.

## Consequences

- No file of this repository holds a tracking record of a candidate.
- Git artifacts that should never have been tracked, two `__pycache__` files, are removed.
