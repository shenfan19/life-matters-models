"""现实度锚点：对虚拟人体做有文献共识的扰动，输出可与共识区间比较的单个数。
用法：python models/test_validation/human_body_realism/anchors_run.py [输出 json 路径]
默认写到同目录的 temp_anchors_result.json。比较与判定在 test_anchors.py，区间与核实状态在 anchors_spec.yaml。
"""
import sys, os, json, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, vh_lib as V
R = V.ref; I0 = R("energy_intake")
res = {}

def runplans(plans, D, outs, step=1, perturb=None, name="anc"):
    r = V.make_runner(plans, D, step=step, name=name)
    return {p["id"]: V.run(r, p["id"], D, step=step, outs=outs, perturb=perturb) for p in plans}

# --- 能量与体成分
D = 730
o = runplans([{"id": "cr", "segs": {"energy_intake": [(0, D - 1, I0 * (1 - 0.137))]}},
              {"id": "ov", "segs": {"energy_intake": [(0, 55, I0 + 1000), (56, D - 1, I0)]}}], D,
             ["body_weight", "fat_mass", "lean_mass"], name="anc_e")
a = o["cr"]
res["A01"] = a["body_weight"][364] - a["body_weight"][0]
res["A02"] = a["fat_mass"][729] - a["fat_mass"][0]
res["A04"] = (a["lean_mass"][364] - a["lean_mass"][0]) / (a["body_weight"][364] - a["body_weight"][0])
res["A03"] = o["ov"]["fat_mass"][55] - o["ov"]["fat_mass"][0]

# --- 抗阻与蛋白：12 周，摄入补回运动能耗使能量平衡为零
D = 168
t = runplans([{"id": "rt", "segs": {"resistance_min": [(0, D - 1, 30.0)]}}], D, ["energy_balance"], name="anc_r0")
eb = float(t["rt"]["energy_balance"][0])
o = runplans([{"id": "rtm", "segs": {"resistance_min": [(0, D - 1, 30.0)], "energy_intake": [(0, D - 1, I0 - eb)]}},
              {"id": "rtp", "segs": {"resistance_min": [(0, D - 1, 30.0)], "energy_intake": [(0, D - 1, I0 - eb)], "protein_pct": [(0, D - 1, 0.25)]}},
              {"id": "ref", "segs": {"energy_intake": [(0, D - 1, I0)]}}], D, ["lean_mass", "fat_mass", "muscle_strength", "vo2max_rel"], name="anc_r")
res["A05"] = o["rtm"]["lean_mass"][-1] - o["ref"]["lean_mass"][-1]
res["A06"] = o["rtp"]["lean_mass"][-1] - o["rtm"]["lean_mass"][-1]
res["A37"] = (o["rtm"]["vo2max_rel"][-1] / o["ref"]["vo2max_rel"][-1] - 1) * 100

# --- 有氧：+20 分钟每天，体重中性 12 周
t = runplans([{"id": "ae", "segs": {"aerobic_min": [(0, D - 1, 40.0)]}}], D, ["energy_balance"], name="anc_a0")
eb = float(t["ae"]["energy_balance"][0])
oo = ["vo2max_rel", "systolic_bp", "resting_hr", "liver_fat", "hdl_c", "triglycerides", "insulin_sensitivity", "body_weight"]
o = runplans([{"id": "ae", "segs": {"aerobic_min": [(0, D - 1, 40.0)], "energy_intake": [(0, D - 1, I0 - eb)]}},
              {"id": "ref", "segs": {"energy_intake": [(0, D - 1, I0)]}}], D, oo, name="anc_a")
a, b = o["ae"], o["ref"]
res["A07"] = (a["vo2max_rel"][-1] / b["vo2max_rel"][-1] - 1) * 100
res["A08"] = a["systolic_bp"][-1] - b["systolic_bp"][-1]
res["A09"] = a["resting_hr"][-1] - b["resting_hr"][-1]
res["A30"] = (a["liver_fat"][-1] / b["liver_fat"][-1] - 1) * 100
res["A38"] = a["hdl_c"][-1] - b["hdl_c"][-1]
res["A39"] = (a["insulin_sensitivity"][-1] / b["insulin_sensitivity"][-1] - 1) * 100

# --- 一年期单输入扰动
D = 365
oo = ["systolic_bp", "hdl_c", "ldl_c", "insulin_sensitivity", "liver_fat", "fev1_pct", "hemoglobin", "ferritin", "crp"]
P = [{"id": "ref", "segs": {"energy_intake": [(0, D - 1, I0)]}},
     {"id": "na", "segs": {"sodium_g": [(0, D - 1, R("sodium_g") - 1.8)]}},
     {"id": "smk", "segs": {"smoking_cigs": [(0, D - 1, 20.0)]}},
     {"id": "fib", "segs": {"fiber_g": [(0, D - 1, 40.0)]}},
     {"id": "hypo", "segs": {"hypothyroid_severity": [(0, D - 1, 0.6)]}},
     {"id": "sl5", "segs": {"sleep_hours": [(0, D - 1, 5.0)]}},
     {"id": "fe4", "segs": {"iron_loss_extra_mg": [(0, D - 1, 4.0)]}},
     {"id": "keto", "segs": {"carb_pct": [(0, D - 1, 0.03)], "protein_pct": [(0, D - 1, 0.25)]}}]
o = runplans(P, D, oo + ["lean_mass"], name="anc_y")
b = o["ref"]
res["A10"] = o["na"]["systolic_bp"][-1] - b["systolic_bp"][-1]
res["A26"] = o["smk"]["hdl_c"][-1] - b["hdl_c"][-1]
res["A22"] = o["smk"]["fev1_pct"][14] - b["fev1_pct"][14]
res["A27"] = o["fib"]["ldl_c"][-1] - b["ldl_c"][-1]
res["A28"] = (o["hypo"]["ldl_c"][-1] / b["ldl_c"][-1] - 1) * 100
res["A29"] = (o["sl5"]["insulin_sensitivity"][-1] / b["insulin_sensitivity"][-1] - 1) * 100
res["A25"] = o["fe4"]["hemoglobin"][-1] - b["hemoglobin"][-1]
res["A31"] = (o["keto"]["liver_fat"][89] / b["liver_fat"][89] - 1) * 100

# --- 铁：月经量级失铁 24 个月
D = 730
o = runplans([{"id": "fe24", "segs": {"iron_loss_extra_mg": [(0, D - 1, 2.4)]}}], D, ["hemoglobin", "ferritin"], name="anc_fe")
res["A24"] = o["fe24"]["ferritin"][-1]

# --- 吸烟 20 年
D = 20 * 365
o = runplans([{"id": "s0", "segs": {"smoking_cigs": [(0, D - 1, 0.0)]}}, {"id": "s20", "segs": {"smoking_cigs": [(0, D - 1, 20.0)]}}], D, ["fev1_pct"], step=7, name="anc_s")
res["A21"] = o["s20"]["fev1_pct"][-1] - o["s0"]["fev1_pct"][-1]
res["A23"] = o["s0"]["fev1_pct"][-1] - o["s0"]["fev1_pct"][0]

# --- 减重 10 kg 时的收缩压变化
D = 730
o = runplans([{"id": "cr25", "segs": {"energy_intake": [(0, D - 1, I0 * 0.75)]}}, {"id": "ref", "segs": {"energy_intake": [(0, D - 1, I0)]}}], D, ["body_weight", "systolic_bp"], name="anc_w")
w = o["cr25"]["body_weight"]; i = int(np.argmax(w <= w[0] - 10.0))
res["A11"] = o["cr25"]["systolic_bp"][i] - o["ref"]["systolic_bp"][i]

# --- 病原暴露步长不变性，28 天 0.3
ref = R("pathogen_challenge"); peaks = {}
for step in (1, 3, 7):
    DAYS = 364; d0 = 56; win = 28
    r = V.make_runner([{"id": "w", "segs": {"pathogen_challenge": [(0, d0 - 1, ref), (d0, d0 + win - 1, 0.3), (d0 + win, DAYS - 1, ref)]}}], DAYS, step=step, name=f"anc_p{step}")
    peaks[step] = float(V.run(r, "w", DAYS, step=step, outs=["crp"])["crp"].max())
res["A32a"] = peaks[3] / peaks[1]; res["A32b"] = peaks[7] / peaks[1]

# --- 45 年老化，摄入每年下降 0.2 percent
D = 45 * 365
segs = [(y * 365, (y + 1) * 365 - 1, I0 * (1 - 0.002 * y)) for y in range(45)]
outs = ["age_years", "body_weight", "systolic_bp", "diastolic_bp", "gfr", "serum_creatinine", "muscle_mass", "muscle_strength", "bone_density", "testosterone", "igf1", "cvd_risk_10y_pct", "fasting_glucose", "hba1c", "triglycerides"]
r = V.make_runner([{"id": "a", "segs": {"energy_intake": segs}}], D, step=7, name="anc_age")
o = V.run(r, "a", D, step=7, outs=outs)
ix = lambda y: min(int(y * 365 / 7), len(o["age_years"]) - 1)
res["A12"] = o["systolic_bp"][ix(30)] - o["systolic_bp"][0]
res["A13"] = o["diastolic_bp"][ix(45)] - o["diastolic_bp"][0]
res["A14"] = o["gfr"][ix(45)] - o["gfr"][0]
res["A15"] = o["serum_creatinine"][ix(45)]
res["A16"] = (o["muscle_mass"][ix(45)] / o["muscle_mass"][0] - 1) * 100
res["A17"] = (o["muscle_strength"][ix(45)] / o["muscle_strength"][0] - 1) * 100
res["A18"] = (o["bone_density"][ix(45)] / o["bone_density"][0] - 1) * 100
res["A19"] = o["testosterone"][ix(45)]
res["A20"] = o["igf1"][ix(45)]
res["A35a"] = o["cvd_risk_10y_pct"][ix(20)]
res["A35b"] = o["cvd_risk_10y_pct"][ix(30)]
res["A36"] = o["body_weight"][ix(45)] - o["body_weight"][0]
res["A40"] = o["hba1c"][ix(45)] - o["hba1c"][0]

# --- 食欲：睡眠 5 小时，无克制（自由进食实验条件）的第 5 到 7 天摄入增加
D = 14
S_APP = tuple(V.L.ORDER)
plans = [{"id": "ref", "segs": {"dietary_restraint": [(0, D - 1, 0.0)]}},
         {"id": "sl5", "segs": {"dietary_restraint": [(0, D - 1, 0.0)], "sleep_hours": [(0, D - 1, 5.0)]}}]
r = V.make_runner(plans, D, S=S_APP, name="anc_app")
o1 = V.run(r, "ref", D, outs=["energy_intake_eff"]); o2 = V.run(r, "sl5", D, outs=["energy_intake_eff"])
res["A41"] = float(o2["energy_intake_eff"][6] - o1["energy_intake_eff"][6])

# --- 第二批锚点：规格先于运行写定
D = 1460
o = runplans([{"id": "cr", "segs": {"energy_intake": [(0, 729, I0 * (1 - 0.137)), (730, D - 1, I0)]}},
              {"id": "cr25", "segs": {"energy_intake": [(0, 729, I0 * 0.75)]}},
              {"id": "starve", "segs": {"energy_intake": [(0, 167, I0 * 0.51)]}}], D, ["body_weight", "leptin", "resting_metabolic_rate"], name="anc_b2")
w = o["cr"]["body_weight"]; W0 = w[0]
S_APP2 = tuple(V.L.ORDER)
r2 = V.make_runner([{"id": "cr", "segs": {"energy_intake": [(0, 729, I0 * (1 - 0.137)), (730, D - 1, I0)]}}], D, S=S_APP2, name="anc_b2a")
w2 = V.run(r2, "cr", D, outs=["body_weight"])["body_weight"]
res["A43"] = float((w2[1459] - w2[729]) / (w2[0] - w2[729]))
c = o["cr25"]; i = int(np.argmax(c["body_weight"] <= 0.9 * c["body_weight"][0]))
res["A42"] = float((c["leptin"][i] / c["leptin"][0] - 1) * 100)
st = o["starve"]
res["A47"] = float((st["body_weight"][167] / st["body_weight"][0] - 1) * 100)
D = 4
o = runplans([{"id": "fast", "segs": {"energy_intake": [(0, 2, 0.0), (3, 3, I0)]}}, {"id": "ref", "segs": {"energy_intake": [(0, 3, I0)]}}], D, ["t3_level"], name="anc_f")
res["A45"] = float((o["fast"]["t3_level"][2] / o["ref"]["t3_level"][2] - 1) * 100)
D = 365
dE = 7.0 * 0.8 * 24.0
o = runplans([{"id": "alc", "segs": {"alcohol_g": [(0, D - 1, 29.0)], "energy_intake": [(0, D - 1, I0 - dE)]}}, {"id": "ref", "segs": {"energy_intake": [(0, D - 1, I0)]}}], D, ["systolic_bp", "body_weight"], name="anc_al")
res["A49"] = float(o["alc"]["systolic_bp"][-1] - o["ref"]["systolic_bp"][-1])
# VO2max 35 到 65 岁（摄入每年降 0.2 percent 的轨迹）
D = 30 * 365
segs = [(y * 365, (y + 1) * 365 - 1, I0 * (1 - 0.002 * y)) for y in range(30)]
r = V.make_runner([{"id": "a", "segs": {"energy_intake": segs}}], D, step=7, name="anc_vo")
o = V.run(r, "a", D, step=7, outs=["vo2max_rel"])
res["A44"] = float((o["vo2max_rel"][-1] / o["vo2max_rel"][0] - 1) * 100)

# --- 第三批：肥胖、低体重的稳态状态，规格先于运行写定
D = 1095
plans = [{"id": "ob", "segs": {"energy_intake": [(0, D - 1, 2640.0)]}},
         {"id": "ref", "segs": {"energy_intake": [(0, D - 1, I0)]}},
         {"id": "uw", "segs": {"energy_intake": [(0, D - 1, 1700.0)]}}]
r = V.make_runner(plans, D, step=7, name="anc_b3")
OUTS3 = ["testosterone", "crp", "homa_ir", "t3_level", "cortisol", "health_score", "bmi", "hemoglobin"]
ob = V.run(r, "ob", D, step=7, outs=OUTS3, perturb={"fat_mass": 42.0})
uw = V.run(r, "uw", D, step=7, outs=OUTS3)
rf = V.run(r, "ref", D, step=7, outs=OUTS3)
res["A50"] = float(ob["testosterone"][-1] / rf["testosterone"][-1])
res["A51"] = float(ob["crp"][-1])
res["A52"] = float(ob["homa_ir"][-1])
res["A53"] = float(uw["t3_level"][-1] / rf["t3_level"][-1])
res["A54"] = float(uw["cortisol"][-1] / rf["cortisol"][-1])
res["A55"] = float(uw["health_score"][-1] - rf["health_score"][-1])
an = V.run(V.make_runner([{"id": "an", "segs": {"energy_intake": [(0, D - 1, 1350.0)]}}], D, step=7, name="anc_an"), "an", D, step=7, outs=OUTS3 + ["fat_mass"])
res["A69"] = float(an["cortisol"][-1] / rf["cortisol"][-1])
res["A70"] = float(an["t3_level"][-1] / rf["t3_level"][-1])
res["A71"] = float(an["bmi"][-1])

# --- 急性感染：每天 0.3 暴露持续 5 天，日步长
D = 40
refp = R("pathogen_challenge")
r = V.make_runner([{"id": "w", "segs": {"pathogen_challenge": [(0, 4, 0.3), (5, D - 1, refp)]}}], D, name="anc_inf")
o = V.run(r, "w", D, outs=["crp", "fever_c"])
res["A56"] = float(o["crp"].max()); res["A57"] = float(o["fever_c"].max())
# --- 断食 3 天体重
D = 4
o = runplans([{"id": "fast", "segs": {"energy_intake": [(0, 2, 0.0), (3, 3, I0)]}}, {"id": "ref", "segs": {"energy_intake": [(0, 3, I0)]}}], D, ["body_weight"], name="anc_f2")
res["A58"] = float(o["fast"]["body_weight"][2] - o["ref"]["body_weight"][0])

# --- Bouchard 1990：每周 6 天多摄入 1000 kcal，84 天，折合每天约 857 kcal，共 100 天
D = 100
o = runplans([{"id": "ov", "segs": {"energy_intake": [(0, D - 1, I0 + 857.0)]}}], D, ["body_weight", "fat_mass", "lean_mass"], name="anc_bou")
res["A59"] = float(o["ov"]["body_weight"][-1] - o["ov"]["body_weight"][0])
res["A60"] = float(o["ov"]["fat_mass"][-1] - o["ov"]["fat_mass"][0])

# --- 第四批：女性参考个体，规格先于运行写定
D = 45 * 365
FI = V.FEMALE_INIT
r = V.make_runner([{"id": "f", "segs": {"sex_female": [(0, D - 1, 1.0)], "energy_intake": [(y * 365, (y + 1) * 365 - 1, 2050.0 * (1 - 0.002 * y)) for y in range(45)]}},
                   {"id": "m", "segs": {"energy_intake": [(y * 365, (y + 1) * 365 - 1, I0 * (1 - 0.002 * y)) for y in range(45)]}}], D, step=7, name="anc_fem")
OF = ["age_years", "hemoglobin", "ferritin", "hdl_c", "ldl_c", "bone_density", "cvd_risk_10y_pct", "systolic_bp", "serum_creatinine", "leptin"]
of = V.run(r, "f", D, step=7, outs=OF, perturb=FI); om = V.run(r, "m", D, step=7, outs=OF)
ix = lambda y: min(int(y * 365 / 7), len(of["age_years"]) - 1)
res["A61"] = float(of["hemoglobin"][ix(1)])
res["A62"] = float(of["hdl_c"][ix(1)] - om["hdl_c"][ix(1)])
res["A63"] = float(of["cvd_risk_10y_pct"][ix(20)] / om["cvd_risk_10y_pct"][ix(20)])
res["A64"] = float(of["cvd_risk_10y_pct"][ix(40)] / om["cvd_risk_10y_pct"][ix(40)])
res["A65"] = float((of["bone_density"][ix(20)] / of["bone_density"][ix(10)] - 1) * 100)
res["A66"] = float(of["ldl_c"][ix(20)] - of["ldl_c"][ix(10)])
res["A67"] = float(of["ferritin"][ix(25)] / of["ferritin"][ix(10)])
res["A68"] = float(of["leptin"][ix(1)] / om["leptin"][ix(1)])

# --- 第五批：死亡风险层
if True:
    import mort_eval as ME, mort_hr as MH
    rs, oo = ME.run_all()
    res["M01"] = rs["ref"]["S79"]
    res["M02"] = rs["smk"]["S79"] / rs["ref"]["S79"]
    res["M03"] = rs["ref"]["e35"] - rs["smk"]["e35"]
    res["M04"] = rs["q35"]["e35"] - rs["smk"]["e35"]
    res["M05"] = rs["q45"]["e35"] - rs["smk"]["e35"]
    refo = MH.lnhr({})
    def hr(o): return float(np.exp(o["mortality_lnhr"][-1] - refo["mortality_lnhr"][-1]))
    for nm, F, key in (("BMI33", 42.0, "M06"), ("BMI45", 80.0, "M07")):
        pert = {"fat_mass": F, "fat_mass_setpoint": F}
        res[key] = hr(MH.lnhr({}, pert, intake=MH.hold_intake(pert)))
    t0 = MH.lnhr({"aerobic_min": [(0, 1094, 0.0)]}); t1 = MH.lnhr({"aerobic_min": [(0, 1094, 40.0)]})
    dv = float(t1["vo2max_rel"][-1]) - float(t0["vo2max_rel"][-1])
    res["M08"] = float(np.exp(t1["mortality_lnhr"][-1] - t0["mortality_lnhr"][-1])) ** (3.5 / dv)
    res["M09"] = hr(MH.lnhr({"sleep_hours": [(0, 1094, 10.0)]}))
    res["M10"] = hr(MH.lnhr({"sleep_hours": [(0, 1094, 5.0)]}))
    i55 = int(np.argmax(oo["ref"]["age_years"] >= 55.0))
    res["M11"] = float(oo["ref"]["annual_hazard"][i55])
    # 体力活动与期望寿命（Moore 2012），体重中性：摄入补回运动能耗
    def comp_plan(id_, aer, extra=None, pert=None):
        comp = 1.06 * aer * 5.0 * 3.5 * 76.5 / 200.0
        segs = [(y * 365, (y + 1) * 365 - 1, (I0 + comp) * (1 - 0.002 * y)) for y in range(65)]
        s = {"energy_intake": segs, "aerobic_min": [(0, ME.D - 1, float(aer))]}
        if extra: s.update(extra)
        return {"id": id_, "segs": s}
    pl = [comp_plan("a0", 0.0), comp_plan("a3", 3.0), comp_plan("a40", 40.0), comp_plan("a20", 20.0)]
    ob_I = MH.hold_intake({"fat_mass": 70.0, "fat_mass_setpoint": 70.0})
    obs = [(y * 365, (y + 1) * 365 - 1, ob_I * (1 - 0.002 * y)) for y in range(65)]
    pl.append({"id": "ob0", "segs": {"energy_intake": obs, "aerobic_min": [(0, ME.D - 1, 0.0)]}})
    rr = V.make_runner(pl, ME.D, step=7, name="moore_anc")
    dt = 7 / 365.25; ee = {}
    for p_ in pl:
        oo2 = V.run(rr, p_["id"], ME.D, step=7, outs=["survival_prob"], perturb={"fat_mass": 70.0, "fat_mass_setpoint": 70.0} if p_["id"] == "ob0" else None)
        ee[p_["id"]] = float(np.trapezoid(oo2["survival_prob"], dx=dt))
    res["M13"] = ee["a3"] - ee["a0"]
    res["M14"] = ee["a40"] - ee["a0"]
    res["M15"] = ee["a20"] - ee["ob0"]
    # 女性对男性的存活概率比（Jha 2013 从不吸烟者 0.70 对 0.61）
    fsegs = [(y * 365, (y + 1) * 365 - 1, 2050.0 * (1 - 0.002 * y)) for y in range(65)]
    rr = V.make_runner([{"id": "m", "segs": {"energy_intake": ME.intake_path()}}, {"id": "f", "segs": {"energy_intake": fsegs, "sex_female": [(0, ME.D - 1, 1.0)]}}], ME.D, step=7, name="mort_f")
    om = V.run(rr, "m", ME.D, step=7, outs=["survival_prob", "age_years"]); of = V.run(rr, "f", ME.D, step=7, outs=["survival_prob", "age_years"], perturb=V.FEMALE_INIT)
    j79 = int(np.argmax(om["age_years"] >= 79.0))
    res["M12"] = float(of["survival_prob"][j79] / om["survival_prob"][j79])
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent / "temp_anchors_result.json"
json.dump({k: float(v) for k, v in res.items()}, open(OUT, "w"), indent=1)
print(len(res), "anchors")
