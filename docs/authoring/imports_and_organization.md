# Imports and Model Organization

## Import Merging and Output Selection

`imports` only supports explicit paths:

- `papers/paper2/ckd_protein_a4_p2`: starting from the `models/` root, omitting `.yaml` and the `models/` prefix.
- `references/medical/physiology/glucose_regulation_2026_mw`: same convention, deep paths written out in full.
- `./local_component`, `../paper1/foo`: relative to the directory the current YAML file is in.

Bare-name lookup is disabled; `imports: ckd_protein_a4_p2` will not recursively search `models/`, so the full relative path must be written out.

### Merge Order and Override Rules

Merge order:

1. Imports load in list order, and later entries override earlier ones.
2. The current file always overrides every import, regardless of how the imports list is written.
3. Circular imports are rejected automatically (A to B to A is not allowed).
4. A file imported multiple times through diamond dependencies, such as A importing both B and C while both B and C import D, loads only once and is not stacked repeatedly.

Override mechanism (deep merge):

The merge algorithm is a full-field recursive deep merge. This is not limited to `simulation` and `optimization`; every top-level block, including `variables`, `equations`, `metadata`, `simulation`, and `optimization`, follows the same rule.

| Situation | Result |
|------|------|
| Both the root model and an import define the same variable or equation | The root model's version fully replaces the import's version (deep merge, with sub-fields likewise preferring root) |
| Only an import defines the variable or equation | It is kept, unaffected by the root model |
| Both the root model and an import define `simulation.start_date` | The root model's value overrides the import's value |
| An import has `simulation.plans` and the root model does not | The import's `plans` is kept |

Typical usage: a component model under `references/` usually has its own `simulation` block for standalone runs; after import, the root model's `simulation` overrides its start and end dates and step size, which is the expected behavior, since a component's simulation configuration is only meant for running the component standalone.

Output variable selection rules:

- If the root model defines neither `simulation.output_variables` nor `output_types`, it inherits the output selection from the last import, consistent with the deep-merge behavior of other fields.
- If the root model explicitly defines either output field, the root model's definition takes priority; if only one of the two is defined, the other field's value inherited from the import is cleared as well.
- If neither field exists anywhere, or both are empty, all variables are output.

When the GUI loads a model, it displays the resolved model: variables, equations, output variables, `simulation`, and `optimization` all reflect the result after merging imports. The model page marks which YAML file each field's value came from (provenance).
- `output_types` only supports `input`, `parameter`, and `state`.
- A variable named in `output_variables` that does not exist is skipped, with a warning surfaced in the API and GUI; a zero-value curve is no longer generated for it.

---

## Coupled Multi-System Components

When several physiological systems feed back on each other, for example visceral fat lowers insulin sensitivity while hyperinsulinemia raises extracellular fluid and blood pressure, splitting them into separate component files cannot follow the dependency direction, since an `imports` chain that mirrors the feedback would be circular and circular imports are rejected. The pattern that works is to keep every component a pure file, meaning it declares only the variables it owns and contains no `simulation` block, and to let equations read other systems' variables by name. The scenario file imports every component once, and name resolution happens after the full merge, where all references are already declared.

A pure component cannot run on its own, which the `references/` conventions above already permit, and its coupling can only be exercised through a scenario, so a scenario that imports the whole set doubles as the validation harness. Writing each state's target as the reference value plus a sum of linear or exponential deviation terms also makes the reference input a fixed point of the whole system, so the baseline plan shows directly whether a newly added coupling introduced drift. Optional mechanisms attach through hook variables owned by an always-present component. The digestive component computes the effective intake as the planned intake plus `intake_shift_kcal`, a state that stays at zero unless something updates it, and every downstream system reads the effective value. An optional appetite component only adds equations that write `intake_shift_kcal`, so scenarios that do not import it are bit-identical to before, which a regression comparison of the earlier scenarios' outputs confirms. A subset of components can likewise run without the rest by importing a stub file that fixes the variables it reads from the omitted systems at their reference values, provided the stub file is never imported alongside the real owners of those variables.

The set under `references/medical/physiology/human_body/` and the scenarios `virtual_human_daily_2026.yaml` and `virtual_human_decade_weekly_2026.yaml` follow this pattern.

---

## Model Classification System

A three-level directory: `models/references/{L1}/{L2}/{L3}/file.yaml`

| L1 | L2 | Description |
|----|----|----|
| medical | physiology / nutrition / fitness / disease / medicine / surgery / psychology | Physiology and medicine |
| social | economy / conflict / law / psychology / technology / demography | Socioeconomics and sociology |
| environmental | climate | Environmental science |
| risk | actuarial | Actuarial science and risk |

The full L3 breakdown is in `docs/decisions/0022-models-three-level-taxonomy.md`.

### `references/` Directory Conventions

Models under `references/` fall into two categories with different optimization requirements:

| Type | Characteristics | Optimization requirement |
|------|------|--------------|
| Standalone reference model (fitness, disease, nutrition, etc.) | Has its own `input` variables and `simulation.plans[*].regimens`, and can run directly | Should have an `optimization` block |
| Deep physiological component (the `_mw` series under physiology/, such as `digestive_system`, `insulin_system`, `glucose_regulation`) | Has no `input` variables and is mainly a building block for `import`; running it standalone has no physiological meaning | Does not need `optimization` |

Rule of thumb: if a model's `variables` contains no variable of `type: input`, it is a pure component and does not need optimization.

---
