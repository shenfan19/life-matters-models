## Plan

- 来源：本案例是 S2 论文当前生效的支撑案例，§2.4/§3.4，消化科单科室深度演示，与主案例 MASLD-IR、内分泌科支撑案例 Bergman 并列。模型文件：`ibs_diet_sim.yaml`，三个优化场景文件 `ibs_diet_opt_symptom.yaml`、`ibs_diet_opt_microbiome.yaml`、`ibs_diet_opt_joint.yaml`，同目录，均未移动。
- 2026-09-07 发表前 model rev 校核触发两处修复：(1) T3 重新引入期与 T4 维持期 regimen 的 `date_range` 全程重叠，按引擎"重置后累加"语义相加，使维持期实际摄入量虚高，独立验证后 `symptom_optimized`/`joint_optimized` 分别从 226.91/227.06 改善为 195.28/193.12；一并补上 T1 限制期结束到 T3 重新引入期开始之间原本被清零的 7 天空档。T4 切换日本身是搜索变量，引擎不支持跨条目日期联动，完全消除重叠在当前引擎能力下不可行，最终数字以解码后重构的无重叠 regimen 独立 `--sim` 复核为准。(2) `gut_permeability` 此前是完全孤立的状态量，变量描述声称"与症状评分正相关"但从未被任何方程实际读取，也没有恢复力项；已补齐向 `symptom_score_dynamics`/`microbiome_stability_dynamics` 的耦合与自身的双向弛豫恢复项，验证确认该修复只影响无干预/标准干预两个固定对比基线，对三个已发表的优化方案数字无影响。均已用 `--sim`/`--opt` 验证，详见下方定量结果与 `ibs_diet_sim.yaml` 的 `metadata.todo`。
- 决策矛盾：低 FODMAP 三阶段方案，限制、重新引入、个体化维持，是当前证据等级最高的 IBS 饮食干预，但每阶段的最优持续时长和高压力状态下的调整策略缺乏量化指导。
- 引用溯源核查见同目录 `reference/ibs.bib`：8 条原有引用中 halmos2014/koloski2012/gibson2010/francis1997 核实无误，ford2018/camilleri2012/staudacher2012/moayyedi2020 四条均是作者与主题对口但期刊卷期页码查无实据的错配，已更正为核实到的真实文献；新增 peterson2014/li2013/singh2019/bischoff2014/staudacher2022 五条支撑 `gut_permeability` 耦合修复，均为方向性支撑、无可换算定量数值。
- 模型评分快照，0-1，`docs/authoring/ratings.md`，取自模型 YAML：
  - 技术类：variable 0.55，多条文献支撑机制方向但 `stress_symptom_coeff` 与两条新增通透性耦合系数均无可换算定量锚点；equation 0.55，2026-09-07 补齐 `gut_permeability` 与其余两条方程的耦合、修正其自身衰减项为双向弛豫；simulation 0.55；optimization 0.75，限制期压症状与损耗菌群多样性的双向权衡有 RCT 级证据支撑但需跨文献拼接
  - 非技术类：importance 0.5，支撑案例非旗舰；innovation 0.75，应激×消化跨域组合与 T4 阶段切换时机为新贡献；confidence 0.3
- 后续待办，不阻断本案例定稿：(1) T3/T4 重叠在 GA 搜索过程本身的架构性限制尚无根本解法，若未来引擎支持跨条目日期联动可重新评估；(2) `stress_symptom_coeff` 与两条新增通透性耦合系数若未来找到可换算的定量文献锚点，需重新标定；(3) `microbiome_stability` 目标本身的宽阔平台区，80 个个体全部收敛到 bounds 上界 1.5，是否需要收紧搜索空间以获得更细粒度的区分力，留待后续模型工程任务处理。

## 引言

`metadata.todo` 记录了一次针对 `work_pressure`/`stress_symptom_coeff` 标定的外部文献核验：三个优化前沿的症状评分普遍收窄在 227 到 240 这一区间，明显高于症状动力学恢复项天然拉向的稳态 50，指向工作压力这一外生不可控参数驱动的恶化项在当前标定下持续压过饮食侧的全部保护项。核验检索了 Koloski et al.（2012）的 12 年人群前瞻性研究，证实脑肠轴是双向机制，心理应激预测后续肠道症状，反之亦然，支持这条通路本身存在，但该研究未报告可直接换算为本模型 per-day 速率常数的定量效应量；进一步核对 Perceived Stress Scale 人群常模，0 到 40 分量表上 27 分以上为高应激，约 20% 职业人群报告应激水平很高或极高，本模型 `work_pressure=0.6`，换算约 24/40，落在中高应激区间，作为高压力工作者队列的均值参数属于合理区间，并非明显偏高的标定。核验结论是 `work_pressure` 的分布标定有人群常模支持，不构成标定偏高的证据，但 `stress_symptom_coeff` 把这一应激水平转化为症状评分点数的具体速率仍缺乏可换算的定量文献锚点，对应 `docs/authoring/ratings.md` 量表约 0.3 那一档，基本方向可信但存在开放的标定不确定性。这意味着"高压力工作者仅靠饮食干预无法达到缓解阈值 75"这一现象，既不能判定为已确认的标定错误，也不能作为已由文献定量证实的临床结论呈现，只能作为当前标定下的模型行为如实呈现。

## 科普问题陈述

肠易激综合征，IBS，全球患病率 10 到 15%，患者的症状由饮食和工作应激共同驱动：高 FODMAP 食物在肠道发酵产气直接触发症状，工作应激则通过脑肠轴起作用，但患者只能控制饮食这一个维度。低 FODMAP 三阶段方案已有循证支持，但重新引入期该多快、维持期目标量定多少、高压力状态下要不要额外收紧，指南没有给出量化答案。

## 联合优化问题陈述

模型耦合三条独立标定的日尺度动力学，均基于消化科循证饮食管理的既有证据改编：症状评分动态、肠道通透性动态、肠道菌群稳定性动态。三条动力学的特性如下：

- 症状评分动态：FODMAP 摄入的直接症状贡献取自 Halmos et al.（2014），工作压力经脑肠轴的加重效应取自 Koloski et al.（2012），肠道通透性升高部分对症状的额外贡献取自 Li et al.（2013）与 Singh et al.（2019）。
- 肠道通透性动态：高 FODMAP 升高通透性，低 FODMAP 与纤维促进恢复，机制来源取自 Camilleri & Lasch（2012），向基线的恢复力结构取自 Peterson & Artis（2014）。
- 肠道菌群稳定性动态：严格限制与过量摄入 FODMAP 均轻度损耗菌群多样性，呈 U 型关系，机制来源取自 Staudacher et al.（2014）与 Pittayanon et al.（2019），通透性升高部分对菌群的额外损耗取自 Bischoff et al.（2014），衰减项的双向弛豫结构取自 Staudacher et al.（2022）的长期随访证据。

优化问题联合三个目标，即最小化 24 周末症状评分、最大化 24 周末菌群稳定性、最大化消化道健康时长 `lm_score`；两条硬约束，即症状评分不超过 350 的中度以下阈值、可溶性纤维摄入不低于 5 克每日；自由决策变量为限制期 FODMAP 目标量、可溶性纤维摄入量、重新引入期的每周测试节奏、限制期到重新引入期的切换时机。

## 定性公式分析

`symptom_score_dynamics` 方程为

$$
\Delta S = \big(c_f\cdot F - 30\big)\cdot 0.1 + c_s\cdot P\cdot\Delta t - 0.4\max(0,10-F) - 0.3\cdot B - 0.05\max(0,S-50)\cdot\Delta t + c_p\max(0,\Pi-1.0)\cdot\Delta t
$$

其中 $S$ 为症状评分，$F$ 为 FODMAP 摄入量，$P$ 为工作压力，$B$ 为可溶性纤维摄入量，$\Pi$ 为肠道通透性，$c_p$ 为新增的通透性耦合系数。`microbiome_stability_dynamics` 方程为

$$
\Delta M = -k_d\max(0,8-F)\cdot\Delta t - 0.0006\max(0,F-20)\cdot\Delta t + 0.0005\min(B,12) - 0.003(M-1.0)\cdot\Delta t - c_m\max(0,\Pi-1.0)\cdot\Delta t
$$

其中 $M$ 为菌群稳定性，$c_m$ 为新增的通透性耦合系数。对 FODMAP 摄入量求偏导：

$$
\frac{\partial S}{\partial F} = 0.1c_f + 0.4\cdot\mathbb{1}[F<10] > 0 \text{ 恒成立}, \qquad \frac{\partial M}{\partial F} = \begin{cases} k_d>0 & F<8 \\ 0 & 8\le F\le 20 \\ -0.0006<0 & F>20\end{cases}
$$

两个偏导只在 FODMAP 低于 8 克每日这一区间符号相反：症状评分对 FODMAP 单调递增，越低的 FODMAP 总是越有利；菌群稳定性只有当 FODMAP 已经低于 8 克每日时，继续降低才开始损耗，8 到 20 克每日之间不受影响，真正的取舍只发生在搜索下界到 8 克每日之间这一窄区间。新增的通透性耦合项 $c_p\max(0,\Pi-1.0)$、$c_m\max(0,\Pi-1.0)$ 都是单侧的，仅当通透性高于基线 1.0 时才生效；在推向低 FODMAP、高纤维的积极干预下，通透性本身会低于基线，这两项耦合贡献恒为零，不改变上述核心权衡结构，只在无干预或标准干预这类通透性维持在基线以上的场景里，让症状评分与菌群损耗都额外增加一部分，方向与文献一致。翻译成不依赖优化理论的话，把限制期饮食压得更严格，在 8 克每日这条线以上对症状和菌群都没有坏处，一旦压过这条线，症状还会继续变好，但代价是菌群开始被牺牲；真正的取舍窄，且积极干预下这条取舍不会被通透性机制进一步放大或抵消。因此可以预期，仅最小化症状评分的单目标场景应把限制期 FODMAP 推到搜索下界，联合优化的帕累托前沿应呈现一条局限在搜索下界到约 8 克每日之间的真实权衡曲线，且这条权衡曲线的具体位置不会因为本次新增的通透性耦合而改变。

## 定量优化仿真

2026-09-07 两处修复后，用 `--opt` 重新跑通三个场景并独立 `--sim` 复核：

**表. 三方案代表解，24 周末，5 次 Monte Carlo 均值**

| 方案 | FODMAP限制期 g/day | 独立复核症状评分 | 菌群稳定性 |
|---|---|---|---|
| 仅最小化症状评分 | 8.69 | 195.28 | — |
| 仅最大化菌群稳定性 | 10.74 | 212.29 | 1.5 |
| 联合优化前沿中位解 | 8.73 | 193.12 | 1.5 |

菌群稳定性单目标场景 80 个个体全部收敛到 bounds 上界 1.5，是该目标本身对输入不敏感、存在宽阔平台区的表现，历史上已多次确认这一轴对 Monte Carlo 噪声不敏感。联合优化前沿修复后从 18 解收窄为 7 个非支配解，raw 报告的症状评分跨度从修复前 0.38 宽大幅扩展为看似 43 宽，但独立复核前沿最优、最差、中位三点后，三者收敛到统计不可区分的独立均值，196.72、200.91、193.12，判定这次"变宽"本身也是 NSGA-II 深处已知的噪声选择偏差产物，不是被 regimen 叠加 bug 掩盖的真实权衡重新显现。

## 定性定量对照

第 6 步预测真正的取舍只发生在 FODMAP 摄入低于 8 克每日这一窄区间，且通透性耦合修复不改变这条权衡曲线的位置，这一预测与实际输出基本一致：三个方案的限制期 FODMAP 目标量，8.69、8.73、10.74，均落在这一窄区间附近，菌群稳定性单目标解主动选用了更高的限制期摄入量，10.74，对应偏离 8 克这条线更远、更保守地避免菌群损耗。三个方案之间的症状评分差异，195.28、193.12、212.29，是配对随机种子下由各自 regimen 结构直接决定的机制性差异，符合预期；但联合优化前沿本身的"细粒度区分力"这一问题，第 6 步的推导没有预判到会受 NSGA-II 噪声选择偏差干扰，这是本次修复过程中意外发现的独立现象，不属于方程结构预测的范围。

## 局限

- IBS 症状评分，IBS-SSS，受安慰剂效应影响约 20 到 30%，模型未建模；肠道菌群多样性指数为简化聚合量，未区分具体菌种；个体 FODMAP 耐受性差异显著，需个体化校准。
- `stress_symptom_coeff` 把工作压力应激水平转化为症状评分点数的具体速率缺乏可换算的定量文献锚点，是标定选择而非文献确证的数值，"高压力工作者仅靠饮食干预无法达到缓解阈值"这一发现因此依赖该标定，不构成独立于标定的临床结论。
- T3 重新引入期与 T4 维持期切换时机之间的 regimen 重叠，由于 T4 切换日本身是搜索变量、引擎不支持跨条目日期联动，在 GA 搜索过程本身无法完全消除，只能收紧 T3 静态终点作为受控折衷，最终数字依赖解码后重构无重叠 regimen 的独立 `--sim` 复核，不是 opt 内部报告的直接结果。
- 新增的 `permeability_symptom_coeff`（3.0 AU/day）与 `permeability_microbiome_coeff`（0.001/day）两条耦合系数，以及沿用原速率数值的 `permeability_recovery_rate`/`microbiome_decline_rate` 双向弛豫形式，均为方向性文献支撑、手工标定，无可换算的定量文献锚点，与既有 `stress_symptom_coeff` 同一类局限。
- 联合优化前沿的细粒度宽度已确认主要是 `optimization.mc.runs=5` 引入的噪声选择偏差，不是模型机制本身的真实区分力，报告任何前沿宽度数字时都应优先信任独立 `--sim` 复核而非 opt 内部报告。

## 参考文献

- Halmos EP, Power VA, Shepherd SJ, Gibson PR, Muir JG (2014). A diet low in FODMAPs reduces symptoms of irritable bowel syndrome. *Gastroenterology*, 146(1), 67-75.
- Koloski NA, Jones M, Kalantar J, Weltman M, Zaguirre J, Talley NJ (2012). The brain-gut pathway in functional gastrointestinal disorders is bidirectional: a 12-year prospective population-based study. *Gut*, 61(9), 1284-1290.
- Gibson PR, Shepherd SJ (2010). Evidence-based dietary management of functional gastrointestinal symptoms: The FODMAP approach. *Journal of Gastroenterology and Hepatology*, 25(2), 252-258.
- Staudacher HM, Irving PM, Lomer MCE, Whelan K (2014). Mechanisms and efficacy of dietary FODMAP restriction in IBS. *Nature Reviews Gastroenterology & Hepatology*, 11(4), 256-266.
- Pittayanon R, Lau JT, Yuan Y, Leontiadis GI, Tse F, Surette M, Moayyedi P (2019). Gut Microbiota in Patients With Irritable Bowel Syndrome, A Systematic Review. *Gastroenterology*, 157(1), 97-108.
- Camilleri M, Lasch K (2012). Irritable bowel syndrome: methods, mechanisms, and pathophysiology. The confluence of increased permeability, inflammation, and pain in irritable bowel syndrome. *American Journal of Physiology-Gastrointestinal and Liver Physiology*, 303, G775-G785.
- Francis CY, Morris J, Whorwell PJ (1997). The irritable bowel severity scoring system: a simple method of monitoring irritable bowel syndrome and its progress. *Alimentary Pharmacology and Therapeutics*, 11(2), 395-402.
- Peterson LW, Artis D (2014). Intestinal epithelial cells: regulators of barrier function and immune homeostasis. *Nature Reviews Immunology*, 14(3), 141-153.
- Li X et al. (2013). Combat-training increases intestinal permeability, immune activation and gastrointestinal symptoms in soldiers. *Alimentary Pharmacology and Therapeutics*, 37(8), 799-809.
- Singh P et al. (2019). Serum zonulin is elevated in IBS and correlates with stool frequency in IBS-D. *United European Gastroenterology Journal*, 7(5), 709-715.
- Bischoff SC et al. (2014). Intestinal permeability, a new target for disease prevention and therapy. *BMC Gastroenterology*, 14, 189.
- Staudacher HM et al. (2022). Long-term personalized low FODMAP diet improves symptoms and maintains luminal Bifidobacteria abundance in irritable bowel syndrome. *Neurogastroenterology & Motility*, 34, e14241.

## Archive

完整引用溯源表见同目录 `reference/ibs.bib`，含 `locus`、`claim`、`reliance`、`attestation`、`provenance` 五个字段，可在 JabRef 中逐条核对。
