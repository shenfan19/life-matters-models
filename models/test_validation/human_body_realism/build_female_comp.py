"""由正式组件生成女性参考个体的组件目录：初值改为女性参考，sex_female 与摄入默认值改为女性。
用来把稳定性阶梯用在女性路径上。输出目录 models/references/medical/physiology/temp_vh_comp_f/human_body，gitignored。
用法：python models/test_validation/human_body_realism/build_female_comp.py
然后 LM_STAB_COMP_REL=references/medical/physiology/temp_vh_comp_f/human_body 运行 human_body_stability_ladder.py。
"""
import pathlib
import re
import shutil
import sys

BASE = pathlib.Path(__file__).resolve().parents[2] / "references/medical/physiology"
SRC = BASE / "human_body"
DST = BASE / "temp_vh_comp_f/human_body"

VALUES = {
    "fat_mass": 22.0, "lean_mass": 41.0, "fat_mass_setpoint": 22.0, "visceral_fat_kg": 1.2, "muscle_fraction": 0.50,
    "muscle_fraction_seen": 0.50, "vo2max_abs": 2.28, "vo2max_target": 2.28, "hemoglobin": 13.5, "ferritin": 45.0,
    "gfr": 98.0, "gfr_effective": 98.0, "serum_creatinine": 0.75, "uric_acid": 4.5, "leptin": 19.0, "hdl_c": 58.0,
    "systolic_bp": 114.0, "bone_density": 1.08, "height_m": 1.64, "muscle_mass": 20.5, "muscle_strength": 1.0,
    "iron_store_mg": 352.0, "sex_female": 1.0, "energy_intake": 2100.0, "body_weight": 65.0,
}


def set_value(text, var, val):
    pat = re.compile(r"(\n  %s:\n(?:    .*\n)*?    value: )([^\n]+)" % re.escape(var))
    m = pat.search(text)
    if not m:
        return text, False
    return text[:m.start(2)] + repr(float(val)) + text[m.end(2):], True


def main():
    if DST.parent.exists():
        for f in DST.rglob("*"):
            if f.is_file():
                f.unlink()
    shutil.copytree(SRC, DST, dirs_exist_ok=True)
    done = set()
    for f in sorted(DST.glob("*_2026.yaml")):
        t = f.read_text(encoding="utf-8")
        for v, val in VALUES.items():
            t, ok = set_value(t, v, val)
            if ok:
                done.add(v)
        f.write_text(t, encoding="utf-8", newline="\n")
    print("设置了", len(done), "个变量，缺", sorted(set(VALUES) - done))


if __name__ == "__main__":
    main()
