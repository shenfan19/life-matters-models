"""现实度锚点回归测试：对正式 human_body 组件跑 anchors_run.py，逐条与 anchors_spec.yaml 的区间比较。

用法（需要引擎仓库，路径由 LM_ENGINE_PATH 或同级目录 life-matters-reference-engine 给出）：
    python -m pytest models/test_validation/human_body_realism -q

判定规则：
    核实状态为已核、部分核、方法判据的锚点，超出区间即失败。
    核实状态为待核的锚点，超出区间只告警，因为区间本身来自未检索核对的常识量级。
    KNOWN_DEVIATIONS 里的锚点是已记录的偏离，超出区间标为 xfail，回到区间内时提示可以移出此表。
落入区间只说明量级可信，不等于校准完成。
"""
import json
import pathlib
import subprocess
import sys
import warnings

import pytest
import yaml

HERE = pathlib.Path(__file__).resolve().parent

KNOWN_DEVIATIONS = {
    "M15": "不运动的肥胖者与活跃的正常体重者的期望寿命差约 17 年，Moore 2012 为 7.2 年，"
           "久坐肥胖人设在确定性模拟里同时进入血压、糖耐量、滤过率与体能下降四条通路，联合时被放大。",
}

SPEC = yaml.safe_load((HERE / "anchors_spec.yaml").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def results(tmp_path_factory):
    out = tmp_path_factory.mktemp("anchors") / "result.json"
    subprocess.run([sys.executable, str(HERE / "anchors_run.py"), str(out)], check=True)
    return json.loads(out.read_text(encoding="utf-8"))


def test_spec_ids_unique():
    ids = [a["id"] for a in SPEC]
    assert len(ids) == len(set(ids))


def test_every_anchor_has_a_result(results):
    missing = [a["id"] for a in SPEC if a["id"] not in results]
    assert not missing, f"规格里有但 anchors_run.py 没有算出的锚点：{missing}"


@pytest.mark.parametrize("anchor", SPEC, ids=[a["id"] for a in SPEC])
def test_anchor_in_range(anchor, results):
    v = results[anchor["id"]]
    inside = anchor["lo"] <= v <= anchor["hi"]
    msg = f'{anchor["id"]} {anchor["text"]}：{v:.4g}，区间 {anchor["lo"]} 至 {anchor["hi"]} {anchor["unit"]}'
    if inside:
        if anchor["id"] in KNOWN_DEVIATIONS:
            warnings.warn(f'{anchor["id"]} 已回到区间内，可以从 KNOWN_DEVIATIONS 移出')
        return
    if anchor["id"] in KNOWN_DEVIATIONS:
        pytest.xfail(f"{msg}。已知偏离：{KNOWN_DEVIATIONS[anchor['id']]}")
    if anchor["verified"] == "待核":
        warnings.warn(f"待核锚点超出区间，只告警。{msg}")
        return
    pytest.fail(msg)
