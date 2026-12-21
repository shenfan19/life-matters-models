"""死亡风险层评估：读正式组件里的 mortality 层，返回存活、寿命与风险比的汇总。"""
import sys, os, json, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, vh_lib as V
I0 = V.ref("energy_intake")
D = 65 * 365   # 35 到 100 岁
def run_plans(plans, step=7, outs=("survival_prob", "annual_hazard", "mortality_lnhr", "age_years", "body_weight", "bmi"), perturb=None):
    r = V.make_runner(plans, D, step=step, name="mort_eval")
    return {p["id"]: V.run(r, p["id"], D, step=step, outs=list(outs), perturb=perturb.get(p["id"]) if perturb else None) for p in plans}
def intake_path(rate=0.002):
    return [(y * 365, (y + 1) * 365 - 1, I0 * (1 - rate * y)) for y in range(65)]
def stats(o):
    age = o["age_years"]; S = o["survival_prob"]
    i79 = int(np.argmax(age >= 79.0))
    e = float(np.trapezoid(S, dx=7 / 365.25))   # 35 到 100 岁的期望存活年数
    return {"S79": float(S[i79]), "e35": e}
def run_all(extra=None, quit_age=None):
    segs = intake_path()
    plans = [{"id": "ref", "segs": {"energy_intake": segs}},
             {"id": "smk", "segs": {"energy_intake": segs, "smoking_cigs": [(0, D - 1, 20.0)]}}]
    pert = {"smk": {"smoke_hist": 20.0}}
    for qa in (35, 45, 55):
        d = int((qa - 35) * 365)
        plans.append({"id": f"q{qa}", "segs": {"energy_intake": segs, "smoking_cigs": [(0, d - 1, 20.0), (d, D - 1, 0.0)]}})
        pert[f"q{qa}"] = {"smoke_hist": 20.0}
    o = run_all_plans(plans, pert)
    res = {k: stats(v) for k, v in o.items()}
    return res, o
def run_all_plans(plans, pert):
    return run_plans(plans, perturb=pert)
if __name__ == "__main__":
    res, o = run_all()
    for k, v in res.items(): print(k, {a: round(b, 3) for a, b in v.items()})
    ref = res["ref"]
    print("吸烟存活比 S79 smk/ref", round(res["smk"]["S79"] / ref["S79"], 3), " 目标 0.43(Jha 0.26/0.61)")
    print("吸烟损失寿命 年", round(ref["e35"] - res["smk"]["e35"], 2), " 目标 大于 10")
    for qa in (35, 45, 55):
        print(f"{qa} 岁戒烟获得寿命 年", round(res[f"q{qa}"]["e35"] - res["smk"]["e35"], 2), " 目标 35岁约 10, 45 到 54 岁约 6")
    age = o["ref"]["age_years"]; 
    for y in (45, 55, 65, 75): 
        i = int(np.argmax(age >= y)); print("ref 年龄", y, "年风险率", round(float(o["ref"]["annual_hazard"][i]), 5), "lnHR", round(float(o["ref"]["mortality_lnhr"][i]), 3))
