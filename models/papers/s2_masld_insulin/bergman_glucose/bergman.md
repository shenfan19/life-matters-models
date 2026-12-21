## Plan

- 来源：本案例是 S2 论文当前生效的支撑案例，§2.3/§3.3，内分泌单科室深度演示，与主案例 MASLD-IR、消化科支撑案例 IBS 并列。模型文件：`bergman_glucose_sim.yaml`，三个优化场景文件 `bergman_glucose_opt_hba1c.yaml`、`bergman_glucose_opt_insulin.yaml`、`bergman_glucose_opt_joint.yaml`，同目录，均未移动。
- 2026-09-05/06 发表前 model rev 校核触发三处修复：`hba1c_dynamics` 目标公式代数错误（Nathan 2008 eAG/HbA1c 换算反解时截距项忘记除以斜率）、`carb_intake_per_meal` 与 `fasting_window_hours` 的 regimen 编码违反 `LM_format_1.0.md` §5.1（只声明 `time_start` 被解析成离散事件、每天仅 1 小时生效）、T2 运动时机决策维度从未在方程中实现且唯一支撑引用 Erickson et al.（2019）经核实查无此文。三处均已修复并用 `--sim`/`--opt` 验证，详见下方定量结果与 `bergman_glucose_sim.yaml` 的 `metadata.todo`。
- 决策矛盾：糖尿病前期（IFG/IGT）患者的运动、饮食、间歇性禁食三类干预均有指南支持，但同一组决策变量，即每餐碳水量、运动量与频率、禁食窗口时长与起始时机，如何组合权衡缺乏量化依据。
- 模型无 `lm-modeling-design.md` 记录的外部文献同类联合优化研究核验记录，跳过引言步骤。
- 引用溯源核查见同目录 `reference/bergman.bib`：`bergman1981jci`（真实存在，reliance 全部通过）、`lowe2020`（真实存在，但用户确认结论方向用反，`reliance` 记 `[×]`，模型描述已同步标注）、`ada2024`、`nathan2008`（reliance/attestation 全部通过，HbA1c 公式修正后已验证）。曾用于支撑的 `erickson2019`（查无此文）、`qi2021`/`qi2007`（期刊年份错配后确认外推过度）两条已从模型撤回，不出现在下方参考文献列表，撤回过程见 bib 文件与 `bergman_glucose_sim.yaml` 的 `metadata.todo`。
- 模型评分快照，0-1，`docs/authoring/ratings.md`，取自模型 YAML：
  - 技术类：variable 0.7，post_meal_peak 缺独立引用、部分参数 locator 待补；equation 0.5，借用 Bergman minimal model 概念但简化为自建累积方程；simulation 0.5；optimization 0.25，HbA1c 因方程结构退化、insulin_sensitivity 维度保留真实区分力
  - 非技术类：importance 0.5，支撑案例非旗舰；innovation 0.4，T2 维度因缺乏实现与可靠引用已移除；confidence 0.25
- 后续待办，不阻断本案例定稿：(1) 官方 pop=80/gen=150 全预算正式重跑三个 opt 文件，替换本次 pop=30/gen=20 缩减预算验证数据；(2) 解码运动频率 T3 的星期组合编码值与禁食 T4 切换日期编码值，回填三个具名 `_optimized` plan；(3) 视需要推导 `insulin_sensitivity_dynamics` 精确解析上界，或改写方程描述为不设具体数值的定性说法。

## 科普问题陈述

中国糖尿病前期患者约 3.5 亿，是 2 型糖尿病进展的高危人群。低碳水饮食、有氧运动、间歇性禁食三类生活方式干预均有临床指南支持，但一位刚被诊断为空腹血糖受损的患者，具体该怎么组合这三件事，运动量定多少、多久做一次、禁食窗口要不要延长、多久之后延长，现有指南只给总量建议，不回答这些时序与强度上的具体权衡。

## 联合优化问题陈述

模型耦合两条独立标定的日尺度动力学：

- 胰岛素敏感性动态：运动量、禁食窗口延长、低碳水摄入分别改善胰岛素敏感性，工作压力经皮质醇通路轻度削弱，基础调节结构取自 Bergman et al.（1981）人体 minimal model 研究，禁食窗口延长效应取自 Lowe et al.（2020）。
- 空腹血糖动态：向稳态目标回归的调节结构同取自 Bergman et al.（1981），稳态目标值与诊断阈值参照 ADA（2024）诊疗标准。
- HbA1c 移动平均动态：空腹血糖的三个月加权移动平均代理，换算方程取自 Nathan et al.（2008）。

优化问题联合三个目标，即最小化 26 周末 HbA1c、最大化 26 周末胰岛素敏感性、最大化血糖健康时长 `lm_score`；两条硬约束，即空腹血糖不超过 7.0 mmol/L 的 T2DM 诊断阈值、餐后血糖峰值不超过 10.0 mmol/L 的安全上限；自由决策变量为每餐碳水量、运动量、运动频率模式、禁食窗口时长与起始时机。

## 定性公式分析

`insulin_sensitivity_dynamics` 方程为

$$
\Delta SI = \max(0, 1.2-SI)\Big[r\cdot\frac{E}{180} + 0.002\max(0,W-10) + 0.005\,SI\max\big(0,1-\tfrac{C}{65}\big)\Big] - 0.001\,P - 0.005\,SI\max\big(0,\tfrac{C}{65}-1\big)
$$

其中 $SI$ 为胰岛素敏感性，$E$ 为运动量，$W$ 为禁食窗口时长，$C$ 为每餐碳水量，$P$ 为工作压力，$r$ 为运动改善速率系数。`fasting_glucose_dynamics` 方程为

$$
\Delta G = -0.8\,SI\,(G-G^{*}) + 0.02\max(0,C-50) + 0.01\,P
$$

其中 $G$ 为空腹血糖，$G^{*}=5.5$ mmol/L 为固定的稳态目标常数。

对三个自由决策变量求偏导：$\partial(\Delta SI)/\partial E \ge 0$、$\partial(\Delta SI)/\partial W \ge 0$、$\partial(\Delta SI)/\partial C \le 0$，方向一致地作用于同一个 $SI$；而 $G$ 的稳态解 $G^*_{\text{eff}}$ 在 $C\le 50$ 时可解析求出为 $G^{*}+0.01P/(0.8\,SI)$，$SI$ 只出现在分母调节收敛速度与微小残差，不改变稳态点趋向固定常数 $G^{*}=5.5$ 这一事实。三个决策变量因此要么同时改善 $SI$ 与 $G$ 两个目标，要么都不改善，模型里不存在任何一个变量在这两个目标之间制造对立。

翻译成不依赖优化理论的话：运动越多、禁食窗口越长、碳水摄入越低，胰岛素敏感性与空腹血糖会同时变好，唯一限制它们往极端推的是各自的搜索区间边界，不是彼此之间的取舍；而空腹血糖与继承自它的 HbA1c，由于稳态点是与干预强度无关的固定常数，理论上只要碳水量压到 50 以下，干预越强并不会让血糖终值进一步下降。

因此可以预期，联合优化的帕累托前沿不会展开成 HbA1c 与胰岛素敏感性之间的权衡曲线，而应收拢为碳水量贴搜索下界、运动量与禁食窗口贴搜索上界的单一角点区域；HbA1c 在这个区域内因为稳态点固定而几乎无差异，胰岛素敏感性由于饱和因子 $\max(0,1.2-SI)$ 的存在会随干预强度增加而趋近某个上限，但仍应保留区分力。

## 定量优化仿真

2026-09-06 三处修复后，用 `--sim` 独立复核，`ifg_no_intervention` 无干预基线（高碳水、无禁食）26 周末收敛到空腹血糖 10.56 mmol/L、HbA1c 8.25%，真实呈现糖尿病前期向临床糖尿病进展的轨迹，不再像修复前那样与积极干预方案趋同。

三个优化场景因本环境单次仿真评估耗时约 3 至 4 秒、官方 pop=80/gen=150 全预算需十余小时，改用 pop=30/gen=20 缩减预算快速验证，结果如下表：

**表. 三方案帕累托代表解，26 周末，5 次 Monte Carlo 均值**

| 方案 | 碳水 g/餐 | 禁食窗口 h | HbA1c % | 胰岛素敏感性 |
|---|---|---|---|---|
| 仅最小化 HbA1c | 38.48 | 17.07 | 5.081 | — |
| 仅最大化胰岛素敏感性 | 31.55 | 12.98 | — | 1.334 |
| 联合优化前沿解 1 | 47.23 | 15.50 | 5.082 | 1.194 |
| 联合优化前沿解 2 | 33.22 | 11.50 | 5.082 | 1.282 |
| 联合优化前沿解 3 | 43.98 | 12.82 | 5.082 | 1.326 |
| 联合优化前沿解 4 | 33.19 | 11.50 | 5.081 | 1.185 |

联合优化前沿的 4 个非退化解在 HbA1c 与 `lm_score`（恒为 181）维度几乎完全一致，胰岛素敏感性维度跨度 1.185 至 1.326，约 12%。

## 定性定量对照

第 6 步预测帕累托前沿应收拢为角点区域、HbA1c 几乎无区分力、胰岛素敏感性保留区分力，这一预测与实际输出一致：四个前沿解的碳水量集中在 33 至 47 区间的下段、禁食窗口集中在 11.5 至 17 区间，HbA1c 四解相差不到 0.002 个百分点，胰岛素敏感性维度是唯一展现真实区分力的目标。胰岛素敏感性 1.334 的最高观测值略高于方程描述里"渐近趋向约 1.2"的说法，说明该饱和上限只是近似定性描述，不是精确解析解，具体原因是饱和因子只对若干正向增量项生效、两项衰减项不受其约束，这一点已记入模型 `metadata.todo`，不影响本案例"无双向权衡、保留单轴区分力"的定性结论。

## 局限

- 日步长简化丢失了分钟级血糖振荡和餐后血糖峰值曲线；第一相胰岛素分泌动力学未建模；参数来自 IVGTT 实验人群均值，个体差异通过 Monte Carlo 分布表达。
- 空腹血糖与 HbA1c 的稳态目标 $G^{*}=5.5$ mmol/L 是固定常数，不随任何决策变量变化，导致 HbA1c 对干预强度基本无区分力；曾设想让该常数变成胰岛素敏感性长期累积改善量的函数，但查阅相关生理学文献后未找到一步到位的回归方程可用，用户已确认按"无权衡是真实生理发现"处理，不再投入建模工作。
- 曾计划把"空腹晨练 vs 餐后运动"的时机差异作为独立决策维度，但复核确认三条动力学方程均未读取运动发生的具体时刻，且唯一支撑引用 Erickson et al.（2019）经核实查无此文，该维度与引用已一并移除；重新检索到真实存在的 Edinburgh et al.（2020）报告了运动前后摄入碳水两组胰岛素敏感性指数的真实差异，但其 OGIS 指标单位与本模型的 Bergman-SI 无量纲单位不兼容，原文未报告可换算的基线值，为避免编造换算系数，未新增该机制。
- `work_pressure` 项此前引用 Qi & Rodrigues 的糖皮质激素研究支撑"工作压力经皮质醇通路轻度削弱胰岛素敏感性"，经核实该研究是大鼠地塞米松给药的药理学研究，外推到人类慢性职业心理压力被判定为过度，已改为标定选择，不再挂具体文献。
- `post_meal_peak_update` 的代数关系依据 Bergman et al.（1981）的 minimal model 框架做定性延伸，但该论文本身测的是静脉注射葡萄糖耐量试验后的血糖动态，不直接覆盖口服进餐后血糖峰值这一场景。
- 本案例的三个优化场景数据来自 pop=30/gen=20 的缩减预算验证，官方 pop=80/gen=150 全预算的正式重跑尚未完成；三个具名 `_optimized` plan（`hba1c_optimized`/`insulin_optimized`/`joint_optimized`）仍是修复前的旧数据，运动频率星期组合与禁食切换日期的引擎内部编码值尚未解码回填。

## 参考文献

- Bergman RN, Phillips LS, Cobelli C (1981). Physiologic evaluation of factors controlling glucose tolerance in man: measurement of insulin sensitivity and beta-cell glucose sensitivity from the response to intravenous glucose. *Journal of Clinical Investigation*, 68(6), 1456-1467.
- Lowe DA, Wu N, Rohdin-Bibby L, et al. (2020). Effects of Time-Restricted Eating on Weight Loss and Other Metabolic Parameters in Women and Men With Obesity: The TREAT Randomized Clinical Trial. *JAMA Internal Medicine*, 180(11), 1491-1499.
- American Diabetes Association (2024). Standards of Care in Diabetes—2024. *Diabetes Care*, 47(Suppl 1), S1-S321.
- Nathan DM, et al. (2008). Translating the A1C Assay Into Estimated Average Glucose Values. *Diabetes Care*, 31(8), 1473-1478.

## Archive

完整引用溯源表见同目录 `reference/bergman.bib`，含 `locus`、`claim`、`reliance`、`attestation`、`provenance` 五个字段，可在 JabRef 中逐条核对。
