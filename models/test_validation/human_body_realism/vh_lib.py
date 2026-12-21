"""现实度锚点的公用函数：按输入时间表运行全身，返回各状态量时间序列。
组件目录由环境变量 LM_STAB_COMP_REL 切换，默认是正式的 human_body 目录；场景写在 gitignored 的 temp_vh_realism 里。"""
import os, sys, pathlib
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ENG = pathlib.Path(os.environ.get("LM_ENGINE_PATH") or HERE.parents[3] / "life-matters-reference-engine")
LAD = HERE.parent / "human_body_stability"
sys.path.insert(0, str(ENG)); sys.path.insert(0, str(LAD))
import human_body_stability_ladder as L  # noqa: E402

docs, owner, info = L.load_registry()
S_ALL = tuple(k for k in L.ORDER if k not in ("appetite", "disease"))
WORK = L.models_dir() / "scenarios/medical/temp_vh_realism"
WORK.mkdir(parents=True, exist_ok=True)
STATES = L.state_vars(docs, S_ALL)

def ref(v):
    return L.input_ref(info, owner, v)

def make_runner(plans, days, step=1, S=S_ALL, name="vh_iter"):
    """plans: [{'id':..., 'segs': {var: [(d0, d1, value), ...]}}]"""
    d = L.scenario_dict(docs, info, owner, S, [dict(p, kind="x") for p in plans], step, days, name)
    p = WORK / f"{name}.yaml"
    L.dump_yaml(d, p)
    return L.Runner(p)

def run(runner, plan_id, days, step=1, outs=None, perturb=None):
    outs = outs or STATES
    arr = runner.run(plan_id, days // step, outs, perturb=perturb)
    return {o: arr[:, i] for i, o in enumerate(outs)}


FEMALE_INIT = {
    "fat_mass": 22.0, "lean_mass": 41.0, "fat_mass_setpoint": 22.0, "visceral_fat_kg": 1.2, "muscle_fraction": 0.50,
    "muscle_fraction_seen": 0.50, "vo2max_abs": 2.28, "vo2max_target": 2.28, "hemoglobin": 13.5, "ferritin": 45.0,
    "gfr": 98.0, "gfr_effective": 98.0, "serum_creatinine": 0.75, "uric_acid": 4.5, "leptin": 19.0, "hdl_c": 58.0,
    "systolic_bp": 114.0, "bone_density": 1.08, "height_m": 1.64, "muscle_mass": 20.5, "muscle_strength": 1.0,
    "iron_deficit_mg": 0.0, "iron_store_mg": 8.0 * 44.0,
}
