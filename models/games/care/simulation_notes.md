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

## Illnesses with needs, readings and a risk

`care_body` version 7 adds eight illnesses, a viral fever, asthma, high blood pressure, heart failure, a failing memory, Parkinson's disease, the time after a stroke and COVID-19, and gives diabetes and arthritis the same form. With every switch of an illness at 0, the 31 outputs of version 6 kept the same values to the last bit at each of 8064 steps, four weeks with drinks, meals, care and time in hospital drawn at random, also with the weekly states on, with low spirits, nocturia and frequent stools, and with arthritis. With diabetes on, the glucose is the same only while the risk stays below 0.5; above it the glucose of version 7 climbs.

Seven-day runs from seven in the morning at five-minute steps with the clock supplied. A need calls below a threshold between 0.4 and 0.55 by day and 0 to 0.35 at night, care comes half an hour later and sets the need to 1, and meals, other drinks and the toilet look after themselves. Six random orders of answered and missed calls were run for the column in the middle.

| Illness | Person file | Highest risk, every call answered | Highest risk, half answered | Day the risk reaches 1, no call answered |
| --- | --- | --- | --- | --- |
| Viral fever | mild | 0.11 | 0.34 to 0.45 | 3.2 |
| Viral fever | advanced | 0.20 | 0.53 to 0.68 | 2.1 |
| Diabetes | mild | 0.14 | 0.44 to 0.86 | 3.2 |
| Diabetes | advanced | 0.15 | 0.76 to 0.91 | 2.1 |
| Asthma | mild | 0.12 | 0.34 to 0.56 | 3.8 |
| Asthma | advanced | 0.13 | 0.51 to 0.98 | 2.7 |
| High blood pressure | mild | 0.25 | 0.47 to 0.75 | 3.5 |
| High blood pressure | advanced | 0.29 | 0.59 to 0.95 | 2.5 |
| Heart failure | mild | 0.22 | 0.51 to 0.74 | 3.6 |
| Heart failure | advanced | 0.49 | 0.70 to 0.93 | 3.0 |
| Failing memory | mild | 0.19 | 0.39 to 0.64 | 3.3 |
| Failing memory | advanced | 0.19 | 0.51 to 0.77 | 2.2 |
| Parkinson's disease | mild | 0.18 | 0.42 to 0.58 | 3.6 |
| Parkinson's disease | advanced | 0.23 | 0.59 to 0.81 | 2.3 |
| After a stroke | mild | 0.20 | 0.35 to 0.56 | 3.3 |
| After a stroke | advanced | 0.21 | 0.53 to 0.68 | 2.2 |
| COVID-19 | mild | 0.26 | 0.43 to 0.56 | 3.3 |
| COVID-19 | advanced | 0.55 | 0.76 to 0.96 | 2.4 |
| Arthritis | mild | 0.17 | 0.52 to 0.81 | 3.1 |
| Arthritis | advanced | 0.39 | 0.77 to 0.96 | 2.9 |

- In the fever the temperature peaks near 38.8 °C in the mild file and 39.7 °C in the advanced one, highest in the evening, and is back under 37.5 °C on the fourth and the fifth day. Care does not shorten this; with no care at all the illness lingers.
- In COVID-19 the oxygen saturation is lowest on the seventh and eighth day of the run, 94.8 percent in the mild file and 91.1 in the advanced one with every call answered.
- With no care for a week, water adds 1.7 kg in the mild file of heart failure and 3.2 kg in the advanced one.
- The risk is an index of the game. No size in this table was compared with patient data.

## Seven more illnesses and what a person can still do

`care_body` version 8 adds influenza, a broken leg in a cast, low blood sugar, insomnia, neurasthenia, migraine and low back pain, each with needs, a reading and a risk, and one output for the whole body, `able`, the share of the usual that the person can do, from 0.3 to 1. All seventeen illnesses that have a risk act on `able`, and their losses multiply. With the seven new switches at 0, the 67 outputs of version 7 kept the same values to the last bit at each of 4032 steps, two weeks with drinks, meals, care and time in hospital drawn at random. This was run twice for each of 35 cases, among them every person file of version 7, the weekly states, nocturia and frequent stools, and several illnesses together.

Seven-day runs set up as in the section above. The last column is the lowest `able` with every call answered.

| Illness | Person file | Highest risk, every call answered | Highest risk, half answered | Day the risk reaches 1, no call answered | Calls a day, every call answered | Lowest `able` |
| --- | --- | --- | --- | --- | --- | --- |
| Influenza | mild | 0.16 | 0.38 to 0.50 | 2.8 | 4.3 | 0.49 |
| Influenza | advanced | 0.20 | 0.57 to 0.76 | 2.1 | 5.7 | 0.40 |
| Broken leg | mild | 0.17 | 0.33 to 0.51 | 3.5 | 3.7 | 0.56 |
| Broken leg | advanced | 0.19 | 0.42 to 0.65 | 2.3 | 4.0 | 0.45 |
| Low blood sugar | mild | 0.15 | 0.25 to 0.40 | 3.8 | 1.9 | 0.70 |
| Low blood sugar | advanced | 0.14 | 0.37 to 0.61 | 2.8 | 2.7 | 0.50 |
| Insomnia | mild | 0.13 | 0.37 to 0.58 | 3.8 | 2.6 | 0.89 |
| Insomnia | advanced | 0.20 | 0.63 to 0.81 | 2.6 | 2.7 | 0.78 |
| Neurasthenia | mild | 0.18 | 0.50 to 0.68 | 3.6 | 2.9 | 0.80 |
| Neurasthenia | advanced | 0.21 | 0.67 to 0.88 | 2.3 | 3.0 | 0.69 |
| Migraine | mild | 0.14 | 0.23 to 0.48 | not reached, highest 0.85 | 1.4 | 0.44 |
| Migraine | advanced | 0.26 | 0.58 to 0.73 | 2.1 | 2.1 | 0.30 |
| Low back pain | mild | 0.14 | 0.56 to 0.71 | 3.7 | 3.0 | 0.70 |
| Low back pain | advanced | 0.15 | 0.68 to 0.89 | 2.6 | 3.1 | 0.62 |

The lowest `able` of the ten illnesses of version 7, every call answered:

| Illness | mild | advanced |
| --- | --- | --- |
| Viral fever | 0.54 | 0.50 |
| Diabetes | 1.00 | 0.98 |
| Asthma | 0.82 | 0.72 |
| High blood pressure | 1.00 | 0.97 |
| Heart failure | 0.70 | 0.65 |
| Failing memory | 0.72 | 0.52 |
| Parkinson's disease | 0.54 | 0.36 |
| After a stroke | 0.64 | 0.38 |
| COVID-19 | 0.64 | 0.61 |
| Arthritis | 0.72 | 0.55 |

- In influenza the temperature peaks at 39.1 °C in the mild file and 39.8 °C in the advanced one and is back under 37.5 °C at the end of the third and the fourth day. The weakness lasts longer: at the end of the week it is still at 0.37 of its start in the mild file.
- With a broken leg the pain falls from 3.9 of 10 on the first day to 1.3 on the seventh in the mild file, and from 7.1 to 2.6 in the advanced one.
- With low blood sugar the glucose stays between 62 and 92 mg/dL in the mild file and between 48 and 92 in the advanced one; with no call answered it falls to 43 and 42.
- In insomnia the night grows from 5.5 to 6.3 hours in the mild file and from 4.0 to 4.9 in the advanced one; with no call answered it falls to 3.0 in both.
- In neurasthenia the energy stays between 58 and 79 percent in the mild file and between 44 and 63 in the advanced one; with no call answered it falls to 30 and 18.
- In migraine there are two attacks in the week. With every call answered they last about 15 hours in the mild file and 26 to 28 in the advanced one; with none answered, 23 to 25 and 50 to 66. The mild file has an attack about every five to six days, more often than most people with migraine have one.
- Low back pain stays between 1.5 and 5.1 of 10 in the mild file and between 2.0 and 6.3 in the advanced one.
- Every pair with at least one new illness, fifteen sets of three, all seven new ones and all seventeen were run for a week in both person files with every call, half and none answered, 648 runs. Every state stayed finite and within its bounds. Fever, influenza and COVID-19 share one body temperature, which did not pass 40.0 °C.
- The sizes of the losses in `able` and the rates of the needs and of the risks have no source; `metadata.todo` in each file lists them.

## An infant in the first weeks

`care_infant` version 1 is a model of its own beside `care_body`: stomach and hunger, the nappy, tiredness, settling and the depth of sleep. The model has no chance in it. The game reads three needs that run from 0, nothing due, to 1, long overdue, the opposite of the levels of `care_body`.

Seven-day runs from eight in the morning at five-minute steps with the clock supplied. One person answers five minutes after a call, feeds for half an hour, changes a nappy in ten minutes, does both together when `need_change` is at least 0.3 at the end of a feed, and holds and soothes the infant until `sleep_depth` is at least 0.55. Calls come at 0.5 for `need_feed` and `need_change` and at 0.6 for `need_settle`. A round is one time awake in which something was done. Settling is counted from picking the infant up to laying it down asleep.

| Person file | Feeds a day | Changes a day | Settlings a day | Minutes of a settling, mean (longest) | Hours of sleep a day | Median sleep, h | Longest sleep, h | Wakings between 22 and 7 | Rounds a day | Hours of crying a day | Highest risk |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| infant_newborn | 7.4 | 7.3 | 7.3 | 31 (55) | 14.5 | 2.0 | 2.8 | 2.3 | 7.4 | 3.2 | 0.05 |
| infant_newborn_hard | 7.6 | 7.6 | 6.4 | 45 (90) | 13.6 | 1.9 | 3.4 | 2.1 | 7.1 | 4.4 | 0.06 |
| infant_two_months | 6.6 | 6.4 | 6.4 | 27 (35) | 14.1 | 1.9 | 3.8 | 1.4 | 6.6 | 2.0 | 0.04 |

The median leaves out sleeps under half an hour. Crying counts the steps with `crying` above 0.2.

With half the calls missed, each missed call coming back after two hours, in 20 random orders, and with no call answered:

| Person file | Feeds a day, half | Hours of sleep a day, half | Highest risk, half | Risk reaches 1, half | Hours of sleep a day, none | Day the risk reaches 1, none |
| --- | --- | --- | --- | --- | --- | --- |
| infant_newborn | 4.1 to 5.6 | 8.1 to 10.4 | 0.21 to 0.60 | 0 of 20 | 1.4 | 1.9 |
| infant_newborn_hard | 4.4 to 6.3 | 8.1 to 9.9 | 0.18 to 0.49 | 0 of 20 | 1.4 | 1.9 |
| infant_two_months | 3.6 to 5.9 | 9.0 to 10.9 | 0.22 to 0.60 | 0 of 20 | 1.3 | 1.9 |

- Laid down as soon as it sleeps, before the sleep has deepened, `infant_newborn` wakes again and takes 25 settlings a day and 6.4 hours of sleep.
- With calls answered after 15, 30 and 60 minutes, `infant_newborn` sleeps 13.5, 12.2 and 11.0 hours a day, and the risk stays at 0.13 or below.
- A feed of 0.7 or of 0.5 brings the next call after 1.3 and 0.9 hours in an infant awake by day, a full one after 2.0. In sleep a full feed holds longer, because hunger shows less and wakes the infant later.
- Eight parameters may be shifted by up to 15 percent for one infant or one week: `hunger_k`, `wet_k`, `stool_size`, `tired_k`, `sleep_tau_h`, `settle_h`, `fuss` and `deep_tau_h`. All 256 corners of that range were run for a week in each person file. Every state stayed finite and within its bounds, and with every call answered the ranges were:

| Person file | Feeds a day | Changes a day | Minutes of a settling, mean | Hours of sleep a day | Rounds a day | Highest risk |
| --- | --- | --- | --- | --- | --- | --- |
| infant_newborn | 6.6 to 8.1 | 6.4 to 8.1 | 28 to 46 | 12.2 to 16.1 | 6.6 to 8.0 | 0.07 |
| infant_newborn_hard | 6.7 to 8.7 | 5.9 to 8.6 | 30 to 58 | 10.8 to 15.6 | 6.4 to 8.9 | 0.10 |
| infant_two_months | 5.9 to 7.3 | 4.9 to 7.1 | 26 to 35 | 12.0 to 15.6 | 5.9 to 7.3 | 0.08 |

- A run continued from a snapshot gave the same outputs to the last bit over 500 steps.
- Beside the literature: a review of diaries gives 14.6 hours of sleep a day at 0 to 2 months, with a range of 9.3 to 20.0, and 1.7 wakings a night, with a range of 0 to 3.4 ([Galland 2012](https://pubmed.ncbi.nlm.nih.gov/21784676/)). Fussing and crying take about two hours a day in the first six weeks ([Wolke 2017](https://pubmed.ncbi.nlm.nih.gov/28385295/)); the two newborn files are above that. The guidance names 8 to 12 feeds a day for a breastfed newborn ([AAP](https://www.healthychildren.org/English/ages-stages/baby/breastfeeding/Pages/how-to-tell-if-baby-is-getting-enough-milk.aspx)) and 10 to 12 changes in the beginning, later 6 to 8 ([NHS](https://www.nhs.uk/best-start-in-life/baby/baby-basics/caring-for-your-baby/changing-a-nappy/)); the runs are below both for a newborn.
- Most sizes are hand-picked, and `metadata.todo` in each file lists them. The risk is an index of the game.

## A carer: fatigue through a week

`care_carer` was version 2 for the runs in this section; the equations behind them are unchanged in version 3. It is a model of its own for the person who looks after the others: alertness after the three-process model, sleep debt and strain by age, joined into one fatigue from 0, rested and alert, to 1, fighting sleep. Meals are left out: ordinary meals are taken to cover the energy of daily life within a week, which for old age is an assumption without a source. The model has no chance in it.

Seven-day runs from seven in the morning at five-minute steps, in bed from 23 to 7. The load is written from outside, in multiples of rest. "Light" is 2 MET with six hours at 3 MET. Resting is written as 1.1 MET with dozing at 0.4. "Up twice a night" is an hour from one and an hour from four. Fatigue is read just after waking and just before bed.

| Age | Day | Morning, day 2 | Evening, day 2 | Morning, day 7 | Evening, day 7 | First day at 1 | Sleep debt at the end |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 24 | light, no rest | 0.24 | 0.54 | 0.25 | 0.54 | never | 0.03 |
| 24 | 3 MET, no rest | 0.25 | 0.56 | 0.25 | 0.56 | never | 0.03 |
| 24 | 3 MET, four hours of rest | 0.21 | 0.38 | 0.21 | 0.38 | never | -0.09 |
| 24 | mixed, up twice a night | 0.45 | 0.65 | 0.66 | 0.76 | never | 0.23 |
| 24 | 2.6 MET, three hours of rest, up twice a night | 0.38 | 0.51 | 0.52 | 0.59 | never | 0.14 |
| 56 | light, no rest | 0.25 | 0.56 | 0.25 | 0.56 | never | 0.03 |
| 56 | 3 MET, no rest | 0.25 | 0.56 | 0.25 | 0.56 | never | 0.03 |
| 56 | 3 MET, four hours of rest | 0.21 | 0.43 | 0.21 | 0.42 | never | -0.09 |
| 56 | mixed, up twice a night | 0.46 | 0.66 | 0.66 | 0.76 | never | 0.23 |
| 56 | 2.6 MET, three hours of rest, up twice a night | 0.38 | 0.54 | 0.52 | 0.62 | never | 0.14 |
| 76 | light, no rest | 0.25 | 0.56 | 0.25 | 0.56 | never | 0.03 |
| 76 | 3 MET, no rest | 0.25 | 0.56 | 0.25 | 0.56 | never | 0.03 |
| 76 | 3 MET, four hours of rest | 0.22 | 0.43 | 0.22 | 0.43 | never | -0.09 |
| 76 | mixed, up twice a night | 0.47 | 0.66 | 0.67 | 0.76 | never | 0.23 |
| 76 | 2.6 MET, three hours of rest, up twice a night | 0.40 | 0.54 | 0.54 | 0.62 | never | 0.14 |

The part taken by sleep debt was set against the experiment of Van Dongen 2003, where fourteen nights of six and of four hours in bed gave as many lapses as one and two nights without sleep. Attention is the mean from 9:30 to 23:30 at age 28, without the sleep a carer loses.

| `al_night_lost` | 14 nights of 8 h | 14 nights of 6 h | One night without | 14 nights of 4 h | Two nights without |
| --- | --- | --- | --- | --- | --- |
| 0 | 12.0 | 10.5 | 7.3 | 7.7 | 5.2 |
| 2.9, used | 12.0 | 7.7 | 6.3 | 2.3 | 3.1 |

- Without the debt the three-process model makes weeks of short nights too light. With the value used, six hours still come out lighter than the experiment and four hours heavier.
- Fatigue swings with the time of day: about 0.24 at seven, lowest in the afternoon, highest just before bed. After a night awake it is highest in the early morning. The time of day belongs in it: in 136 pilots and cabin crew the best prediction of sleepiness came from sleep and waking together with the time of day.
- Sleep debt acts on attention only. Added to fatigue as well, seven nights of four hours brought everybody to 1 within three days, while people in the experiment only felt slightly sleepy.
- Checks against experiments, as the mean from 9:30 to 23:30 at age 28. Alertness is 12.0 after two weeks of eight hours, 7.7 after two weeks of four hours and 7.3 after one night awake; one night of nine hours then brings back 10.8 and two 12.0. The sleep of new parents in Insana 2013, 6.9 hours for mothers and 6.1 for fathers with their wakings, does not bring fatigue to 1 in 28 days (alertness 9.0 and 8.5).
- Age counts for little here, because the strength nurses and aides lost over long shifts is small beside the loss of alertness. The work itself falls harder on the old through `strain`, which reaches 1 earlier.
- What is still hand-picked is listed in `metadata.todo`. The fatigue is an index of the game.

## A carer: getting going, and taking on housework

`care_carer` version 3 adds `carer_start` and `carer_chores`, and an optimization block that picks one person for a job. The equations of fatigue are those of version 2.

Pace x hours into a task is 1 - `groggy` * exp(-x / `groggy_h`) - focus * `warm_drop` * exp(-x / `warm_h`). Somebody woken from settled sleep has 65 percent of full pace, before any slow start of the task itself. The wake-up loss alone leaves 79 percent after 20 minutes and 92 percent after an hour. The experiment quoted in `wertz_2006` had 83 to 86 percent from 21 to 61 minutes on, so the curve recovers more slowly at first and faster later.

Hours a 20-minute job of 1.8 MET waits before a person passes one half, for a woman of 33 and a couple around 60 in the middle of the afternoon, all rested as usual, `chore_mood` 1, looked at every quarter of an hour:

| Housework done in the last day | The one responsible | Others who usually do it | Others |
| --- | --- | --- | --- |
| 0 h | 0 | 0.25 | 1.25 |
| 1 h | 0 | 0.5 | 1.5 |
| 2 h | 0 | 0.75 | 2 |
| 4 h | 0.5 | 1.5 | 3 |

The one responsible, kept awake at 2.5 MET from that afternoon on, with the clock held at four in the morning, waits a quarter of an hour after 8 hours, 1 hour after 16, 2 after 24 and 3.25 after 32.

- The order is as intended: the one responsible, then the usual helper, then anybody, and later the more somebody has done or the more tired they are.
- A tired person leaves a job for a while even when responsible for it. Rested, the one responsible begins at once.
- `bar_other` and `wait_unit_h` were set so that a rested person at home takes a job left by the one responsible within half an hour to four hours.
- The threshold is fixed in the step in which the job would be taken on, so one step gives the same choice as the whole day of the optimization block.
- `bar_main`, `bar_other`, `habit_ease`, `done_k`, `wait_unit_h`, `warm_most` and `warm_tau` are hand-picked.

## A carer: strength after an operation

`care_carer` version 4 added `carer_mend`; version 5 changed its sizes. In somebody without an operation `strength` stays at 1.

Strength is 1 - `mend_first` * exp(-days / `mend_tau_d`):

| Days | Caesarean section, 0.7 and 10 days | Operation of the belly, 0.8 and 15 days |
| --- | --- | --- |
| 3 | 0.48 | 0.35 |
| 7 | 0.65 | 0.50 |
| 14 | 0.83 | 0.69 |
| 28 | 0.96 | 0.88 |

- Steps after operations of the belly were 19 percent of those before on the seventh day, and at four weeks 64 percent after open and 88 percent after small openings. The curve lies above the first two figures and at the third. Steps are not strength.
- Work with the hands takes longer by the share of strength missing (`weak_slower`), three tenths for an arm in a sling. This is hand-picked.
- `mend_first` is chosen per person. The time constant for a caesarean section was set from the median recovery, so the table is not a test of it.

## A carer: food and energy

Version 5 adds `carer_food` and the output `energy`, 1 less fatigue and less `food_short`. Fatigue itself is as in version 3. `chore_tired` counts the shortage of food too, so a hungry person leaves housework for longer.

Steps of five minutes in the game, somebody at home with little to do, `energy` with `food_short` in brackets; the meals of the first morning were already eaten:

| | Evening 1 | Evening 2 | Evening 3, at 18 | Evening 5, at 22 |
| --- | --- | --- | --- | --- |
| Hot meals | 0.59 (0) | 0.58 (0) | 0.84 (0) | 0.58 (0) |
| Cold scraps only, a ninth of a day each | 0.59 (0) | 0.49 (0.09) | 0.61 (0.23) | 0.02 (0.57) |
| Nothing at all | 0.57 (0.02) | 0.32 (0.27) | 0.30 (0.54) | gave out on evening 3 |

- One breakfast left out takes 4.8 percent before lunch, against the 4.5 percent in the evening it was set from.
- The steeper part of the curve was set for the game and is not supported by a study. Fasts of seven and ten days under supervision kept strength and lowered endurance.

## Reading the glucose results

The ADA's general target for many nonpregnant adults is a peak post-meal glucose below 180 mg/dL when measured 1–2 hours after a meal begins. This model sends meal carbohydrate directly into its single glucose compartment and has no absorption delay, so its immediate simulated peaks are not measurements at that clinical time point. The comparison is a rough scale check only; it does not validate the model clinically. See [ADA Standards of Care in Diabetes—2026, Glycemic Goals](https://diabetesjournals.org/care/article/49/Supplement_1/S132/163927/6-Glycemic-Goals-Hypoglycemia-and-Hyperglycemic).

The equations and condition rates remain hand-chosen and uncalibrated against patient data. These runs check ordering, bounds, time-course shape, and whether the sample care inputs avoid immediate saturation; they do not establish medical accuracy.

## A carer: when somebody is sleepy enough for bed or a nap

`care_carer` version 6 adds `carer_bed`, which reads alertness and changes nothing else. Runs of six days with one person, sitting work by day, in bed from 22.6 to 6.7 at 35 years and from 21.6 to 6 at 67, unless the row says otherwise. Shown is the day after the last night.

| Nights, age 35 | Minutes to fall asleep at 9, 13, 15, 20 h | Would nap between | Ready for bed from |
| --- | --- | --- | --- |
| As usual | 13, 18, 20, 12 | never | not before 22.6 |
| One night of 5 h | 8, 11, 13, 8 | 8.1 and 9.5 | 22.2 |
| One night of 4 h | 6, 9, 10, 7 | 8.1 and 11.7 | 21.6 |
| One night broken twice for half an hour | 10, 14, 15, 9 | never | not before 22.6 |
| Every night 6 h | 7, 11, 12, 8 | 8.1 and 10.2 | 22.1 |
| Every night 5 h | 5, 7, 8, 6 | 8.1 and 14.2 | 20.7 |
| Every night broken three times for 40 minutes | 3, 6, 7, 5 | all day to 17 | 19.7 |

- The order is as intended: one short night moves bedtime by up to an hour, several in a row make a nap in the afternoon possible.
- At 67 the same short nights give the same order; one night of 5 h leaves bedtime unchanged, because it is earlier anyway.
- After ordinary nights the time to fall asleep lies between 12 and 20 minutes; the mean of healthy adults over the naps of a sleep laboratory was 11.7 minutes in a review of 110 groups, so the model is on the alert side.
- Neither the bedtimes nor the naps were compared with those of carers. The two levels of alertness come from aircrew.
- `wake_ready` never came before 6.7 in these runs. In the game it only ends a longer sleep at the weekend early.

## A carer: sleep still lacking by day

`care_carer` version 7 adds `carer_owed`, which counts the hours asleep since 18:00 the evening before and gives what is missing from the nightly need until the next 18:00. It changes nothing else. The files `carer_small`, `carer_child` and `carer_teen` set the need to 11.5, 10 and 9 hours.

- It was run only inside the game, over weeks of the story chapters. Somebody awake until two in the morning on one night lacked between two and four hours the next day, and a nap took its own length off the count.
- The model of fatigue was fitted to adults. For children only the need for sleep differs; the energy it gives them was not compared with measurements.

## Mood: empty hours, time alone and late work

`care_mind` version 1 gives the mood of one person from boredom, loneliness and the pressure of late work, with hunger, illness, trouble at home and tiredness besides. Seven days at five-minute steps, started at seven in the morning, with the same days written to people of different ages. Mood is on a scale of 0 to 100, read at 9:00, 15:00 and 20:00.

| Day | Who | Mood |
|---|---|---|
| Out to work, home to somebody | young adult | 69 to 74 |
| The same with a day of work late | young adult | down to about 45 to 48 |
| School, then somebody to play with | child | 72 to 76 |
| At home with little to do and little company | child | down to 46 to 53 |
| The same | midlife | 54 to 58 |
| At home with somebody to talk to | old | 73 to 77 |
| At home alone all day | old | down to 36 to 38 |

- The directions follow studies of daily life: boredom more common in younger adults (Chin 2017), loneliness higher in young and old adults than in midlife (Graham 2024), old people less lonely in the hours after contact with family or a pleasant contact (PMC8679657), unfinished tasks followed by rumination (PubMed 27101340). The search summaries of these were read, not the full papers.
- That children bear an empty hour worse than adults was set by the author of the game. No study was found that compares them directly.
- Hours and weights are hand-picked. None was fitted to data.

`care_mind` version 2 adds `at_work`, 1 while somebody is at paid work. Mood then settles 7.5 percent lower, the middle of the 7 to 8 percent found for paid work against not working, with the person, the company and the hour held equal (Bryson and MacKerron 2017, read as abstract).

- Over weeks of the story chapters, adults who go out to work had an average mood about 2 to 3 percent lower than with the share at 0. Nobody else changed.
- The study compares moments and asked about paid work only. Mood here follows over `mood_h`, so the full share is reached only after many hours.
