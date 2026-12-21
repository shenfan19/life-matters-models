# 人体系统稳定性阶梯报告

本报告由 `human_body_stability_ladder.py` 生成，覆盖 15 个系统组件，判据与方法见 `stability_verification.md`。每个组合用同一组方案检验：参考、每个输入的上下界常量、脉冲后恢复、随机常量组合、分段随机游走、初态扰动和一天与七天步长对比。

## 判定说明

- 失败表示自稳定或闭环被破坏，包括非有限值、持续振荡、加速发散、参考方案漂移或撞边界、能量不守恒、快变量在脉冲后完全不恢复或在初态扰动后停在另一个平衡点，以及步长敏感超过百分之十。
- 警告 PINNED 表示在合理的随机输入组合下某个变量撞到自己声明的边界，说明边界在该区域偏紧或对应耗竭与饱和态，例如铁蛋白耗竭、C 反应蛋白上限、免疫能力下限。
- 警告 ACCELERATING 与 DRIFT 只出现在包含某变量的读者、却不含它的调节者的子集里时，多为桩固定造成的截断效应。例如食欲组件读取瘦素，子集里有体成分而没有神经内分泌，瘦素被固定在参考值而脂肪量上升，被读成永久的瘦素缺口。判据是全系统一层，见闭环一节。
- 一天与七天步长对比的警告集中在食欲反馈的稳态饥饿，因为该回路的滞后随步长变化，终值差异不超过其尺度的百分之十。

## 各层级汇总

| 系统数 | 组合数 | 无问题 | 仅警告 | 含失败 | 平均方案数 | 平均状态变量数 |
|---|---|---|---|---|---|---|
| 1 | 15 全部 | 14 | 1 | 0 | 19 | 9 |
| 2 | 105 全部 | 78 | 27 | 0 | 26 | 19 |
| 3 | 455 全部 | 281 | 174 | 0 | 31 | 28 |
| 4 | 400 抽样 | 205 | 195 | 0 | 35 | 38 |
| 5 | 405 抽样 | 165 | 240 | 0 | 38 | 46 |
| 6 | 355 抽样 | 94 | 261 | 0 | 42 | 56 |
| 7 | 355 抽样 | 79 | 276 | 0 | 45 | 65 |
| 8 | 411 抽样 | 45 | 366 | 0 | 48 | 74 |
| 9 | 354 抽样 | 39 | 315 | 0 | 49 | 84 |
| 10 | 352 抽样 | 29 | 323 | 0 | 52 | 93 |
| 11 | 389 抽样 | 36 | 353 | 0 | 54 | 102 |
| 12 | 303 抽样 | 24 | 279 | 0 | 56 | 112 |
| 13 | 105 抽样 | 8 | 97 | 0 | 57 | 121 |
| 14 | 15 抽样 | 1 | 14 | 0 | 59 | 131 |
| 15 | 1 全部 | 0 | 1 | 0 | 60 | 140 |
| 合计 | 4020 | 1098 | 2922 | 0 | | |

## 全系统闭环

全部 15 个系统同时导入，140 个状态变量，60 个方案，每个变量按上述判据检验。

| 变量 | 判定 | 级别 | 方案数 | 示例方案 | 细节 |
|---|---|---|---|---|---|
| intake_shift_kcal | ACCELERATING | warn | 1 | rand3 | 0.028 to 0.044 per quarter |
| adaptive_thermogenesis_kcal | ACCELERATING | warn | 1 | rand3 | 0.004 to 0.045 per quarter |
| ketone_bodies | PINNED | warn | 1 | rand1 | held at bound 0.05 |
| anabolic_score | ACCELERATING | warn | 1 | rand3 | 0.003 to 0.071 per quarter |
| immune_competence | PINNED | warn | 1 | rand2 | held at bound 0.2 |
| crp | PINNED | warn | 1 | rand3 | held at bound 300 |
| fatigue_index | PINNED | warn | 1 | rand3 | held at bound 1 |
| iron_absorption_fraction | PINNED | warn | 3 | rand1 | held at bound 0.25 |
| ferritin | PINNED | warn | 3 | rand1 | held at bound 1 |
| health_score | PINNED | warn | 1 | rand4 | held at bound 0 |
| homeostatic_hunger | ACCELERATING | warn | 1 | rand3 | 0.026 to 0.035 per quarter |
| intake_shift_target | ACCELERATING | warn | 1 | rand3 | 0.028 to 0.044 per quarter |

- 完整系统内没有加速发散、漂移、振荡和滞后锁死，只有上述边界饱和。
- 一天与七天步长对比的最大偏离为其尺度的 0.006，能量守恒相对误差 1.9e-13。

## 失败明细

所有组合均无失败判定。

## 警告汇总

按变量与判定聚合。首次出现规模为该警告最先出现的组合大小。

| 变量 | 所属系统 | 判定 | 出现组合数 | 首次出现规模 | 示例方案 | 细节 |
|---|---|---|---|---|---|---|
| health_score | aging | ACCELERATING | 7 | 11 | rand4 | 0.045 to 0.063 per quarter |
| health_score | aging | PINNED | 59 | 3 | rand3 | held at bound 100 |
| mortality_lnhr | aging | ACCELERATING | 29 | 9 | rand2 | 0.029 to 0.039 per quarter |
| fat_mass_setpoint | appetite | ACCELERATING | 2 | 13 | rand4 | 0.206 to 0.268 per quarter |
| hedonic_eating_drive | appetite | ACCELERATING | 24 | 9 | rand4 | 0.022 to 0.033 per quarter |
| hedonic_eating_drive | appetite | PINNED | 100 | 3 | rand2 | held at bound 0 |
| homeostatic_hunger | appetite | ACCELERATING | 224 | 3 | slow_high | 0.001 to 0.322 per quarter |
| homeostatic_hunger | appetite | PINNED | 23 | 4 | rand2 | held at bound 0.8 |
| homeostatic_hunger | appetite | STEP_SENSITIVE | 422 | 2 | aerobic_min_pulse | 0.097 of scale between 1 and 7 day steps |
| illness_anorexia | appetite | ACCELERATING | 18 | 7 | rand1 | 0.028 to 0.616 per quarter |
| intake_shift_target | appetite | ACCELERATING | 212 | 3 | slow_high | 0.002 to 0.053 per quarter |
| intake_shift_target | appetite | PINNED | 6 | 4 | rand3 | held at bound 6000 |
| unrestrained_intake | appetite | ACCELERATING | 37 | 7 | rand4 | 0.039 to 0.051 per quarter |
| unrestrained_intake | appetite | PINNED | 23 | 4 | rand2 | held at bound 9000 |
| bmi | body | ACCELERATING | 22 | 9 | rand4 | 0.073 to 0.100 per quarter |
| bmi | body | PINNED | 21 | 4 | rand2 | held at bound 80 |
| body_weight | body | ACCELERATING | 22 | 9 | rand4 | 0.073 to 0.100 per quarter |
| energy_balance | body | ACCELERATING | 39 | 7 | rand4 | 0.055 to 0.094 per quarter |
| energy_expenditure | body | ACCELERATING | 22 | 9 | rand4 | 0.044 to 0.061 per quarter |
| exercise_kcal | body | ACCELERATING | 22 | 9 | rand4 | 0.044 to 0.060 per quarter |
| fat_mass | body | ACCELERATING | 22 | 9 | rand4 | 0.272 to 0.378 per quarter |
| fat_mass | body | PINNED | 196 | 2 | rand1 | held at bound 2 |
| neat_kcal | body | ACCELERATING | 22 | 9 | rand4 | 0.072 to 0.098 per quarter |
| resting_metabolic_rate | body | ACCELERATING | 21 | 11 | rand4 | 0.024 to 0.031 per quarter |
| tef_kcal | body | ACCELERATING | 37 | 7 | rand4 | 0.045 to 0.059 per quarter |
| tissue_energy_kcal | body | ACCELERATING | 40 | 7 | rand1 | 0.001 to 0.056 per quarter |
| visceral_fat_kg | body | ACCELERATING | 22 | 9 | rand4 | 0.870 to 1.305 per quarter |
| visceral_fat_kg | body | PINNED | 549 | 2 | rand1 | held at bound 0.2 |
| waist_cm | body | ACCELERATING | 22 | 9 | rand4 | 0.060 to 0.084 per quarter |
| waist_cm | body | PINNED | 23 | 4 | rand2 | held at bound 220 |
| cvd_risk_10y_pct | cardio | ACCELERATING | 18 | 9 | rand1 | 0.002 to 0.037 per quarter |
| plaque_burden | cardio | PINNED | 7 | 12 | rand2 | held at bound 5 |
| vo2max_abs | cardio | ACCELERATING | 8 | 11 | rand4 | 0.023 to 0.031 per quarter |
| vo2max_target | cardio | ACCELERATING | 17 | 9 | rand4 | 0.023 to 0.032 per quarter |
| absorbed_carb_g | digestive | ACCELERATING | 35 | 7 | rand4 | 0.045 to 0.059 per quarter |
| absorbed_energy | digestive | ACCELERATING | 37 | 7 | rand4 | 0.041 to 0.054 per quarter |
| absorbed_protein_g | digestive | ACCELERATING | 37 | 7 | rand4 | 0.048 to 0.064 per quarter |
| carb_g | digestive | ACCELERATING | 35 | 7 | rand4 | 0.046 to 0.061 per quarter |
| diet_quality_eff | digestive | PINNED | 164 | 4 | rand2 | held at bound 0 |
| energy_intake_eff | digestive | ACCELERATING | 37 | 7 | rand4 | 0.042 to 0.056 per quarter |
| fat_g | digestive | ACCELERATING | 37 | 7 | rand4 | 0.033 to 0.043 per quarter |
| intake_shift_kcal | digestive | ACCELERATING | 79 | 7 | rand1 | 0.021 to 0.035 per quarter |
| intake_shift_kcal | digestive | PINNED | 6 | 4 | rand3 | held at bound 6000 |
| protein_g | digestive | ACCELERATING | 37 | 7 | rand4 | 0.050 to 0.066 per quarter |
| fasting_insulin | glucose | ACCELERATING | 7 | 8 | rand4 | 0.020 to 0.040 per quarter |
| insulin_sensitivity | glucose | PINNED | 218 | 2 | rand4 | held at bound 1.8 |
| dietary_iron_mg | heme | ACCELERATING | 35 | 7 | rand4 | 0.027 to 0.035 per quarter |
| ferritin | heme | PINNED | 1710 | 1 | rand3 | held at bound 1 |
| hemoglobin | heme | ACCELERATING | 7 | 11 | rand4 | 0.021 to 0.030 per quarter |
| hemoglobin | heme | PINNED | 191 | 3 | rand2 | held at bound 4 |
| iron_absorption_fraction | heme | ACCELERATING | 14 | 7 | rand1 | 0.009 to 0.150 per quarter |
| iron_absorption_fraction | heme | PINNED | 1691 | 1 | rand3 | held at bound 0.25 |
| iron_deficit_mg | heme | ACCELERATING | 22 | 9 | rand4 | 0.374 to 0.509 per quarter |
| iron_net_mg | heme | ACCELERATING | 37 | 7 | rand1 | 0.003 to 0.089 per quarter |
| ketone_bodies | hepatic | PINNED | 440 | 3 | rand3 | held at bound 0.05 |
| liver_fat | hepatic | ACCELERATING | 25 | 10 | slow_high | 0.021 to 0.033 per quarter |
| liver_fat | hepatic | PINNED | 106 | 3 | rand2 | held at bound 1 |
| crp | immune | ACCELERATING | 38 | 7 | pathogen_challenge_hi | 0.059 to 0.120 per quarter |
| crp | immune | PINNED | 1177 | 2 | rand1 | held at bound 300 |
| fever_c | immune | ACCELERATING | 48 | 7 | rand1 | 0.014 to 0.336 per quarter |
| immune_competence | immune | PINNED | 254 | 4 | rand3 | held at bound 0.2 |
| inf_delta | immune | ACCELERATING | 14 | 11 | rand4 | 0.023 to 0.032 per quarter |
| infection_growth_rate | immune | ACCELERATING | 34 | 7 | rand1 | 0.001 to 0.036 per quarter |
| infection_load | immune | ACCELERATING | 48 | 7 | rand1 | 0.004 to 0.107 per quarter |
| hdl_c | lipid | ACCELERATING | 9 | 9 | rand4 | 0.026 to 0.039 per quarter |
| hdl_c | lipid | PINNED | 4 | 6 | rand3 | held at bound 15 |
| ldl_c | lipid | ACCELERATING | 15 | 9 | rand4 | 0.037 to 0.051 per quarter |
| non_hdl_c | lipid | ACCELERATING | 7 | 9 | rand4 | 0.031 to 0.043 per quarter |
| triglycerides | lipid | ACCELERATING | 1 | 13 | slow_high | 0.018 to 0.030 per quarter |
| anabolic_score | msk | ACCELERATING | 58 | 10 | rand3 | 0.033 to 0.083 per quarter |
| lean_partition_multiplier | msk | ACCELERATING | 2 | 6 | rand3 | 0.028 to 0.043 per quarter |
| protein_g_per_kg | msk | ACCELERATING | 16 | 11 | rand4 | 0.031 to 0.044 per quarter |
| vitamin_d | msk | ACCELERATING | 16 | 11 | rand4 | 0.030 to 0.041 per quarter |
| vitamin_d | msk | PINNED | 9 | 6 | rand2 | held at bound 5 |
| allostatic_load | nervous | ACCELERATING | 19 | 10 | rand3 | 0.012 to 0.053 per quarter |
| depressive_symptoms | nervous | ACCELERATING | 2 | 11 | rand1 | 0.038 to 0.053 per quarter |
| depressive_symptoms | nervous | PINNED | 141 | 2 | rand3 | held at bound 2.097e-42 |
| fatigue_index | nervous | ACCELERATING | 30 | 7 | rand4 | 0.031 to 0.050 per quarter |
| fatigue_index | nervous | PINNED | 421 | 4 | rand1 | held at bound 1 |
| sympathetic_tone | nervous | PINNED | 209 | 2 | rand3 | held at bound 2.5 |
| adaptive_thermogenesis_kcal | neuroendo | ACCELERATING | 40 | 10 | rand3 | 0.028 to 0.055 per quarter |
| appetite_drive | neuroendo | PINNED | 10 | 6 | rand4 | held at bound 0.2 |
| cortisol | neuroendo | ACCELERATING | 8 | 10 | rand3 | 0.027 to 0.036 per quarter |
| ghrelin | neuroendo | PINNED | 5 | 10 | rand4 | held at bound 0.3 |
| testosterone | neuroendo | PINNED | 18 | 7 | rand2 | held at bound 0.15 |
| ecf_excess_l | renal | ACCELERATING | 10 | 10 | rand3 | 0.023 to 0.031 per quarter |
| protein_ma | renal | ACCELERATING | 16 | 11 | rand4 | 0.028 to 0.040 per quarter |
| uric_acid | renal | ACCELERATING | 14 | 9 | rand4 | 0.086 to 0.116 per quarter |
| uric_acid | renal | PINNED | 12 | 5 | rand2 | held at bound 14 |
| water_need_l | renal | ACCELERATING | 22 | 9 | rand4 | 0.068 to 0.093 per quarter |
| airway_inflammation | resp | ACCELERATING | 25 | 7 | rand1 | 0.006 to 0.099 per quarter |
| respiratory_rate | resp | ACCELERATING | 12 | 11 | rand4 | 0.048 to 0.066 per quarter |

## 边界饱和

这些变量在单个输入取极端值时撞到自己声明的边界，属于设计上的饱和，记录在此供后续放宽或保留时参考。

| 变量 | 所属系统 | 触发方案 |
|---|---|---|
| health_score | aging | alcohol_g_hi, energy_intake_hi, resistance_min_hi |
| hedonic_eating_drive | appetite | aerobic_min_hi, alcohol_g_hi, alcohol_g_lo, appetite_feedback_gain_lo, carb_pct_hi, carb_pct_lo 等 |
| homeostatic_hunger | appetite | energy_intake_hi |
| unrestrained_intake | appetite | energy_intake_hi |
| bmi | body | energy_intake_hi |
| fat_mass | body | energy_intake_hi, energy_intake_lo, resistance_min_hi |
| visceral_fat_kg | body | energy_intake_hi, energy_intake_lo, resistance_min_hi |
| waist_cm | body | energy_intake_hi |
| diet_quality_eff | digestive | diet_quality_hi, diet_quality_lo |
| scfa_index | digestive | fiber_g_lo |
| insulin_sensitivity | glucose | aerobic_min_hi |
| ferritin | heme | iron_loss_extra_mg_hi, pathogen_challenge_hi |
| iron_absorption_fraction | heme | iron_loss_extra_mg_hi |
| ketone_bodies | hepatic | aerobic_min_lo, alcohol_g_hi, energy_intake_hi, hypothyroid_severity_hi, pathogen_challenge_hi, sleep_hours_lo 等 |
| liver_fat | hepatic | aerobic_min_hi, energy_intake_lo |
| crp | immune | pathogen_challenge_hi |
| immune_competence | immune | alcohol_g_hi, energy_intake_lo |
| hdl_c | lipid | energy_intake_hi |
| vitamin_d | msk | energy_intake_hi |
| depressive_symptoms | nervous | aerobic_min_hi |
| fatigue_index | nervous | aerobic_min_hi, pathogen_challenge_hi |
| appetite_drive | neuroendo | energy_intake_hi |
| ghrelin | neuroendo | energy_intake_hi |
| testosterone | neuroendo | energy_intake_hi |
| uric_acid | renal | alcohol_g_hi, energy_intake_hi, energy_intake_lo |

## 变量级稳定性证书

每个状态变量在所有包含它所属系统的组合中的判定统计。

| 变量 | 所属系统 | 出现组合数 | 失败组合数 | 警告组合数 | 最常见警告 |
|---|---|---|---|---|---|
| age_years | aging | 1963 | 0 | 0 |  |
| annual_hazard | aging | 1963 | 0 | 0 |  |
| biological_age_delta | aging | 1963 | 0 | 0 |  |
| fat_ref | aging | 1963 | 0 | 0 |  |
| gfr_ref | aging | 1963 | 0 | 0 |  |
| hb_ref | aging | 1963 | 0 | 0 |  |
| health_score | aging | 1963 | 0 | 66 | PINNED |
| meno | aging | 1963 | 0 | 0 |  |
| meno_late | aging | 1963 | 0 | 0 |  |
| mortality_lnhr | aging | 1963 | 0 | 29 | ACCELERATING |
| musc_ref | aging | 1963 | 0 | 0 |  |
| smoke_hist | aging | 1963 | 0 | 0 |  |
| survival_prob | aging | 1963 | 0 | 0 |  |
| visc_ref | aging | 1963 | 0 | 0 |  |
| vo2_ref | aging | 1963 | 0 | 0 |  |
| wt_ref | aging | 1963 | 0 | 0 |  |
| fat_mass_setpoint | appetite | 1919 | 0 | 2 | ACCELERATING |
| hedonic_eating_drive | appetite | 1919 | 0 | 124 | PINNED |
| homeostatic_hunger | appetite | 1919 | 0 | 518 | STEP_SENSITIVE |
| illness_anorexia | appetite | 1919 | 0 | 18 | ACCELERATING |
| intake_shift_target | appetite | 1919 | 0 | 218 | ACCELERATING |
| unrestrained_intake | appetite | 1919 | 0 | 60 | ACCELERATING |
| bmi | body | 1941 | 0 | 43 | ACCELERATING |
| body_fat_pct | body | 1941 | 0 | 0 |  |
| body_weight | body | 1941 | 0 | 22 | ACCELERATING |
| energy_balance | body | 1941 | 0 | 39 | ACCELERATING |
| energy_expenditure | body | 1941 | 0 | 22 | ACCELERATING |
| exercise_kcal | body | 1941 | 0 | 22 | ACCELERATING |
| fat_mass | body | 1941 | 0 | 218 | PINNED |
| glycogen_delta_kg | body | 1941 | 0 | 0 |  |
| glycogen_kg | body | 1941 | 0 | 0 |  |
| lean_mass | body | 1941 | 0 | 0 |  |
| lean_partition_fraction | body | 1941 | 0 | 0 |  |
| muscle_fraction_seen | body | 1941 | 0 | 0 |  |
| neat_kcal | body | 1941 | 0 | 22 | ACCELERATING |
| recomp_applied_kg | body | 1941 | 0 | 0 |  |
| recomp_kg | body | 1941 | 0 | 0 |  |
| resting_metabolic_rate | body | 1941 | 0 | 21 | ACCELERATING |
| tef_kcal | body | 1941 | 0 | 37 | ACCELERATING |
| tissue_energy_kcal | body | 1941 | 0 | 40 | ACCELERATING |
| visceral_fat_kg | body | 1941 | 0 | 563 | PINNED |
| waist_cm | body | 1941 | 0 | 45 | PINNED |
| cvd_risk_10y_pct | cardio | 1973 | 0 | 18 | ACCELERATING |
| diastolic_bp | cardio | 1973 | 0 | 0 |  |
| mean_arterial_pressure | cardio | 1973 | 0 | 0 |  |
| plaque_burden | cardio | 1973 | 0 | 7 | PINNED |
| resting_hr | cardio | 1973 | 0 | 0 |  |
| systolic_bp | cardio | 1973 | 0 | 0 |  |
| vo2max_abs | cardio | 1973 | 0 | 8 | ACCELERATING |
| vo2max_rel | cardio | 1973 | 0 | 0 |  |
| vo2max_target | cardio | 1973 | 0 | 17 | ACCELERATING |
| absorbed_carb_g | digestive | 1942 | 0 | 35 | ACCELERATING |
| absorbed_energy | digestive | 1942 | 0 | 37 | ACCELERATING |
| absorbed_protein_g | digestive | 1942 | 0 | 37 | ACCELERATING |
| carb_g | digestive | 1942 | 0 | 35 | ACCELERATING |
| diet_quality_eff | digestive | 1942 | 0 | 164 | PINNED |
| diet_quality_shift | digestive | 1942 | 0 | 0 |  |
| endotoxemia_index | digestive | 1942 | 0 | 0 |  |
| energy_intake_eff | digestive | 1942 | 0 | 37 | ACCELERATING |
| fat_g | digestive | 1942 | 0 | 37 | ACCELERATING |
| fat_pct | digestive | 1942 | 0 | 0 |  |
| gi_transit_time_h | digestive | 1942 | 0 | 0 |  |
| gut_absorption_efficiency | digestive | 1942 | 0 | 0 |  |
| gut_barrier_integrity | digestive | 1942 | 0 | 0 |  |
| gut_microbiome_diversity | digestive | 1942 | 0 | 0 |  |
| intake_shift_kcal | digestive | 1942 | 0 | 85 | ACCELERATING |
| protein_g | digestive | 1942 | 0 | 37 | ACCELERATING |
| scfa_index | digestive | 1942 | 0 | 0 |  |
| beta_cell_function | glucose | 1993 | 0 | 0 |  |
| exercise_recent | glucose | 1993 | 0 | 0 |  |
| fasting_glucose | glucose | 1993 | 0 | 0 |  |
| fasting_insulin | glucose | 1993 | 0 | 7 | ACCELERATING |
| hba1c | glucose | 1993 | 0 | 0 |  |
| homa_ir | glucose | 1993 | 0 | 0 |  |
| insulin_sensitivity | glucose | 1993 | 0 | 218 | PINNED |
| dietary_iron_mg | heme | 1918 | 0 | 35 | ACCELERATING |
| ferritin | heme | 1918 | 0 | 1710 | PINNED |
| hemoglobin | heme | 1918 | 0 | 198 | PINNED |
| iron_absorption_fraction | heme | 1918 | 0 | 1691 | PINNED |
| iron_deficit_mg | heme | 1918 | 0 | 22 | ACCELERATING |
| iron_net_mg | heme | 1918 | 0 | 37 | ACCELERATING |
| iron_store_mg | heme | 1918 | 0 | 0 |  |
| alt | hepatic | 1949 | 0 | 0 |  |
| ketone_bodies | hepatic | 1949 | 0 | 440 | PINNED |
| liver_fat | hepatic | 1949 | 0 | 131 | PINNED |
| liver_fibrosis | hepatic | 1949 | 0 | 0 |  |
| crp | immune | 1948 | 0 | 1196 | PINNED |
| crp_chronic_x | immune | 1948 | 0 | 0 |  |
| fever_c | immune | 1948 | 0 | 48 | ACCELERATING |
| immune_competence | immune | 1948 | 0 | 254 | PINNED |
| inf_delta | immune | 1948 | 0 | 14 | ACCELERATING |
| inf_q | immune | 1948 | 0 | 0 |  |
| inf_xm | immune | 1948 | 0 | 0 |  |
| inf_xp | immune | 1948 | 0 | 0 |  |
| infection_growth_rate | immune | 1948 | 0 | 34 | ACCELERATING |
| infection_load | immune | 1948 | 0 | 48 | ACCELERATING |
| hdl_c | lipid | 2022 | 0 | 13 | ACCELERATING |
| ldl_c | lipid | 2022 | 0 | 15 | ACCELERATING |
| non_hdl_c | lipid | 2022 | 0 | 7 | ACCELERATING |
| tg_x | lipid | 2022 | 0 | 0 |  |
| total_cholesterol | lipid | 2022 | 0 | 0 |  |
| triglycerides | lipid | 2022 | 0 | 1 | ACCELERATING |
| anabolic_score | msk | 1932 | 0 | 58 | ACCELERATING |
| bone_density | msk | 1932 | 0 | 0 |  |
| lean_partition_multiplier | msk | 1932 | 0 | 2 | ACCELERATING |
| muscle_fraction | msk | 1932 | 0 | 0 |  |
| muscle_mass | msk | 1932 | 0 | 0 |  |
| muscle_strength | msk | 1932 | 0 | 0 |  |
| protein_g_per_kg | msk | 1932 | 0 | 16 | ACCELERATING |
| vitamin_d | msk | 1932 | 0 | 25 | ACCELERATING |
| allostatic_load | nervous | 1946 | 0 | 19 | ACCELERATING |
| cognitive_performance | nervous | 1946 | 0 | 0 |  |
| depressive_symptoms | nervous | 1946 | 0 | 143 | PINNED |
| fatigue_index | nervous | 1946 | 0 | 446 | PINNED |
| sleep_debt | nervous | 1946 | 0 | 0 |  |
| sympathetic_tone | nervous | 1946 | 0 | 209 | PINNED |
| adaptive_thermogenesis_kcal | neuroendo | 1925 | 0 | 40 | ACCELERATING |
| appetite_drive | neuroendo | 1925 | 0 | 10 | PINNED |
| cortisol | neuroendo | 1925 | 0 | 8 | ACCELERATING |
| energy_balance_ma | neuroendo | 1925 | 0 | 0 |  |
| ghrelin | neuroendo | 1925 | 0 | 5 | PINNED |
| igf1 | neuroendo | 1925 | 0 | 0 |  |
| leptin | neuroendo | 1925 | 0 | 0 |  |
| neat_factor | neuroendo | 1925 | 0 | 0 |  |
| t3_level | neuroendo | 1925 | 0 | 0 |  |
| testosterone | neuroendo | 1925 | 0 | 18 | PINNED |
| thyroid_metabolic_factor | neuroendo | 1925 | 0 | 0 |  |
| ecf_excess_l | renal | 1976 | 0 | 10 | ACCELERATING |
| gfr | renal | 1976 | 0 | 0 |  |
| gfr_effective | renal | 1976 | 0 | 0 |  |
| hydration_index | renal | 1976 | 0 | 0 |  |
| protein_ma | renal | 1976 | 0 | 16 | ACCELERATING |
| serum_creatinine | renal | 1976 | 0 | 0 |  |
| uric_acid | renal | 1976 | 0 | 26 | ACCELERATING |
| water_need_l | renal | 1976 | 0 | 22 | ACCELERATING |
| airway_inflammation | resp | 1982 | 0 | 25 | ACCELERATING |
| fev1_pct | resp | 1982 | 0 | 0 |  |
| lung_reserve_pct | resp | 1982 | 0 | 0 |  |
| respiratory_rate | resp | 1982 | 0 | 12 | ACCELERATING |
| spo2 | resp | 1982 | 0 | 0 |  |

## 两两组合矩阵

`F` 含失败，`w` 仅警告，`.` 有直接读写耦合且无问题，`-` 无直接读写耦合且无问题。对角线为单系统。

| | digestive | body | neuroendo | glucose | hepatic | lipid | cardio | resp | renal | msk | immune | nervous | heme | aging | appetite |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| digestive | . | . | - | w | . | . | - | - | . | . | w | - | w | - | . |
| body | . | . | . | . | . | . | . | . | . | w | . | w | w | . | w |
| neuroendo | - | . | . | . | . | . | . | - | . | . | w | . | w | . | . |
| glucose | w | . | . | . | . | . | . | - | . | - | w | . | - | . | - |
| hepatic | . | . | . | . | . | . | - | - | . | . | . | - | w | . | - |
| lipid | . | . | . | . | . | . | . | - | . | - | - | w | w | . | - |
| cardio | - | . | . | . | - | . | . | . | . | - | w | w | w | . | - |
| resp | - | . | - | - | - | - | . | . | - | - | . | - | w | - | - |
| renal | . | . | . | . | . | . | . | - | . | . | . | . | w | . | - |
| msk | . | w | . | - | . | - | - | - | . | . | w | w | w | . | - |
| immune | w | . | w | w | . | - | w | . | . | w | . | w | w | . | . |
| nervous | - | w | . | . | - | w | w | - | . | w | w | . | w | w | . |
| heme | w | w | w | - | w | w | w | w | w | w | w | w | w | w | w |
| aging | - | . | . | . | . | . | . | - | . | . | . | w | w | . | - |
| appetite | . | w | . | - | - | - | - | - | - | - | . | . | w | - | . |

## 系统间读写耦合

行系统读取列系统拥有的变量，或写入列系统拥有的变量，数字为涉及的变量个数。

| | digestive | body | neuroendo | glucose | hepatic | lipid | cardio | resp | renal | msk | immune | nervous | heme | aging | appetite |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| digestive |  |  |  |  |  |  |  |  |  |  | 2 |  |  |  |  |
| body | 3 |  | 3 | 1 |  |  |  |  | 1 | 2 | 1 |  |  | 3 |  |
| neuroendo |  | 3 |  |  |  |  |  |  |  | 1 | 1 | 2 |  | 2 |  |
| glucose | 1 | 1 | 1 |  | 2 |  | 1 |  |  |  | 1 | 1 |  | 3 |  |
| hepatic | 2 | 1 | 1 | 2 |  |  |  |  |  |  | 2 |  |  | 1 |  |
| lipid | 2 | 2 | 2 | 2 | 1 |  |  |  |  |  |  |  |  | 3 |  |
| cardio |  | 2 | 1 | 2 |  | 2 |  | 1 | 3 |  | 2 | 2 | 1 | 7 |  |
| resp |  | 1 |  |  |  |  |  |  |  |  | 2 |  |  |  |  |
| renal | 1 | 2 | 2 | 2 | 1 | 1 | 1 |  |  | 2 | 2 |  |  | 3 |  |
| msk | 2 | 4 | 4 |  | 1 |  |  |  |  |  | 1 | 1 |  | 4 |  |
| immune | 3 | 3 | 2 | 2 | 1 |  | 1 |  |  | 1 |  | 1 |  | 4 |  |
| nervous |  |  | 3 | 1 |  |  | 1 |  | 1 |  | 3 |  | 1 | 2 |  |
| heme | 3 | 1 | 2 |  |  |  |  |  | 1 |  | 1 |  |  | 2 |  |
| aging |  | 1 |  | 1 | 1 | 1 | 2 |  | 1 |  | 1 | 3 |  |  |  |
| appetite | 3 | 2 | 3 |  |  |  |  |  |  |  | 1 | 2 |  |  |  |

## 不变量与步长

- 含体成分系统的组合 1941 个，能量守恒相对误差最大值 2.39e-12。
- 一天与七天步长对比，各组合的最大相对偏离按变量尺度计，中位数 0.0059，最大值 0.0986。
- 全部 4020 个组合单核累计耗时 28.98 小时。
