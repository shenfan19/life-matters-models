# Care health-channel simulation notes

These seven-day, five-minute runs are synthetic checks of the Care for You model, using the `lm-sim` runtime (contract 2). The schedules exercise the model's own inputs; they are not treatment instructions or clinical forecasts. The game supplies the current clock each step. The fixed-noon schedules in the component scenarios are sufficient for the basic channel comparisons, while the diagnostic runs below supplied the changing clock to exercise time-of-day effects.

## Changes checked

- The ordinary-day plan now gives six small drink inputs across the day. With the prior four-input schedule, an otherwise healthy adult's thirst level approached zero over a week. With six, the seven-day thirst level stayed between 0.54 and 0.99, with a mean of 0.80.
- `dm_k_carb` is now 1.0 mg/dL per gram reaching the blood, down from 2.0. In the regular-care runs, the seven-day glucose peaks were 171 mg/dL for mild diabetes, 187 for moderate, 208 for advanced, and 192 for the paternal-grandfather profile. Their mean glucose values were 126, 143, 167, and 149 mg/dL, respectively.
- The regular-care disease scenarios test the game's action magnitudes: two joint-care opportunities and two low-spirits care opportunities per day. Arthritis ended at pain 0.10 (mean 0.32); without care, pain reached 1.00 and the joint-need level ended at 0.00. Low spirits ended at 0.05 with care (mean low-spirits need level 0.91); without company, low spirits reached 1.00 and that need level ended at 0.00.
- The grandfather profile started at 150 mg/dL with sensitivity 0.4. With the modeled daily medicine and glucose-check inputs, the three-day average ended near 150; without them, it ended at 173 and the peak reached 220. In the missed-care run the glucose-check need reached its lower bound, as intended for a neglected daily check.
- The healthy adult's sleep debt stayed at zero in the ordinary-day run. With arthritis care it remained low (maximum 0.02 in the clock-driven run); without arthritis care it rose, consistent with the pain-to-sleep coupling.
- Two added household-care channels model nocturia and frequent-stool urgency as bounded pressure indices. These indices are not urine volume, stool count, or diagnoses; the game still presents one shared toilet need and one shared relief action.
- In seven-day, five-minute checks with the game's LMCore runtime, the nocturia plan with four daytime bathroom visits and two assisted night visits had mean urine pressure 0.22 (maximum 0.86), and the shared toilet need averaged 0.78. With the same sleep and drink schedule but no visits, urine pressure averaged 0.99 and the toilet need ended at 0.00. The supported grandfather profile showed the same toilet trajectory while its diabetes inputs continued to run.
- In the frequent-stool plan, three bathroom visits per day kept stool pressure at mean 0.27 (maximum 0.81), ending at 0.27; missed visits drove it to mean 0.96 and the upper bound. The regular plan adds post-meal urgency and the time-awake buildup, so it produces repeated daytime toilet needs without forcing the index to stay saturated when help is available.
- As a loose scale check only, the Australian Government describes usual bowel frequency as ranging from three times a week to three times a day, while healthdirect defines nocturia as waking more than once at night to urinate. The model schedules three stool-related visits daily and two nocturnal visits in its supported nocturia scenario; these are gameplay scenarios, not clinical calibration. [Australian Government bladder and bowel health](https://www.health.gov.au/topics/bladder-and-bowel/about-bladder-and-bowel-health/what-is-bladder-and-bowel-health?language=en), [healthdirect nocturia](https://www.healthdirect.gov.au/symptoms/frequent-urination).

## States over days and weeks

`care_body` version 6 adds two switches, `has_week_body` and `has_week_sleep`, both 0 by default. With both at 0, all 18 plans of the version 5 library that produce output gave the same values at every step for the outputs they share.

Four-week runs at five-minute steps, values at the end of day 28:

| Plan of `week_elder` | Serum osmolality, mOsm/kg | Night wakings, total | Urine losses, total | Bowel movements a week | Leg strength |
| --- | --- | --- | --- | --- | --- |
| good_care | 290 | 47 | 0 | 6.3 | 0.99 |
| late_drinks | 288 | 82 | 0 | 6.3 | 0.99 |
| low_drinks | 312 | 27 | 0 | 5.0 | 0.99 |
| no_night_help | 290 | 54 | 29 | 6.3 | 0.99 |
| no_walking | 290 | 54 | 0 | 3.8 | 0.74 |
| low_and_still | 312 | 31 | 0 | 3.1 | 0.74 |

| Plan of `week_carer` | Sleep debt |
| --- | --- |
| whole_nights | 0.04 |
| woken_twice | 0.29 |
| woken_then_whole | 0.07 |
| woken_then_long | -0.11 |
| weekend_catch_up | 0.18 |
| six_hours | 0.29 |
| four_hours | 0.54 |

These runs show direction and order only. The figures cited in the component files have not had a second check, and several parameters have no source yet; both are listed under `metadata.todo` in each file.

## Reading the glucose results

The ADA's general target for many nonpregnant adults is a peak post-meal glucose below 180 mg/dL when measured 1–2 hours after a meal begins. This model sends meal carbohydrate directly into its single glucose compartment and has no absorption delay, so its immediate simulated peaks are not measurements at that clinical time point. The comparison is a rough scale check only; it does not validate the model clinically. See [ADA Standards of Care in Diabetes—2026, Glycemic Goals](https://diabetesjournals.org/care/article/49/Supplement_1/S132/163927/6-Glycemic-Goals-Hypoglycemia-and-Hyperglycemic).

The equations and condition rates remain hand-chosen and uncalibrated against patient data. These runs check ordering, bounds, time-course shape, and whether the sample care inputs avoid immediate saturation; they do not establish medical accuracy.
