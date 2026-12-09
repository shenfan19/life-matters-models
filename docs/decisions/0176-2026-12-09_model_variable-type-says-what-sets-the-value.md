# 0176 — The Type of a Variable Says What Sets Its Value

**Date**: 2026-12-09
**Status**: ✅ implemented

---

## Background

LM format 1.0 gives a variable one of three types, `state`, `input` and `parameter`, and §2.1 defines a parameter as a constant, sampled at most once per run. The engine relies on the type in several places: Monte Carlo samples only parameters, regimens drive inputs and set every driven input to 0 at the start of each step, the optimizer treats inputs and parameters as what it can adjust, and the GUI shows inputs as regimen cards. Nothing checked which variables an equation writes, so an equation could overwrite a parameter or reset an input without an error. In the library twelve declarations did so: three organ or metabolism coefficients declared as parameters that equations change, two stubs of a stability subset declared as parameters that an imported system writes, and seven inputs that an equation sets back to 0 after consuming them.

## Decision

**1. The type says what sets the value during a run.**

| Type | Value set by | `value` in `variables:` |
|---|---|---|
| `state` | Equations, every step | The initial value |
| `input` | The regimens of a plan, every step; the optimizer searches them | The default when no regimen drives it |
| `parameter` | `value` alone, once at load; a distribution is sampled once per run | The constant |

**2. An equation writes only `state` variables.** An equation that writes an `input` or a `parameter` is a validation error naming the equation, the variable and its type. Regimens already drive only `input` variables (§5.1).

**3. A coefficient that changes is a state.** A quantity used as a coefficient by other equations but changed during the run, such as an organ function that declines with disease, a yearly food supply or a switch that depends on the year, is a `state` with its initial value in `value`; the rate of its change is the `parameter`.

**4. A consumed input is not reset by an equation.** The engine sets every input that a regimen drives to 0 at the start of each step before adding that step's deliveries, so an equation that consumes a meal or a dose does not write the input back to 0.

## Changes

- Format specification §2.1: a column for what sets the value and the rule of points 2 and 3.
- Authoring guide `variables_and_equations.md`: the rule and points 3 and 4.
- Authoring guide `stability_verification.md` and `test_validation/human_body_stability/human_body_stability_ladder.py`: a stub that the chosen systems only read is a parameter fixed at its reference value; a stub they also write is a state starting from it.
- Reference engine `validator.py`: the check of point 2, with the fixtures `test_invalid_equation_writes_parameter.yaml` and `test_invalid_equation_writes_input.yaml` and their tests in `test_verification/errors/test_structural_errors.py`.
- Models: `liver_function` and `pancreatic_function` in `physiology_2026.yaml` and `metabolism_rate` in `energy_balance_2026.yaml` become states; `diet_quality_shift` and `intake_shift_kcal` in `appetite_stability_2026.yaml` become states; the resets of `food_carbohydrate`, `food_fat`, `food_protein` and `water_intake` in `nutrition_intake_2026.yaml` and of `banana_intake`, `berry_intake` and `meat_intake` in the three food models are removed.

## Consequences

- The three types map onto the three blocks that set values: `variables:` for parameters, `equations:` for states, `simulation.plans[].regimens` for inputs.
- Parameter fitting and Monte Carlo sampling act only on quantities that stay constant during a run.
- A model written before this decision that writes an input or a parameter from an equation no longer loads until the variable is declared as a state or the write is removed.
