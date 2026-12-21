# 0161 — The Virtual Human Component Library: Realism Patches, a Sex Layer, a Mortality Layer and Soft Caps

**Date**: 2026-10-23
**Status**: ✅ implemented
**Author**: shenfan19

---

## Background

ADR 0156 set up the component library in one namespace and the stability ladder, which keeps combinations numerically stable but says nothing about the magnitude of their values. Checked against 84 realism anchors taken from ranges of literature consensus, the components disagreed with the literature in several directions. At 80 the reference individual had a high diastolic pressure; testosterone and IGF1 did not change over life; resistance training did not add lean mass; extra iron loss took haemoglobin below 9 within a year; smoking lowered FEV1 sharply at once; and the same pathogen exposure gave CRP peaks ten times apart at different steps. The models also had only an adult male reference and no output of lifespan or survival, so they could not say how many years a way of living costs.

The decisions of ADR 0156 cover the namespace, hooks, stub files and the ladder, not the structural changes below, which are recorded here.

## Decision

### 1. Realism patches merged into the components

Patches P1 to P31 are merged into fifteen component files. The basis of each coefficient change is recorded patch by patch, with verified sources and sources still to be checked marked apart. The structural changes are of four kinds.

- Body composition: a change in the muscle fraction changes lean mass, exchanged with fat at equal energy, 1800 against 9400 kcal/kg, inside the energy allocation of tissues; muscle gain stops when the fat reserve is below 3 kg, and the energy conservation criterion still holds.
- Blood and iron: once stores are used up, a cumulative iron deficit is recorded and the haemoglobin target falls with it; extra iron loss scales with haemoglobin, and the deficit term is capped at 7 g/dL.
- Immunity: a pathogen exposure becomes a source term continuous within the step, taken as the exact one-step solution of a logistic equation with a source, so the CRP peak is nearly invariant to the step. This largely lifts the limitation of ADR 0156 that plans with infection use a daily step.
- Ageing and hormones: diastolic pressure rises and then falls with age, testosterone and IGF1 fall with age, the age slopes of muscle strength and bone density are steeper, and the mutual amplification of kidney function and blood pressure is weaker.

### 2. Endocrine effects of low body fat, and soft caps

Below 7 kg of fat, T3, testosterone, cortisol and haemoglobin respond to the fat shortfall; the direction has consensus and the size is a design value. The log targets of CRP and triglycerides grow with a slope below one past a threshold, the infection term excepted. Protein-deficiency oedema reads a 21-day moving average of protein intake. The soft caps compress only the tails of extreme profiles and leave the response near the reference individual unchanged.

### 3. A sex layer

A new input `sex_female` is declared in the input layer and read by the components. Reference fat, visceral fat, body weight, muscle, haemoglobin, filtration rate and maximal oxygen uptake take values by sex. Menopause is carried by two states, `meno` and `meno_late`, which act on bone density, LDL, HDL, systolic pressure, uric acid and menstrual iron loss. With `sex_female` at 0 the outputs are identical bit for bit to the male reference before the change.

### 4. A mortality layer

The ageing summary component gains four states, `smoke_hist`, `mortality_lnhr`, `annual_hazard` and `survival_prob`. The log hazard ratio of all-cause death is the sum of terms for sleep, fitness, smoking memory, systolic pressure, HbA1c, alcohol, CRP, kidney function and a saturating physical activity term. The annual hazard is a base hazard times an age exponential times the hazard ratio, times 0.67 for women, and the survival probability is the product of the annual hazards. The base hazard, the age slope, the smoking coefficient and the time constant of smoking memory are calibrated to three numbers of Jha 2013, and the physical activity and fitness terms jointly to two end points of Moore 2012, so these points are not independent checks. Cohort hazard ratios include the part mediated by blood pressure and glucose, and the layer uses both the mediators and direct terms, so the direct terms are small and the direct term of obesity is 0. The survival probability follows from lifestyle and metabolic state alone, without genetics, earlier disease or social factors, and is not an individual prediction.

### 5. The ladder script

The `DRIVERS` set of the ladder script includes `smoke_hist`, `survival_prob`, `meno` and `meno_late`, which are integrators by design and would otherwise be judged as not returning. The input battery of the ladder does not include `sex_female`; the female path is run through the same ladder from a component folder whose initial values are the female reference.

---

## Limitations

- The realism anchors are ranges of literature consensus. Falling inside a range shows a credible magnitude, not a finished calibration. The anchors serve both diagnosis and acceptance; only the six of batch 2 and a few external checks are independent.
- The mortality layer risks counting twice: the hazard ratio near a body mass index of 37 is about 25 percent high, at the upper edge of its anchor range. For obesity together with inactivity the model gives a difference in life expectancy of about 17 years against 7.2 years in Moore 2012, the only one of the 84 anchors outside its range. A sedentary obese profile enters four paths at once in a deterministic run, blood pressure, glucose tolerance, filtration rate and fitness; the coefficients are not tuned further for this point.
- Part of the patch basis is marked as still to be checked, and 16 anchors have sources still to be checked; in the regression tests these warn and do not fail.
- The reference individual is an adult; the female path has the effects of menopause, and there is no child or pregnancy.
