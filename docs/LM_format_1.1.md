---
title: Life Matters Format (LM format) 1.1
version: "1.1"
status: draft
initial_author: Fan Shen
institutional_affiliation_at_initial_release: Sun Yat-sen University, School of Systems Science and Engineering
date: 2026-05-10
updated: 2026-12-09
---

# Life Matters Format (LM format) 1.1

LM format 1.1 adds to 1.0 the time and place of a run as symbols of the equations, equations that take their values from a table, citation keys, and the layout of the model library with the data of games. The additions are listed in §10.3 with the state of engine support; a 1.0 file is a valid 1.1 file.

**LM format is a scholarly model specification. The LM Reference Engine is one implementation of this specification. Future versions of the specification may be maintained by the author and contributors through the public LM format governance process.**

---

## Introduction

Life Matters Format (LM format) is an open YAML specification for defining executable models of individual-level health and social dynamics. LM format enables researchers to express physiological, behavioral, and socio-environmental models as structured, citable, and interoperable YAML files — without requiring programming expertise to author models.

LM format is not a software product. It is a **format standard**, in the tradition of SBML (systems biology markup language), CellML, and COMBINE/OMEX, but targeting a distinct modeling scope:

> **LM format addresses individual-level behavioral intervention modeling** — the space where clinical guidelines, lifestyle behavior, pharmacological schedules, and social environment interact over daily-to-yearly time scales to produce health outcomes.

This niche is not currently served by existing formats:
- SBML and CellML target biochemical network models (molecular to cellular scale).
- COMBINE/OMEX addresses packaging of multi-format model archives.
- PhysiCell and agent-based frameworks address multicellular and population dynamics.
- No existing open format addresses the **calendar-semantic, multi-scale, individual behavioral intervention** space that LM format targets.

---

## Scope

LM format is designed for:

- **Health and social dynamics models** at the individual level (one person, one social context)
- **Multi-scale composition**: models operating at different native time scales (hours, days, weeks, months, years) that share state variables and can be coupled
- **Behavioral intervention inputs**: diet, exercise, medication schedule, social behavior — expressed as time-varying schedules with calendar semantics
- **Optimization targets**: models whose inputs are candidates for regimen optimization
- **Model library sharing**: YAML files that can be contributed to a public library, cited independently, and composed by other researchers

LM format is **not** designed for:
- Molecular dynamics or sub-cellular biochemical networks (use SBML)
- Population-level epidemiological models (use existing ODE/ABM frameworks)
- Multi-organ systems requiring continuous fluid dynamics (use FEA/CFD tools)

### Inclusion Test

Whether a specific candidate topic falls within this scope can be checked against four questions, each mapped to one LM mechanism:

- **`variables`/`evidence`**: does the claim have a transferable numeric value (an effect size, a rate constant, a dose-response coefficient), not only a directional statement ("has an effect," "is associated with")?
- **`equations`**: does the mechanism have an accepted functional form (a differential equation, a regression equation, a kinetic equation) that can be encoded directly, without the modeler inventing structure on the spot?
- **`simulation`**: once encoded, can the mechanism produce a trajectory that evolves over time and can be checked against an independent data point, rather than only a static number?
- **`optimization`**: does the decision space contain a genuine multi-objective tradeoff (not a single best answer) worth searching with an optimizer?

The first two questions determine whether a topic is worth encoding as an LM file at all; the last two determine what the resulting model can be used for once built. A model whose `variables`/`evidence`/`equations` pass but whose `simulation`/`optimization` questions do not apply is still a valid LM file — it can only be used for mechanism/engine demonstration, not independent prediction or optimization.

This test is deliberately coarse and topic-agnostic: it says nothing about whether a *specific* candidate model is correct, only whether the topic is a reasonable target for encoding at all. A living inventory of which sub-disciplines currently pass or fail each question is maintained by the LM Reference Library outside this specification (`docs/authoring/methodology.md`), not in the versioned format spec, since that inventory changes with every modeling round and reflects one library's curation practice rather than a property of the format itself.

The four mechanisms behind these questions give LM format its working shorthand, V.E.S.O. — Variables, Equations, Simulation, Optimization — the same four top-level blocks introduced in §1.1 below.

---

## Terms and Definitions

| Term | Definition |
|------|-----------|
| **LM format** | Life Matters format — this specification |
| **LM file** | A YAML file conforming to this specification |
| **Component** | An LM file defining reusable physiological or behavioral sub-models |
| **Scenario** | An LM file that includes a `simulation:` block and is directly runnable |
| **LM-compatible engine** | Any software that can load, validate, and execute LM files according to this specification |
| **LM Reference Engine** | The first LM-compatible engine, authored by Fan Shen at Sun Yat-sen University |
| **K×4 Regimen** | A calendar-semantic input formalism defined in this specification (§8) |
| **Model Library** | A curated collection of LM files, open for contribution and citation |
| **step** | The `step` symbol injected into a formula's `dynamics`, equal to `simulation.step_size` (or `optimization.step_size` when evaluating an optimizer fitness) expressed in that formula's own declared `step_unit` |

---

## 1. File Format

LM files are YAML 1.2 documents. A conforming LM file must have a `metadata:` block and at least one of: `variables:`, `equations:`, `imports:`. All keys are lowercase snake_case.

### 1.1 Top-Level Structure

```yaml
# Top-level keys in an LM file (all optional except metadata), read M I V E S O R
metadata:       # Required. Identification and versioning.
imports:        # Optional. References to other LM files to merge.
variables:      # Optional. state, input, and parameter declarations (including literature effect sizes via evidence_type).
equations:      # Optional. Dynamic equations and instantaneous calculations.
simulation:     # Optional. Makes this file a runnable Scenario.
optimization:      # Optional. Multi-objective optimization configuration and results.
references:     # Optional. Literature sources this model draws on (§7).
```

### 1.2 Metadata Block

```yaml
metadata:
  # --- Identity (required) ---
  name: "ckd_protein_muscle"           # Unique identifier, snake_case
  version: "1.0"                        # Semantic version of this model file

  # description accepts a plain string or a structured mapping.
  # Structured form: any subset of keys, plus custom keys, GUI displays all
  # non-empty fields in YAML key order. The LM Reference Library's own
  # convention for papers/ models is problem/method/result/limitations,
  # see docs/authoring/description_writing.md for the reasoning and the
  # recommended way to write each field.
  description:
    problem: "Bidirectional conflict: low protein protects kidneys but accelerates muscle wasting."
    method: "Euler ODE, day-scale, coupled via LM format imports."
    result: "Pareto front over protein intake shows the tradeoff has no dominant point."
    limitations: "Muscle catabolism multiplier is a calibrated fit, not a direct literature value."
  # Plain string form is also valid: description: "CKD protein-muscle tradeoff model."

  # --- Classification (recommended) ---
  tags: [medical, renal, musculoskeletal, chronic_kidney_disease]
  lm_format_version: "1.1"                    # Which LM format version this file targets

  # --- Authorship (recommended) ---
  authors:
    - name: "Fan Shen"
      email: "shenfan@example.edu"      # optional

  updated: "2026-05-10"
```

**What each block holds.** `metadata` holds notes that no computation reads: name, description, authors, tags, review state. `variables` declares each quantity, and gives a value only where the value is a constant of the run or an initial or default value. `equations` sets every value that depends on a condition: the year, the place, the stratum, the age, the state of the body. `simulation` says how one run goes: its span, its step, its outputs and the regimens of its plans. Where a value is written follows from what it depends on:

| The value depends on | Written in | Type |
|---|---|---|
| Nothing; one number for the whole run | `variables`, as `value` | `parameter` |
| What the person chooses to do | the regimens of a plan; the optimizer searches them | `input` |
| The year, the place, the age, the disease or another variable | `equations`, as an expression or a table (§3.4) | `state` |

Time scale (`step_size`) is declared under `simulation:` (§5), not here — see §5 and §6. Literature sources (`references:`) are a sibling top-level block (§7), not a `metadata` sub-field — see ADR 0151.

---

## 2. Variables

The `variables:` block declares all quantities in the model. Every variable has a `type` that determines how it is treated by LM-compatible engines.

### 2.1 Variable Types

Variables declared in `variables:` belong to one of three optimization roles:

| Type | Role | Value set by | Step-multiplied? | Can be optimized? | Example |
|------|------|--------------|------------------|--------------------|---------|
| `state` | Time-evolving quantity | Equations, every step; `value` is the initial value | Yes (dynamics) | No (it evolves) | `gfr`, `muscle_mass` |
| `input` | Intervention dose or control | Regimens of a plan, every step; `value` is the default when no regimen drives it | No (instantaneous) | Yes (outer loop: Regimen) | `protein_intake`, `exercise_bout` |
| `parameter` | Physiological constant | `value`, once at load; a distribution is sampled once per run | As coefficient | Yes (inner loop: model fitting) | `gfr_decline_rate` |

The type of a variable says what sets its value during a run, as ADR 0176 decides. An equation writes only `state` variables, and a regimen drives only `input` variables; an equation that writes an `input` or a `parameter` is a load error. A quantity that serves as a coefficient but changes during the run, such as an insulin sensitivity that declines with disease, a yearly food supply, or a switch that depends on the year, is a `state` set by equations; the rate of its change is the `parameter`.

Literature-derived effect sizes (RR, OR, HR, Cohen's d, incidence rates, regression coefficients, and PK constants) are declared as `parameter` entries with an additional `evidence_type` field — not a separate variable role. See §2.4.

### 2.2 Variable Declaration

```yaml
variables:
  gfr:
    type: state
    value: 45.0                         # Initial value
    unit: "mL/min/1.73m²"
    bounds: [0, 120]                    # [min, max] — hard physiological limits
    description: "Glomerular filtration rate"
    reference: "KDIGO 2020"

  protein_intake:
    type: input
    value: 0.8                          # Default value when no schedule is provided
    unit: "g/kg"                        # Bare unit: one pulse event quantity; NOT a rate
    bounds: [0.3, 2.5]
    description: "Protein intake per meal event (one pulse trigger). Literature reference: CKD guideline 0.6–0.8 g/kg/day"
    reference: "KDIGO 2020"

  gfr_decline_rate:
    type: parameter
    value: "normal(0.003, 0.0008)"      # Distribution for Monte Carlo
    unit: "fraction/day"
    bounds: [0.0005, 0.008]
    description: "Baseline GFR decline rate in CKD"
    reference: "KDIGO 2020"

  # Literature effect sizes are declared here too, as `parameter` entries with
  # an `evidence_type` field — see §2.4. There is no separate `evidence:` block.
```

### 2.3 Distribution Expressions (Monte Carlo)

Parameter values may be expressed as distribution strings:

| Expression | Meaning |
|-----------|---------|
| `"normal(μ, σ)"` | Normal distribution |
| `"uniform(a, b)"` | Uniform distribution |
| `"lognormal(μ, σ)"` | Log-normal distribution |
| `"beta(α, β)"` | Beta distribution (for fractions) |
| A numeric literal | Deterministic value |

In Monte Carlo mode, each run samples all distribution-valued parameters exactly once (per-run, not per-step), representing inter-individual variability.

**Reproducibility**: A Monte Carlo session can be made reproducible by declaring a fixed seed in `optimization.mc.seed`. When `seed` is omitted or `null`, the engine generates a random seed each session (suitable for exploration). When a fixed integer seed is declared, every run of the model produces identical trajectories, enabling result sharing and citation. The engine must return the actual seed used (`session_seed`) in its API response so users can record it.

---

## 2.4 Evidence: Literature Effect Sizes via `evidence_type`

Literature-derived effect sizes (RR, OR, HR, Cohen's d, incidence rates, regression coefficients, PK constants) are declared as ordinary `variables:` entries with `type: parameter` plus an additional `evidence_type` field. An OR=1.65 cannot enter an equation directly, but the Loader-computed effective coefficient can — `evidence_type` tells the Loader which conversion to apply. There is no separate top-level `evidence:` block; evidence is a variable like any other, just one whose raw literature value needs converting before equations can use it.

The Loader converts `value` in place at load time (same variable name, no `_effective` suffix) and additionally records two read-only provenance fields for inspection/audit: `evidence_type` (the original effect-size type) and `evidence_raw_value` (the literature value before conversion).

```yaml
variables:
  # Relative risk — used as multiplier directly, no conversion needed
  smoking_lung_cancer_rr:
    type: parameter
    evidence_type: rr
    value: 14.0
    reference: "Doll & Hill (1950) BMJ"

  # Odds ratio — requires baseline_prevalence for conversion
  obesity_diabetes_or:
    type: parameter
    evidence_type: or
    value: 1.65
    baseline_prevalence: 0.23
    reference: "..."

  # Hazard ratio — references a co-declared ir variable as baseline
  chemo_mortality_hr:
    type: parameter
    evidence_type: hr
    value: 0.82
    baseline_ref: chemotherapy_baseline_ir
    reference: "..."

  # Cohen's d — requires population_sd
  exercise_fev1_effect:
    type: parameter
    evidence_type: cohens_d
    value: 0.68
    population_sd: 0.5
    unit: L
    reference: "..."

  # Incidence rate
  annual_diabetes_ir:
    type: parameter
    evidence_type: ir
    value: 0.05
    unit: prob/year

  # Absolute risk difference
  statin_cvd_ard:
    type: parameter
    evidence_type: ard
    value: 0.012
    unit: prob/year

  # Regression coefficient
  age_bp_beta:
    type: parameter
    evidence_type: beta
    value: 0.45
    unit: mmHg/year

  # PK/PD parameter (directly measured)
  aspirin_ke:
    type: parameter
    evidence_type: pk
    value: 0.198
    unit: 1/hour
```

Declaring `evidence_type` on an entry whose `type` is not `parameter` is a load error.

### Loader Conversion Rules

| `evidence_type` | Conversion equation                          | Required auxiliary fields |
|-----------------|-----------------------------------------------|--------------------------|
| `rr`            | `effective = value`                         | —                        |
| `or`            | `effective = OR / ((1−p₀) + p₀×OR)`        | `baseline_prevalence`    |
| `hr`            | `effective = baseline_value × HR`           | `baseline_ref`           |
| `ard`           | `effective = value`                         | —                        |
| `cohens_d`      | `effective = d × population_sd`             | `population_sd`          |
| `ir`            | `effective = value`                         | —                        |
| `beta`          | `effective = value`                         | —                        |
| `pk`            | `effective = value`                         | —                        |

`baseline_ref` must point to another `variables:` entry in the same file declaring `evidence_type: ir` or `evidence_type: ard`.

### Optional automatic wiring: `applies_to`

For the five types whose wiring into a state variable's dynamics has exactly one unambiguous form (`ir`/`ard`/`hr`/`rr`/`or` — "the converted coefficient is a rate, accumulate it into a target state"), declaring `applies_to: <state_variable_name>` (plus `step_unit`, and `rate_unit` on the `ir`/`ard` side of any baseline) makes the Loader auto-generate the corresponding dynamics instead of the modeler hand-writing them. `cohens_d`, `beta`, and `pk` never support `applies_to` — their wiring is itself a modeling choice (functional form, regression structure, compartment structure) that the engine cannot assume; these three always require hand-written `dynamics`. Declaring `applies_to` on an entry without `evidence_type`, or on a `cohens_d`/`beta`/`pk` entry, is a load error, as is two evidence entries declaring the same `applies_to` target (how multiple risk factors combine — multiplicative vs. additive — is a modeling decision the engine does not make for you).

Evidence-derived parameters never participate in any optimization loop.

---

### 2.5 Array Values

A variable may hold a short list of numbers, such as a location `[longitude, latitude]` in degrees. An array value is written as a YAML list, its `bounds` if any apply to each element, and an equation may assign it a list expression such as `'[-8.0, 31.63]'`. Arrays serve positions and ranges; quantities that equations compute with stay single numbers.

## 3. Equations

The `equations:` block defines dynamic equations and instantaneous algebraic relationships.

### 3.1 Equation Structure

```yaml
equations:
  gfr_decline:
    description: "GFR declines daily at rate modulated by protein intake"
    reference: "KDIGO 2020"
    condition: "gfr > 5"                # Equation only applies when condition is true
    priority: 1                         # Execution order within the same step (higher = first)
    dynamics:                           # State derivatives — multiplied by step automatically
      gfr: >
        gfr - gfr * gfr_decline_rate
        * (1 if protein_intake > 0.8 else protein_restriction_rr)
        * step

  muscle_protein_balance:
    description: "Net muscle protein synthesis minus catabolism"
    dynamics:
      muscle_mass: >
        muscle_mass
        + (protein_synthesis_rate * protein_intake - muscle_catabolism_rate)
        * (1 - ckd_catabolism_multiplier * max(0, (60 - gfr) / 60))
        * step

  ckd_stage_update:
    description: "Instantaneous CKD stage classification"
    dynamics:
      ckd_stage: >
        1 if gfr >= 90
        else 2 if gfr >= 60
        else 3 if gfr >= 30
        else 4 if gfr >= 15
        else 5
```

### 3.2 Equation Expression Language

Equation expressions are Python-compatible arithmetic strings. Available symbols:

| Symbol | Meaning |
|--------|---------|
| Any declared variable name | Current value of that variable |
| `step` | Current step duration expressed in this formula's own declared `step_unit` (see Terms) |
| `t` or `time` | Elapsed time in declared unit |
| `year` | The calendar year of the current step, from `simulation.start_date` and the elapsed time; years before AD 1 are negative, as in ISO 8601 |
| `lonlat` | The place of the run, `[longitude, latitude]` in degrees: the `lonlat` variable of the person being run when the merged model declares one, otherwise `simulation.lonlat`, the place given to the run, such as the centre of a grid cell being exported; without either, no place matches |
| `SECOND`, `MINUTE`, `HOUR`, `DAY`, `WEEK` | Absolute conversion constants |
| `sin`, `cos`, `exp`, `log`, `sqrt`, `abs`, `max`, `min` | Standard math functions |
| `if ... else ...` | Ternary conditional |
| `in_box(lonlat, [[lon_min, lon_max], [lat_min, lat_max]])` | 1 when the place lies in the box, else 0; a region of another shape is several boxes joined by `or` |
| `near(lonlat, [lon, lat], radius)` | 1 when the place lies within `radius` degrees of the point, else 0 |

Time and place are judged only in equations, through `year`, `lonlat`, `in_box` and `near`, inside `condition` or a ternary. A place is judged by its coordinates, never by the name of a country or region, since borders change over the centuries while coordinates do not; names go into the `description` of the equation.

**Multiplier rule**: In `dynamics:` blocks, equations that represent rates must explicitly multiply by `step` to convert to a step-sized change. Algebraic assignments (e.g. `ckd_stage`, `performance`) do not use `step`.

### 3.3 Execution Order

Within a single time step, equations are processed in **one pass**, sorted by `priority`
in **descending** order (higher numeric `priority` runs first; default `0`).

For each equation, in order:
1. Evaluate `condition` (default `true`). If false, skip.
2. Evaluate `dynamics:` entries and write the results back to the model variables
   immediately, clamped to `bounds`.

**Sequential (Gauss-Seidel) update semantics**: writes happen immediately, so a equation
executed later in the pass (lower `priority`) reads the values already written by equations
executed earlier in the same step (higher `priority`) — not the values from the previous
step. If equation B depends on equation A's result for the *same* step, give A a higher
`priority` than B.

**Layers of data.** Files that describe the same quantity at different scales are layered by `priority`, coarse first, so the finer one runs later and its value stands: the mechanisms of the world grid 40, climate zones 30, regions 20, points 10. Within one file a base equation that sets the ordinary value of each step runs one above the equations that override it in particular years, so a value never carries over from a step in which its condition held.

### 3.4 Table Equations: `rows`

An equation may take its values from a table instead of expressions. The table is looked up by one key, usually `year` or `age`; each row assigns the variables it names.

```yaml
equations:
  famine_years:
    description: The recorded years of the blight and the famine.
    condition: in_ireland == 1          # the place is judged here
    priority: 10
    rows:
      key: year                         # the symbol or variable to look up by
      fill: none                        # none | hold | linear
      data:
        - {year: 1846, food_supply: 0.55, cold_level: 0.2, epidemic_level: 0.2, reference: ograda1999, note: The potato crop failed}
        - {year: 1847, food_supply: 0.65, epidemic_level: 0.7, reference: ograda1999}
```

| Field | Meaning |
|---|---|
| `key` | The symbol or variable whose current value selects the row |
| `fill` | Between and outside the rows: `none` assigns nothing, leaving the value to a lower layer or a base equation; `hold` keeps the last row at or before the key; `linear` interpolates between neighbouring rows and assigns nothing outside them |
| `data` | The rows, inline, or `{file: <path>.csv}` for a CSV file |

- In each row every column other than the key, `reference`, `note` and `evidence_level` names a `state` variable; an empty cell assigns nothing. `reference` holds citation keys (§7), `note` free text and `evidence_level` the kind of evidence of the row, as on a variable (ADR 0181).
- A CSV file has the same columns, the key first. It lives in `models_csv/` (§14) at the path of its YAML file, and `file` gives that path relative to `models_csv/`.
- The condition of the equation still decides whether the table applies at all, so the place stays in the condition and the year in the table.

---

## 4. Imports

The `imports:` block enables model composition. Imports are resolved recursively.

```yaml
imports:
  - components/medical/renal/ckd_gfr_dynamics
  - components/medical/musculoskeletal/protein_muscle_synthesis
  - components/medical/metabolic/dietary_protein_kinetics
```

### 4.1 Import Resolution Rules

1. Import paths are relative to the model library root, without `.yaml` extension. A path that starts with `./` or `../` is relative to the importing file. In a file outside the model library, such as the `lm/` folder of a game repository (§14.2), a path that starts with `/` names a file of the model library from its root.
2. If a path names a directory, the engine loads `{directory}/{directory_name}.yaml` as the entry point.
3. Imports are resolved depth-first; circular imports are an error.
4. On variable/equation namespace conflicts, **the importing file wins** (root file overrides).
5. After full merge, all equation references must resolve to declared variables; unresolved references are a validation error.

### 4.2 Step Size in Multi-Model Scenarios

Each component's formulas declare their own native `step_unit`, independent of the Scenario's execution `step_size` (ADR 0104). When a Scenario imports components whose formulas were calibrated at a different time unit than the Scenario's own `simulation.step_size`, the engine does not need to choose between simulating each component separately or rescaling coefficients: it computes `step` per formula as `step_size_sec / step_unit_sec`, so the same execution step size correctly drives every imported formula at its own calibrated unit.

The `step` symbol in each formula's `dynamics` always equals that formula's own native step in its declared `step_unit`, ensuring equation coefficients remain stable regardless of the Scenario's execution `step_size`.

---

## 5. Simulation Block

The `simulation:` block makes an LM file a runnable Scenario. Time-varying inputs are declared inside one or more named `plans`; there is no bare top-level schedule list — every Scenario has at least one plan, even if only one.

```yaml
simulation:
  step_size:                            # Required (ADR 0104)
    value: 1
    unit: day                           # second | minute | hour | day | week | month | year
  start_date: "2026-01-01"             # ISO 8601
  end_date:   "2026-12-31"

  output_variables:                    # Optional: select specific variables by name
    - gfr
    - muscle_mass
    - ckd_stage

  output_types: [input, state]         # Optional: select all variables of listed types

  plans:                                # Required: at least one named plan
    - id: "kidney_first"
      label: "Kidney Protection Priority"
      regimens:                         # Time-varying input drivers for this plan
        - variable: protein_intake
          time_start: "08:00"           # HH:MM, 24-hour; see §5.1 for window-width defaults
          value: 0.8                    # total quantity delivered within the window
          days: [Mon, Tue, Wed, Thu, Fri, Sat, Sun]   # omit = every day
          date_range: ["2026-01-01", "2026-03-31"]     # omit = entire simulation period
          label: "Restriction phase"
        - variable: protein_intake
          time_start: "08:00"
          value: 1.0
          date_range: ["2026-04-01", "2026-12-31"]
          label: "Maintenance phase"
    - id: "muscle_first"
      label: "Muscle Preservation Priority"
      regimens:
        - variable: protein_intake
          time_start: "08:00"
          value: 1.2
          label: "High protein"
```

### 5.1 Regimen Entry Format

Each entry in a plan's `regimens` list declares a `[time_start, time_end)` window during which the total `value` is delivered, spread evenly across the steps that fall inside it (this is the *sustained* execution model — a window narrowed to a single step is numerically identical to what earlier tooling called a "pulse"). Outside the window the variable's contribution is 0. Fields:

| Field | Required | Description |
|-------|----------|-------------|
| `variable` | Yes | Must be a declared `type: input` variable |
| `time_start` | No | `HH:MM` 24-hour window start; see window-width defaults below |
| `time_end` | No | `HH:MM` 24-hour window end; see window-width defaults below |
| `value` | Yes | Total quantity delivered within the window (not a per-step rate); independent of step size or window width |
| `days` | No | Three-letter day list (`Mon`–`Sun`); omit = every day |
| `date_range` | No | `["YYYY-MM-DD", "YYYY-MM-DD"]`; omit = entire simulation period |
| `label` | No | Human-readable label for GUI display |
| `delivery` | No | `total` (default) or `level`, see below |

**Window-width defaults**: `time_start`/`time_end` are both optional, and omitting them is a deliberate choice, not missing configuration — engines resolve the window as follows:

| Written | Resulting window | Typical use |
|---|---|---|
| Neither given | Full day `["00:00", "24:00"]` | Day-rate inputs (daily caloric deficit, daily average intake) that have no meaningful "moment it happens" |
| Only `time_start` given | `time_end = time_start` (single-step window) | Discrete events (a meal, a dose) — numerically what earlier tooling called a "pulse" |
| Both given | Explicit interval | Sustained intensity/protection spanning multiple steps in a sub-day-step-size model |

**`delivery`: total vs. level (ADR 0132)**: with the default `delivery: total`, or `delivery` omitted, `value` is the window's total quantity, spread evenly across every step inside the resolved window, which suits a variable that downstream equations accumulate, such as a training load or a meal's calories. With `delivery: level`, `value` is instead delivered unchanged to every step inside the window rather than divided, which suits a variable whose value is a current state or setting that downstream equations read as an instantaneous quantity rather than sum, such as a sleep duration, a bedtime, or a care intensity. Both modes share the same window-width resolution above; `delivery` only changes how `value` is spread within the resolved window, not how the window itself is determined. For the extensive/intensive-quantity framing behind this distinction, how it interacts with `days`/`date_range`, and the judgment rule for choosing between the two, see `docs/authoring/regimens_and_optimization.md`.

Multiple entries for the same variable with non-overlapping `date_range` represent the K×4 Regimen segments (see §7); the recommended way to express a multi-phase regimen is one `date_range`-free baseline entry (in effect for the whole simulation) plus one or more `date_range`-scoped entries carrying the *delta* relative to baseline — this way a missing or mistyped `date_range` on a delta entry only shifts a few days at the margin, rather than silently stacking a full duplicate target value on top of another phase's.

### 5.2 Plans

Each entry in `simulation.plans` is an independently runnable named scenario with its own `regimens` list. When a model is loaded, engines present all plans for parallel simulation. Plans do not override each other; each runs as an independent session.

### 5.3 Monte Carlo (simulation.mc)

`simulation.mc` controls the number of Monte Carlo runs for GUI visualization. It is **completely independent** from `optimization.mc`; neither block inherits from the other.

```yaml
simulation:
  mc:
    runs: 30    # Number of visualization trajectories; omit or 1 = deterministic (single run)
    seed: 19    # Optional; fixed integer = reproducible, omit = new random seed each session
```

When `runs > 1`, the engine draws all distribution-valued `parameter` variables independently for each run. The engine must expose the actual seed used (`session_seed`) in its API response so results can be reproduced. The GUI renders N semi-transparent thin lines plus one mean line.

`algorithm.seed` (in `optimization.algorithm`) controls only the NSGA-II population initialization; it has no effect on MC sampling.

---

## 6. Optimizer Block

The `optimization:` block is a **top-level key** (not nested under `simulation:`). It defines a multi-objective optimization problem whose decision variables are `input` variable schedules. When present, a conforming engine searches for Pareto-optimal K×4 Regimens (see §8). After optimization completes, results are written back into `optimization.results`.

### Independence Principle

`simulation:` and `optimization:` are independent scenario descriptions that may be converted between each other by an interactive tool. A file may contain one, both, or neither. The optimization block defines its own evaluation context; fields absent from the optimization block fall back to their simulation-block equivalents.

| Concern | simulation | optimization |
|---------|-----------|-----------|
| Time range | `simulation.start_date` / `end_date` | `optimization.start_date` / `end_date` (optional override) |
| Step size | `simulation.step_size` | `optimization.step_size` (optional override) |
| Fixed inputs + Decision variables | `simulation.plans[*].regimens` (visualization) | `optimization.startpoint.regimens` (unified list, independent evaluation) |

`optimization.startpoint.regimens` is a unified list of both fixed background inputs (entries with no `optimize:` block) and decision variables (entries with an `optimize:` block); `startpoint` describes the initial protocol the optimizer searches from. The optimizer never reads `simulation.plans[*].regimens` — the two paths are fully independent, and `optimization.startpoint.regimens` must be declared explicitly (no implicit fallback between them).

```yaml
optimization:
  method: nsga2                        # nsga2 | l-bfgs-b | nelder-mead

  # Evaluation time window (optional; defaults to simulation.start_date/end_date/step_size)
  start_date: "YYYY-MM-DD"            # Optional; overrides simulation.start_date for optimizer evaluation
  end_date:   "YYYY-MM-DD"            # Optional; overrides simulation.end_date for optimizer evaluation
  step_size:                           # Optional; overrides simulation.step_size for optimizer evaluation
    value: 1
    unit: day                          # minute | hour | day

  objectives:
    - variable: muscle_mass
      metric: final                    # final | max | min | mean
      direction: maximize
    - variable: gfr
      metric: final
      direction: maximize

  constraints:                         # Optional
    - variable: gfr
      condition: ">= 15"               # supports <=, >=, <, >, ==
    - variable: protein_intake
      condition: "<= 1.2"
      metric: mean                     # final | max | min | mean; omit = condition must hold at every timestep

  algorithm:                           # Optional; defaults pop=50, gen=80, seed=42
    population_size: 100
    n_generations: 200
    seed: 19                           # NSGA-II genetic-algorithm seed, unrelated to MC

  # Monte Carlo settings (optional; controls inner-loop variability sampling during optimization)
  # Completely independent from simulation.mc — do NOT inherit from each other.
  mc:
    runs: 5                  # Inner MC runs per candidate evaluation; omit or 1 = deterministic
    seed: 19                 # Optional; fixed integer = reproducible, omit = random each session

  startpoint:
    regimens:                          # Decision variables + fixed background inputs, unified list
      - variable: background_drug      # Fixed background quantity (no optimize: block)
        time_start: "08:00"
        value: 500
        days: [Mon, Tue, Wed, Thu, Fri, Sat, Sun]
      - variable: protein_intake       # T1: value search (decision variable)
        time_start: "08:00"
        days: [Mon, Tue, Wed, Thu, Fri, Sat, Sun]
        label: "Protein dose"
        optimize:
          value: [0.3, 1.5]            # [lo, hi] search range

  results:                             # Written back by the GUI after optimization completes; no manual editing needed
    generated_at: "2026-05-10"
    method: nsga2
    n_solutions: 12
    elapsed_seconds: 87.3
    pareto_front:                      # All non-dominated solutions (flow-style, one per line)
      - {x: [0.60], f: [62.1, 48.3]}
      - {x: [0.80], f: [64.8, 46.2]}
      - {x: [1.00], f: [66.9, 43.8]}
    recommended:                        # Modeler-selected representative point (not the unique optimum)
      x: [0.80]                        # Decision-variable values, in optimization.startpoint.regimens decision-entry order
      f: [64.8, 46.2]                  # Objective values, in objectives order
```

Human-readable regimens/objective dictionaries are not stored alongside `x`/`f` — both the human-readable display and "send to Sim" reconstruct them on demand by decoding `x`/`f` against `optimization.startpoint.regimens` and `objectives` (avoiding two formats that can drift out of sync).

### 6.1 Evaluation Time Window

The `optimization` block may declare an independent evaluation time window (`start_date` / `end_date` / `step_size`). This window governs the simulation that the engine runs internally on each fitness evaluation. When absent, the engine inherits values from `simulation.start_date`/`end_date`/`step_size`.

**Use cases:**
- **Reproducibility**: when `optimization.results` is published, readers can reproduce the Pareto front by rerunning with the declared evaluation window.
- **Accelerated search**: a shorter evaluation window (e.g., 2 years instead of 5) reduces per-evaluation cost while preserving search quality, provided the objective variable reaches a stable value within the window.
- **Decoupled visualization**: `simulation.start_date`/`end_date` controls the GUI display; `optimization.start_date`/`end_date` controls what the optimizer actually evaluates — these may differ.

A conforming engine must apply the following priority when resolving evaluation time:
1. Values passed by the interactive session (e.g., GUI toolbar) as runtime overrides — highest priority.
2. `optimization.start_date` / `end_date` / `step_size` — declared in the LM file.
3. `simulation.start_date` / `end_date` / `step_size` — inherited defaults.

### 6.2 optimization.results Design Principles

- **Results travel with the model**: `optimization.results` is serialized into the same YAML file as the model. Publishing the model = publishing the Pareto front.
- **`recommended` is not `best`**: Multi-objective optimization has no unique optimum. `recommended` is a researcher-selected representative point from the Pareto front, chosen to illustrate a specific tradeoff. Users should inspect the full `pareto_front`. The field is named `recommended` rather than `reference` to avoid colliding with the unrelated `reference` field used elsewhere for literature citations (on `variables.<name>` / `equations.<name>`).
- **Warm-start**: Engines may initialize subsequent runs from `pareto_front` vectors to continue improving the front.
- **Overwrite on save**: `results` is wholly replaced each time the researcher saves; no append semantics.

---

## 7. References Block

The `references:` block is a **top-level key** (not nested under `metadata:`, ADR 0151). It lists the literature sources a model draws on, separately from the per-entry `reference:` field already available on individual `variables.<name>` / `equations.<name>` entries — the two are independent and neither is required to point at the other.

```yaml
references:
  - citation: "KDIGO 2020 Clinical Practice Guideline for Diabetes Management in CKD. Kidney Int."
    description: "GFR decline rate and protein restriction threshold."
  - citation: "Bauer J et al. (2013) Sarcopenia in CKD. NDT."
    description: "Muscle loss rate under CKD."
```

**Citation keys.** An entry may carry an `id`, a citation key in the manner of BibTeX or Zotero, such as `ograda1999`; the `reference` fields of variables, equations and table rows then name the key, or a list of keys. A `reference` value that matches no `id` is read as free text, as in 1.0.

```yaml
references:
  - id: ograda1999
    citation: "Ó Gráda C. 1999, Black '47 and Beyond, Princeton University Press."
    description: The years of the blight and the size of the excess mortality.
```

Each entry may be a plain citation string, or an object pairing the citation with what it specifically contributes to this model; see `docs/authoring/description_writing.md`. `references:` is recommended whenever any parameter in the file comes from literature (see §9.1 Required Fields); it is not read or validated by the Reference Engine loader, so an LM-compatible engine treats it as opaque documentation rather than a field with runtime effect.

---

An entry may also record a fact of the world instead of a source (ADR 0181): it has a `strand` naming what the fact is about, such as `economy`, `polity`, `military`, `health`, `daily` or `local`, the years it holds as `year` or `years`, the `fact` in words, a `value` and `unit` when it has a number, its `evidence_level` and its `reference`. Such facts are read by people and by the tools of a game; an equation never reads them, and a fact an equation needs is a variable.

## 8. K×4 Regimen Specification

**K×4 Regimen** is LM format's canonical input formalism for behavioral intervention optimization. It is a first-class part of the LM format specification, not an engine feature.

### 8.1 Motivation

Clinical interventions are not arbitrary continuous control signals — they are schedules that a real person must execute. A medication regimen is "take 2 tablets at 8am and 8pm." An exercise plan is "30 minutes of walking on Monday, Wednesday, Friday." A dietary plan is "reduce protein to 0.6 g/kg/day for the first 4 weeks."

Standard continuous optimal control outputs (a control signal u(t) for every time step) are:
- Computationally expensive (search space scales as T × N, where T is time steps and N is variables)
- Clinically uninterpretable and unexecutable by patients

K×4 Regimen addresses this by formalizing interventions as a finite set of **calendar-semantic segments**.

### 8.2 Formal Definition

A **K×4 Regimen** for a single input variable is defined as:

```
R = {(t_k, d_k, p_k, v_k) : k = 1, ..., K}
```

Where:
- `K` is the number of schedule segments (the design choice)
- `t_k` ∈ ℝ: start time of segment k (in declared unit)
- `d_k` ∈ ℝ₊: duration of segment k
- `p_k` ∈ {daily, weekly, ...}: periodicity (how often within the segment)
- `v_k` ∈ ℝ: dose or value for each occurrence in segment k

The search space of a K×4 Regimen over K segments is **4K dimensions**, independent of simulation time T. For typical clinical interventions (K = 2–6), this reduces the search space by a factor of T/4K relative to step-by-step control, often 30× or more.

### 8.3 Calendar Semantics

K×4 Regimen outputs are directly human-readable and exportable:
- Each segment maps to a block of calendar entries (iCal format)
- `t_k` and `d_k` map to DTSTART and DURATION
- `p_k` maps to RRULE (DAILY, WEEKLY, etc.)
- `v_k` maps to the event description (dose, duration, intensity)

This makes K×4 Regimen the **only optimization output format** in LM format that can be directly given to a patient as an executable plan.

### 8.4 YAML Representation

A K×4 Regimen is expressed in a plan's `regimens` list (§5.1) as multiple entries for the same variable, each with a distinct `date_range` (one entry per segment):

```yaml
simulation:
  plans:
    - id: default
      regimens:
        - variable: protein_intake      # segment 1: t₁=day 0, d₁=60 days, p₁=daily, v₁=0.6
          time_start: "08:00"
          value: 0.6
          date_range: ["2026-01-01", "2026-03-01"]
          label: "Restriction phase"
        - variable: protein_intake      # segment 2: t₂=day 60, d₂=90 days, p₂=daily, v₂=0.8
          time_start: "08:00"
          value: 0.8
          date_range: ["2026-03-02", "2026-06-29"]
          label: "Relaxation phase"
        - variable: protein_intake      # segment 3: t₃=day 150, d₃=215 days, p₃=daily, v₃=1.0
          time_start: "08:00"
          value: 1.0
          date_range: ["2026-06-30", "2026-12-31"]
          label: "Maintenance phase"
```

A solved K×4 Regimen from optimization is serialized as an `x` vector in `optimization.results.recommended` (see §6), decoded against the decision entries in `optimization.startpoint.regimens` in the same order — engines reconstruct the human-readable per-segment values from `x` on demand rather than storing a separate decoded dictionary (see §6, "optimization.results Design Principles").

The underlying `time_start`/`date_range` YAML is human-readable and can be exported as iCal: each segment maps to one VEVENT with DTSTART, DURATION, RRULE (daily), and DESCRIPTION (dose value).

---

## 9. Model Library Standards

An LM file is eligible for submission to the **LM Open Model Library** if it meets all of the following:

### 9.1 Required Fields

- `metadata.name`, `metadata.version`, `metadata.description`
- `metadata.authors` (at least one author with name)
- `references` (at least one entry for each literature-derived parameter, or a `reference` on the individual `variables`/`equations` entry it supports)
- `metadata.lm_format_version: "1.1"`, or "1.0" for a file that uses none of the additions of §10.3

### 9.2 Validation

A Library-eligible LM file must pass validation by an LM-compatible engine:
- All variable references in equations resolve to declared variables
- All import paths resolve
- Initial values are within declared bounds
- No circular imports

### 9.3 Quality Status: `metadata.todo`

Whether an LM file is publication-ready is tracked entirely by a structured `metadata.todo` field, independent of the file name:

```yaml
metadata:
  todo:
    - type: nosim | noopt | noref | quality | other
      issue: "One-sentence description of the problem"
      evidence: "Diagnostic basis: specific numbers/behavior/how to reproduce, so the next pass doesn't have to re-diagnose"
      next: "Suggested next step, or the options left for a human to decide — this field does not decide for them"
```

- `type` meanings: `nosim` = `--sim` cannot run; `noopt` = `--sim` passes but the optimizer fails; `noref` = missing literature sourcing (a `TODO:SOURCE` marker is present); `quality` = both `--sim`/`--opt` succeed but the result is suspect (e.g. a degenerate Pareto front, an empty feasible region); `other` = anything else.
- **No `metadata.todo` (or an empty list) means confirmed passing and publication-ready**: `--sim` succeeds, `--opt` succeeds (or is skipped when no `optimization:` block is present), every parameter has a literature source, and results show no red flags.
- Once every `todo` item is resolved, remove the field entirely — the file returns to a "clean" state. The file name is never part of this signal (a prior convention encoded status via filename suffixes such as `_HOLD`; renaming broke other files' `imports:` paths and has been removed).

An optional YAML field `metadata.reviewed` indicates whether mechanisms and parameter magnitudes have been manually verified. This is not a publication gate. Write it as a single line, `true` or `false` followed by a free-text note, the same `value - note` notation as `metadata.ratings` (§ ratings.md):

```yaml
metadata:
  reviewed: false - Batch-drafted with AI assistance, not yet manually reviewed.
```

Once reviewed, overwrite the line rather than deleting it, keeping the note as a record of who reviewed it and what was checked:

```yaml
metadata:
  reviewed: true - Reviewed by Fan Shen, mechanism and parameters checked against cited sources.
```

A bare `metadata.reviewed: true` with no trailing note remains valid. An LM-compatible engine or GUI reads only the leading `true`/`false` token; the note is for human readers.

### 9.4 Contribution License Agreement

By contributing an LM file to the LM Open Model Library, contributors confirm:
1. They have the right to submit the contribution.
2. They agree to license their model contribution under the terms stated in the receiving repository's `LICENSE` file, currently CC BY 4.0 for YAML model content.
3. The contribution does not reproduce verbatim text from copyrighted materials.

---

## 10. Versioning

### 10.1 Versioning Policy

LM format uses semantic versioning:
- **Patch** (1.0.x): Clarifications, editorial fixes, no schema changes
- **Minor** (1.x.0): Backward-compatible additions (new optional fields)
- **Major** (x.0.0): Breaking schema changes

LM files declare `metadata.lm_format_version` to indicate which version of the specification they target. LM-compatible engines should accept files targeting older LM format versions.

### 10.2 Planned Extensions (LM format 1.1+)

- Validation metadata (uncertainty ranges, sensitivity indices)
- Model composition constraints (required/prohibited imports)
- Probabilistic event modeling (stochastic state transitions) — not to be confused with the already-implemented Monte Carlo parameter sampling (§2.3/§5.3/§6): MC draws each distribution-valued `parameter` once per run to represent inter-individual variability, while this planned extension is about a state variable making a stochastic transition *during* a run (e.g. a Markov-style jump), which no equation expression can currently do (§3.2 lists no random-draw function)

### 10.3 Additions in 1.1

| Addition | Section | Reference Engine |
|---|---|---|
| What each block holds; a value is written where what it depends on is set | §1.2, §2.1 | Equations writing only states is checked (ADR 0176) |
| Array values | §2.5 | Supported; not clamped by `bounds` |
| `year` and `lonlat` symbols; `in_box` and `near`; `simulation.lonlat` | §3.2 | Supported |
| Layers of data by `priority`; base equations | §3.3 | Uses the existing priority order |
| Table equations `rows`, inline or from CSV | §3.4 | Supported; the loader turns each column into a lookup expression |
| Imports with `/` from outside the library | §4.1 | Supported |
| Citation keys in `references` | §7 | Nothing to run; `references` stays documentation |
| `evidence_level` in a row of a table equation (ADR 0181) | §3.4 | Supported; read as text, not as a variable |
| Facts of the world in `references`, an entry with a `strand` (ADR 0181) | §7 | Nothing to run; read by people and by the tools of a game |
| Library layout and the data of games; `models/history` and the facts pack (ADR 0180) | §14 | In place |

A model that uses an array value, `year`, `lonlat`, `in_box`, `near` or a table equation runs on the reference solver; the fast and compiled solvers hand it over. The browser core of the games does not read the additions yet.

Features already implemented in Reference Engine (backported into LM format 1.0): `evidence_type`-based effect-size declarations (§2.4), `simulation.plans[*].regimens` (§5), `optimization.results` (§6).

---

## 11. Reference Implementation

The **LM Reference Engine** is the first software implementation of this specification.

```
LM Reference Engine
Initial author: Fan Shen
Institutional affiliation: Sun Yat-sen University, School of Systems Science and Engineering
Repository: [GITHUB_URL]
License: CC BY 4.0 (documentation, YAML schemas)
```

The Reference Engine is **one possible implementation** of LM format. Other engines — commercial or open-source — may implement LM format compatibility independently. A conforming engine must:

1. Load and parse LM format 1.0 YAML files
2. Resolve imports recursively
3. Validate all variable references and bounds
4. Execute equations in the declared priority order with correct step-scaling
5. Support K×4 Regimen as an optimization input formalism
6. Serialize solved Regimens in the format defined in §6 and §8.4

---

## 12. Citation

If you use LM format in a publication, please cite:

```bibtex
@techreport{shen2026lmformat,
  title     = {{Life Matters Format (LM format) 1.0: An Open YAML Specification
                for Executable Health and Social Dynamics Models}},
  author    = {Shen, Fan},
  year      = {2026},
  institution = {Sun Yat-sen University, School of Systems Science and Engineering},
  note      = {Available at: [GITHUB_URL]. DOI: [ZENODO_DOI]}
}
```

If you use the LM Reference Engine, additionally cite:

```bibtex
@article{shen2026lmengine,
  title   = {{Life Matters: A YAML Model Format and Reference Engine for
              Health and Social Dynamics Simulation}},
  author  = {Shen, Fan},
  journal = {[TARGET_JOURNAL]},
  year    = {2026},
  note    = {Under review}
}
```

---

## 13. Governance

LM format 1.1 is authored and maintained by Fan Shen. The specification is intended to evolve as a **shared research commons** — meaning:

- The format itself is public and open.
- Anyone may implement an LM-compatible engine.
- Contributions to the format specification may be proposed via the public repository.
- Commercial products may implement or support the LM Format; the LM name should primarily identify the open specification, model library, and scholarly community.

> LM is intended to function as a shared research commons rather than an exclusive commercial brand. Commercial products may implement or support the LM Format, but the LM name should primarily identify the open specification, model library, and scholarly community.

---

## 14. Model Library Layout and the Data of Games

### 14.1 Folders of the Library Repository

| Folder | Holds |
|---|---|
| `models/` | Every LM YAML file of the library; the root against which imports resolve |
| `models_csv/` | CSV tables read by table equations, each at the same relative path as the YAML file that reads it, such as `models_csv/history/points/ireland/ireland_1845.csv` for `models/history/points/ireland/ireland_1845.yaml` |
| `models_bin/` | Data read only by tools, such as the world grid in `models_bin/grid/` with its `grid.json` and `cells.csv`, and beside it the catalogues of sources and dimensions, the calibration data and the reports of the grid |

Kinds of file are told apart by folder, not by a field (ADR 0075). Within `models/`:

| Folder | Holds |
|---|---|
| `systems/` | Systems: imports, step, outputs and conversion equations for a body to be run |
| `presets/` | Initial values of a kind of body, for import, such as a frail elder |
| `history/points/<realm>/` | Points: one place and a span of years; a realm is a state, a people or a culture |
| `history/mechanisms/` | Mechanisms of the world grid |
| `history/zones/`, `history/regions/` | Climate zones and regions, each a file whose equations judge `lonlat` |
| `history/timelines/` | The spread of a crop, a medicine or a technique through a region; another source is another file that imports and overrides |
| `history/institutions/` | Institutions and the doors they open by stratum, such as examinations or a sea ban |
| `history/people/` | Real people: dates, places by year and recorded facts, one file a person, shared by every game |
| `history/rules/` | Prototypes for import, such as the strata of an agrarian society |
| `games/<game>/` | The main model of one game, its fictional people in `people/` and its rules in `events/` (§14.2) |
| `references/`, `papers/` and the other existing folders | As in 1.0 |

Every LM file is under `models/`; files of other formats are beside it, CSV in `models_csv/` and data read only by tools in `models_bin/`. The library holds no code: the tools of the world grid are the `history` plugin of the Reference Engine, which reads the layers of `models/history/` through the loader of the engine and evaluates them for a place and a year with one step of the engine (ADR 0180).

### 14.2 The Data of Games

A game writes the data it computes with as LM files, in the same format as the library, so that the engine, the GUI and every other game read them alike.

- Facts of the world and of real people, and anything two games could share, go into the library: points, zones, regions, timelines, institutions, real people, prototypes, systems and presets.
- What belongs to one game also goes into the library, under `models/games/<game>/`: the main model of the game, a system that imports what the game runs and holds its conversion equations, its outputs and an optimization block for the decisions the game asks LM to weigh; `people/` for fictional people, each importing the main model and changing values and seed only; `events/` for the rules of the game written as equations, such as how a crowd changes a mood.
- The game repository keeps one folder `lm/`, where `deploy.yaml`, written by the game, names the files of the library it needs, and the `lm_pack` plugin of the Reference Engine writes the packs made from them and the runtimes that run them (ADR 0179). Points of `models/history/points/` and cells of the world grid a game needs are named under `facts` and written into `lm/packs/facts/` (ADR 0180). A game reads the packs and never the library.
- The text and play of a game stay in the files of the game: names on screen, dialogue, choices, items, ranks, scoring. They are matched to the LM file by its `metadata.name`.
- A generic file is imported by a specific one, which writes only what differs.
- A game with a long table of values writes it as a table equation, inline or in CSV.

---

*Life Matters Format (LM format) 1.1 — Draft, Fan Shen, 2026-12-09*  
*Life Matters Format (LM format) 1.0 — Initial draft, Fan Shen, 2026-05-10*  
*Sun Yat-sen University, School of Systems Science and Engineering*
