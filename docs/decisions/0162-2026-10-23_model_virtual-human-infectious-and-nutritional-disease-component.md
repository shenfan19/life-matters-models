# 0162 — The Virtual Human Component Library: An Optional Component of Infectious and Nutritional Disease, and Inputs of the Environment of an Era

**Date**: 2026-10-23
**Status**: ✅ implemented
**Author**: shenfan19

---

## Background

The virtual human had a single overall infection burden, and its disease environment was fixed at the present. Put the same body into medieval Europe or the Three Kingdoms period and drinking water, crowding, mosquito vectors, the kinds of vegetables, fruit and grain, and the level of medicine all differ. Lifespan and strength are then set by gut infections, tuberculosis, malaria, parasites, infected wounds and epidemics, and by scurvy, iodine deficiency and beriberi. The existing components could not express these differences and had no dimension for the level of medicine.

## Decision

### 1. A new optional component, attached through hooks like the appetite component

`infectious_nutritional_disease_2026.yaml` holds six burden indices and three nutrient pools with their deficiency indices, and comes after the appetite component in `ORDER`. The other systems receive its effects through reserved hooks, states of their own files that default to 0 and are updated only when this component is imported.

| Hook | File | Effect |
|---|---|---|
| `disease_malab` | Digestion and gut | Added to the input malabsorption to give the effective malabsorption `malab_eff` |
| `disease_energy_kcal` | Body composition and energy | Added to energy expenditure |
| `disease_blood_loss_mg` | Blood and iron | Added to extra iron loss |
| `disease_fatigue` | Nervous system, sleep and stress | Added to the target of the fatigue index |
| `disease_pathogen` | Immunity and inflammation | Added to the input pathogen exposure to give the effective dose `pathogen_dose` |
| `disease_hypothyroid` | Neuroendocrine axes | Added to the input degree of hypothyroidism |
| `disease_hazard` | Ageing and health summary | Added to the annual hazard of death |

Without this component the hooks are 0 and the outputs of the other systems are those before the hooks were added; the realism anchor regression tests and the 27 scenario regression tests give unchanged results.

### 2. Nine inputs of the environment, with no exposure at the modern reference

New inputs `water_safety`, `crowding`, `vector_exposure`, `injury_exposure`, `epidemic_pressure`, `vitamin_c_mg`, `iodine_ug`, `thiamine_mg` and `medical_era`. A `medical_era` of 1 is modern medicine; the net growth rate of infection in the immune module gains 0.10 times one minus `medical_era`, and the clearance rate of each disease rises with it.

### 3. Burden indices as a linear balance of inflow and clearance, taken as the exact one-step solution

Each burden index x follows dx/dt = a(1 − x) − kx, with a the inflow rate and k the clearance rate. It is computed as the steady state a/(a + k) plus the deviation times exp(−(a + k) × step), monotone and stable at any step. The inflow is set by the inputs of the environment and the clearance by immune capacity and the level of medicine. A nutrient pool relaxes towards a target converted from intake, and its deficiency index rises linearly once the pool falls below a threshold.

### 4. Burdens are expected values, and the hazard is an average rate

An index is the expected burden of a typical individual in that environment; individual onset, epidemic waves and seasons are not simulated. The added hazard of death goes into the annual hazard and, except for nutritional deficiency, falls as the level of medicine rises.

### 5. A scenario of eras

`virtual_human_historical_weekly_2026.yaml` holds 12 plans: the modern reference, medieval European peasants and townspeople, northern and southern China in the Three Kingdoms period, war wounds, a plague year, famine under siege, sailors' scurvy, inland iodine deficiency and polished-rice beriberi, with an ancient environment under modern medicine as a comparison.

---

## Limitations

- The coefficients are set values. The ten-year survival probability of an ancient adult is about 0.8, of the order of an all-cause annual death rate of two to three percent for ancient adults; the relative sizes of the diseases are not calibrated one by one.
- There is no acquired immunity, so the immunity of populations in endemic areas is underestimated.
- With very low intake over a long time and very poor water, the bistability of the existing infection model holds an individual in a self-sustaining state of low immunity and high infection.
- Leprosy, syphilis, rickets, dental caries, chronic strain and lead exposure are not included.
