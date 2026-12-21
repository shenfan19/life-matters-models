import sys, os, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, vh_lib as V
I0 = V.ref("energy_intake")
def hold_intake(perturb, base=2600.0):
    r = V.make_runner([{"id": "t", "segs": {"energy_intake": [(0, 59, base)]}}], 60, name="hold")
    o = V.run(r, "t", 60, outs=["energy_balance"], perturb=perturb)
    return base - float(o["energy_balance"][0])
def lnhr(segs_extra, perturb=None, years=3, intake=None):
    D = years * 365
    segs = dict(segs_extra); segs["energy_intake"] = [(0, D - 1, intake if intake else I0)]
    r = V.make_runner([{"id": "p", "segs": segs}], D, step=7, name="hr_p")
    o = V.run(r, "p", D, step=7, outs=["mortality_lnhr", "bmi", "vo2max_rel", "systolic_bp", "hba1c", "crp"], perturb=perturb)
    return o
if __name__ == "__main__":
    ref = lnhr({})
    print("ref lnhr", round(float(ref["mortality_lnhr"][-1]), 3))
    for name, F in (("BMI33", 42.0), ("BMI37", 55.0), ("BMI45", 80.0)):
        pert = {"fat_mass": F, "fat_mass_setpoint": F}
        I = hold_intake(pert)
        o = lnhr({}, pert, intake=I)
        print(name, "bmi", round(float(o["bmi"][-1]), 1), "HR", round(float(np.exp(o["mortality_lnhr"][-1] - ref["mortality_lnhr"][-1])), 2), "sbp", round(float(o["systolic_bp"][-1]), 0), "hba1c", round(float(o["hba1c"][-1]), 2), "crp", round(float(o["crp"][-1]), 1))
    # 体能每 MET：有氧时间使最大摄氧量 +3.5，体重中性
    t = lnhr({"aerobic_min": [(0, 1094, 40.0)]}, intake=None)
    print("aerobic x2: vo2", round(float(t["vo2max_rel"][-1]), 1), "HR", round(float(np.exp(t["mortality_lnhr"][-1] - ref["mortality_lnhr"][-1])), 3))
    for sl in (5.0, 6.0, 9.0, 10.0):
        t = lnhr({"sleep_hours": [(0, 1094, sl)]})
        print("sleep", sl, "HR", round(float(np.exp(t["mortality_lnhr"][-1] - ref["mortality_lnhr"][-1])), 3))
    t = lnhr({"smoking_cigs": [(0, 1094, 20.0)]}, {"smoke_hist": 20.0})
    print("smoker HR", round(float(np.exp(t["mortality_lnhr"][-1] - ref["mortality_lnhr"][-1])), 2))
