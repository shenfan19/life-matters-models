# Stability Verification of Coupled Components

A set of component files that read each other's variables can be correct one equation at a time and still be unstable as a whole. A feedback loop that is harmless at a one day step can oscillate at a seven day step, a variable that recovers alone can fail to recover once a second system pushes on it, and a baseline that is a fixed point of each part can drift in the union. This guide describes the stability ladder, a verification procedure that establishes self stability and closure first for each system alone, then for every pair, then for progressively larger subsets up to the full set.

The procedure is implemented by `models/test_validation/human_body_stability/human_body_stability_ladder.py` in this repository, which imports the reference engine from the sibling checkout or from `LM_ENGINE_PATH` and was first applied to the virtual human set under `references/medical/physiology/human_body/`. The scripts read the component files directly, so a new coupling is picked up without editing any scenario.

## Ladder

| Level | Subsets | What it establishes |
|---|---|---|
| 1 | Each system alone | The internal loop of a system is stable when everything it reads from elsewhere is held at reference values |
| 2 | Every pair | A coupling does not destroy the stability of either partner |
| 3 | Every triple | Three way loops are stable, which pairs cannot show |
| 4 to 14 | Random subsets of each size plus one nested chain that adds the most coupled system at each step | Stability is preserved as the coupled region grows |
| 15 | The full set | The complete system is stable |

Levels 1 to 3 are exhaustive. Levels 4 to 14 are sampled because the number of subsets grows combinatorially, and the nested chain guarantees one path from a single system to the full set.

A subset is built by importing the input layer and the chosen system files. Every variable that the chosen equations read or write but that the subset does not own is declared in the root file with its reference value: as a parameter fixed at that value when the chosen equations only read it, and as a state starting from that value when they also write it, since an equation writes only state variables (ADR 0176). The root file overrides imports, and the stub variables are by construction not owned by any imported file, so no conflict arises. The generated scenario is therefore a faithful subset of the full model, and a stub can be dropped simply by adding the owning system to the subset.

## Battery

Each subset is exercised with the same battery of plans built from the inputs that its equations read directly.

| Plan kind | Content | Property tested |
|---|---|---|
| ref | Reference inputs | The baseline is a fixed point |
| const | Each active input held at the low and the high end of its plausible range | Existence of a bounded equilibrium |
| rand | Four random mixes of all active inputs, with energy intake kept within a survivable band around the maintenance need | Robustness under plausible input combinations |
| pulse | One input moved to its far end for 90 days and then returned, plus a 14 day fast and a one week infection challenge, run with every integrator frozen at its initial value | Recovery of the fast loops after a transient |
| walk | Two regime switching plans that redraw all inputs every 56 days | Boundedness under changing conditions |

Every plan runs for eight years at a seven day step. In addition to the plans, the reference plan is rerun from perturbed initial states, and a one year comparison of the one day and the seven day step is made on the reference plan, one random mix and the pulses.

Freezing the integrators in the pulse and perturbation runs is what makes the recovery test sharp. An integrator such as fat mass legitimately keeps an offset after a pulse, and a rule that excused every variable downstream of a displaced integrator would also excuse a latched fast loop whose side effect is to erode that integrator, as a runaway hyperglycemia erodes beta cell function. With the integrators held constant, any fast state that fails to come back is a genuine latch. The integrators themselves are judged in the unfrozen constant plans and in a separate family of perturbations that displaces only them.

## Variable classes

The criteria differ by what a variable is, which the script derives from the equations.

| Class | Definition | Requirement |
|---|---|---|
| Fast state | Written by an equation of the subset and not an integrator | Returns to the reference trajectory after a pulse and after a perturbed start |
| Integrator | No restoring term of its own, such as fat mass, lean mass, ferritin, beta cell function and the cumulative damage variables | Only bounded, non oscillating and not exploding, since it keeps an offset by design |
| Perpetual driver | An integrator that never settles by design, such as age, plaque burden, glomerular filtration rate, lung reserve and liver fibrosis | Slow drift is allowed for it and for every variable that reads it |
| Downstream of an unsettled integrator | Reads an integrator that has not settled by the end of a constant plan | Settling is not required until the integrator settles, oscillation and divergence still are |
| Constant state | Not written by any equation of the subset | Excluded from perturbation, since moving it is equivalent to changing an input |
| Flux variable | A per step quantity such as the tissue energy of one step | Excluded from the step size comparison |

## Criteria

| Code | Severity | Meaning |
|---|---|---|
| NONFINITE, EXCEPTION | fail | A value is not finite or the run raised |
| OSCILLATION | fail | Detrended amplitude above 2 percent of the variable scale with at least six sign changes in the last nine months |
| DIVERGENCE | fail | The change per quarter grows by more than 30 percent between the last two quarters while not an accumulator |
| ref drift or ref pinned | fail | The reference plan drifts or sits on a bound, which contradicts a fixed point |
| STEP_SENSITIVE | warn above 4 percent, fail above 10 percent | The one day and seven day runs differ at one year by that fraction of the variable scale |
| ENERGY_CONSERVATION | fail | The stored energy of fat, lean mass and glycogen differs from the summed energy balance by more than 1 percent, checked whenever no bound was hit |
| DRIFT | warn | A non accumulator still changes by more than 1 percent of its scale per quarter at the end |
| PINNED | warn | A variable sits on a bound under a random mix of plausible inputs, which means the bound is tight for that region |
| PERSISTENT | fail at 90 percent or more of the peak deviation, warn from 20 percent | A fast state keeps that share of a pulse deviation at the end, which at the upper end is a latch |
| NOT_RETURNED | fail at 25 percent of scale or more, warn from 3 percent | A fast state differs from the reference by that share of its scale after a perturbed start, which at the upper end is a second equilibrium |

The variable scale is the larger of the reference median magnitude and five percent of the declared bound range. A variable that saturates only at a single input extreme is recorded as an informational pin, and a resting value that lies on a bound in the reference plan, such as zero infection, is not reported.

## Reading the result

The report has one row per level, a certificate row per state variable giving in how many subsets it appeared and how often it failed or warned, a list of the bounds that saturate under plausible mixes, the failures with the smallest subset in which each first appeared, a pair matrix and the invariant checks. A failure that first appears at level 1 is a defect of a single system. A failure that first appears at level 2 or higher is a defect of a coupling, and the smallest subset that shows it names the two or three systems that interact.

Stability is a necessary condition, not evidence of correctness. A model can be stable and quantitatively wrong, and the ladder says nothing about magnitudes.

## Numerical step size

The failures a ladder finds first are often numerical. An update of the form `x * exp((a - b * x) * step)` is the Ricker map, which is stable only when the growth rate times the step is below 2 and produces period two oscillation and chaos above it. It looks harmless at a one day step with a rate of 0.9 and breaks at a seven day step. Where a growth term has a known closed form over one step, as the logistic equation does, use the exact solution, which is monotone for every step. The same check applies to any equation with a rate that could exceed the reciprocal of the step in some region of state space.

## Fault injection

A verification procedure is only as good as its ability to fail. The command `selftest-faults` therefore copies the components into a scratch directory, injects known faults, points the script at the copy through the environment variable `LM_STAB_COMP_REL`, runs levels 1 and 2, and compares the flagged subsets with the expected ones. The command `selftest` separately checks the criteria against synthetic signals such as a decaying value, a sustained oscillation, exponential growth and a non finite value. Two faults are injected.

| Fault | Where it lives | Expected finding |
|---|---|---|
| A positive loop between cortisol and sympathetic tone with a loop gain of 9 and a one day time constant, split across two systems | Only in the pair | Both systems pass alone, the pair fails with latched pulses and second equilibria |
| A hyperglycemia loop inside the glucose system strong enough to lock at a high value | In one system | The system fails alone and so does every pair that contains it |

With both faults present, the levels 1 and 2 flag exactly the subsets that contain the faulty system or the faulty pair and no others, 16 of 120, which is the intended discrimination. Both self tests are run whenever the criteria change, and a new system has to be added to the `SYSTEMS` table of the script before the ladder covers it.

## Subsets that lack a regulator

A stub fixes a variable at its reference value, which is faithful only while the variable would barely move over the tested range. A subset that contains a reader of a variable but not its regulator can therefore show a runaway that the full set does not have. For example an appetite component reading leptin, together with body composition but without the neuroendocrine system, sees a leptin that stays at its reference value while fat mass grows, which reads as a permanent leptin deficit. Such a finding is reported as a warning at the smallest subset and is interpreted against the full set, where the regulator is present. The level 15 result is the closure test. A finding that persists there is a defect of the model, and one that does not is a property of the truncation.

## Operating envelope and summary reports

Stability says a component set is well behaved on its own terms. Two further scripts turn the ladder and the ready made scenarios into conclusions a reader can use, both in `models/test_validation/human_body_stability/`.

- `human_body_envelope.py run` sweeps each plausible input one at a time over its range for eight years at a seven day step in the full system, and reports for two and eight year end points the widest interval around the reference value in which no tracked marker crosses a conventional clinical cut point, and the widest interval in which no state variable rests on a bound it declares. The raw sweep is kept in `models/scenarios/medical/virtual_human_reports/data/envelope.json`.
- `human_body_report.py all` reads the scenario outputs, the per subset ladder results and the envelope, redraws the figures and rewrites every block marked with `BEGIN` and `END` comments in the report documents, so that tables never have to be copied by hand.

The reports are in `models/scenarios/medical/virtual_human_reports`, starting from `README_virtual_human.md`.
