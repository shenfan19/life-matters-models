# 虚拟人体现实度锚点回归测试

对 `models/references/medical/physiology/human_body` 的正式组件做 84 条文献共识区间的现实度检验，并提供女性参考个体的稳定性阶梯入口。

- 运行：`python -m pytest models/test_validation/human_body_realism -q`，需要引擎仓库，路径由环境变量 `LM_ENGINE_PATH` 给出，缺省取同级目录 `life-matters-reference-engine`。全套约 1.5 分钟。
- `anchors_spec.yaml`：锚点区间、来源与核实状态，核实状态分已核、部分核、方法判据、待核。
- `anchors_run.py`：对组件做扰动并输出每条锚点的数值，`vh_lib.py`、`mort_eval.py`、`mort_hr.py` 是它的辅助模块，场景写在 gitignored 的 `models/scenarios/medical/temp_vh_realism`。
- `test_anchors.py`：逐条比较。已核、部分核、方法判据的锚点超出区间即失败，待核锚点只告警，`KNOWN_DEVIATIONS` 里的已知偏离标为 xfail。
- `build_female_comp.py`：由正式组件生成女性参考个体的组件目录 `references/medical/physiology/temp_vh_comp_f/human_body`，再把环境变量 `LM_STAB_COMP_REL` 设为 `references/medical/physiology/temp_vh_comp_f/human_body`，用 `human_body_stability/human_body_stability_ladder.py run` 即可跑女性路径阶梯。

落入区间只说明量级可信，不等于校准完成。锚点既用于诊断也用于验收，独立检验点仅限规格里标注 batch 2 的六条和少数外部检验。
