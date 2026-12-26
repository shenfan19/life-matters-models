# 0186 — Virtual Human Acceptance: Resting Panel, Sensitivity Matrix and Disease Panel

**Date**: 2026-12-25
**Status**: ✅ implemented (first round run; criteria in force)
**Builds on**: ADR 0156 (shared namespace and stability ladder), ADR 0161 (realism patches P1 to P31), ADR 0162 (disease component)
**Related**: ADR 0185 (virtual human plugin: one core, three shells)

---

## Background

The stability ladder of ADR 0156 verifies that any subset of the system components runs and stays finite. The realism anchors verify that a few summary readouts fall in ranges from the literature. Neither says whether the body behaves like a body: whether a resting person holds a steady state, whether changing an input moves the readouts it should move by an amount a clinician would recognise, and whether an illness moves the panel the way the clinical literature reports.

Three requirements were set for the virtual human, and the first round of acceptance was run against them. This ADR records the criteria and the conventions the round settled, so later rounds are comparable.

## Decision

**1. Three requirements, judged in order.** R1 the basic systems behave like a natural person's and obey perturbation discipline; R2 changing an input gives robust and clear change; R3 the main readouts move in medically recognisable ways under illness. R1 is judged first: a body that does not hold a resting state cannot be asked what a perturbation does to it, so a failing R1 is not followed by an R2 verdict on the same readout.

**2. Perturbation discipline is four checkable properties**, not a slogan: a fixed point (the unperturbed run does not drift), reversibility (withdrawing the perturbation returns the readout, within a stated fraction), proportionality (a double input gives a change of the same sign and a monotone, bounded ratio), and step-size invariance (1, 3 and 7 day steps agree within 2%).

**3. Four metric groups.** A/M: the 84 realism anchors already in the library. P: the resting panel, one card per readout with a reference interval and a drift bound. S: the sensitivity matrix, one card per input with the readouts it must move, a direction, and a clinically distinguishable lower bound on the change. D: the disease panel, one card per illness with the readouts it must move and the range reported for that illness.

**4. Expectations are data of the model library; the verdict is code of the engine plugin.** A card states what a readout should do and cites the source; nothing in a card decides whether a run passed. Conversely no acceptance script carries a physiological formula: the body lives only in the components.

**5. The base body is the fourteen system components.** `appetite` is an optional component and does not enter the base body; panels that include it are reported as a separate column, not as the verdict.

**6. Two readouts a check, when the point is calibration.** A dose or a coefficient judged against a single readout can be fitted to anything; one judged against two readouts that share no equation path is evidence the level is right. A dose change does not by itself clear a check whose remaining failures are structural.

**7. Written exceptions.** A check may be recorded as a written exception when the behaviour is understood, the cause is named, and the fix is listed; exceptions above 5% of the judged checks fail the requirement as a whole regardless of the individual verdicts.

**8. Energy-neutral compensation.** When an input that costs energy is varied, the comparison run compensates the intake so the energy balance is neutral, and the compensation is iterated until the moving average of the energy balance is under 5 kcal/day. Runs compensated by different formulas are not compared.

**9. Direction is checked by amplitude band, and dead readouts are checked too.** An input whose effect is correct at low amplitude and reverses at high amplitude passes both a sign check and a magnitude check, so direction is checked within bands. The converse of a dead input is a dead readout: a readout that barely moves under every input says its system is not wired in.

**10. Reversibility targets come from the literature, not from the baseline.** Where the literature reports that a quantity does not fully return — body weight after weight loss — the criterion is the reported fraction of return, not a return to the baseline. Which quantities are irreversible is a property of the mechanism, so it is written on the component variable as an `irreversible` field, not in an expectation card; the acceptance run derives the downstream names from it rather than listing them by hand.

**11. Chronic illness is reached in two stages.** First a bisection on intake to the target body composition, then a Newton iteration for the maintenance intake at that composition. A chronic state entered by a single intake step is not the state the clinical ranges describe.

## Consequences

- The first round judged all three requirements as not passing, with 4 written exceptions, about 3.2% of the judged checks. Of the four perturbation properties only step-size invariance passed (141 quantities, largest relative difference 1.49% over 1, 3 and 7 day steps).
- A first version of the criteria written from the equations alone, with no simulation run, judged behaviour that was correct as failing: reversibility went from nine of ten groups failing to one of ten once point 10 was applied. Criteria are revised by the same procedure as the components.
- Points 1, 5, 8 and 11 make rounds comparable. Before point 8 two acceptance runs of the same readout reached opposite conclusions because each compensated differently.
- Patches P32 to P35 were merged into the formal components from this round: the hydration sign in the extracellular fluid excess, a cap on the smoking energy term matching the twelve harm terms, the renal anaemia coefficient, and the centre point of the protein term in the effective GFR. The 27 scenario tests, the 84 anchors and the stability ladder at levels 1, 2, 14, 15 and 16 pass after the merge.
- The P, S and D cards are the acceptance scenarios of the virtual human pack (ADR 0185 point 5), filling the place ADR 0166 left for them.
