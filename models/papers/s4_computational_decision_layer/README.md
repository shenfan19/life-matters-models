# S4 模型文件夹状态说明

对应论文：S4 论文 §3.3（三个应用案例：政策-临床-医院三条路径）。

本文件记录三个案例模型文件夹当前的计算状态，供后续复查和推进工作参考。**最近一次核对：2026-07-07**（见下）。

---

## 总体状态（2026-07-07 核对）

三个案例的 `*_opt_joint.yaml`（联合优化，对应论文正文报告的具体数字）均已重新跑通，`optimization.results` 已写回最新结果：

| 案例 | 文件夹 | 联合优化文件 | 复现状态 | 与论文数字吻合度 |
|---|---|---|---|---|
| 一：钠摄入-生活方式血压代偿 | `sodium_lifestyle_bp/` | `sodium_lifestyle_bp_opt_joint.yaml` | ✅ 已复现（2026-07-07） | 完全吻合 |
| 二：高血压合并痛风联合给药 | `hypertension_gout/` | `hypertension_gout_opt_joint.yaml` | ✅ 已复现（2026-07-07） | UA 区间吻合；`n_solutions`/`lm_score`/热量缺口范围与旧文本不符，论文正文已按本次结果订正 |
| 三：产后喂养节律与母亲恢复 | `postpartum_recovery/` | `postpartum_recovery_opt_joint.yaml` | ✅ 已复现（2026-07-07） | 完全吻合（收敛单点结论不变） |

三者均使用模型文件当前保存的**验证性搜索预算**（非历史完整预算），详见各案例小节。

---

## 案例一：sodium_lifestyle_bp/

- **联合优化** `sodium_lifestyle_bp_opt_joint.yaml`：2026-07-07 用当前配置（种群 20、20 代，`mc.runs=1`）重新跑通，20 个非支配解，SBP 100.0–119.9 mmHg、运动负担 3,946.4–26,331.3 MET-h，比值约 6.7 倍——与论文正文数字完全吻合。原 2026-06-15 的 79 解前沿（建立在已修复的瞬时摄入/出汗脉冲不同步 bug 之上）保留在 `optimization.results.historical_stale_from_2026-06-15` 存档，不应再引用。
- **单目标场景** `sodium_lifestyle_bp_opt_sbp.yaml` / `sodium_lifestyle_bp_opt_exercise.yaml`：2026-06-25 拆分新增，**尚未跑过**（`optimization.results.status` 仍是"未运行"）。跑通后可与联合优化对比，补充论文提到的"单目标 vs 联合"证据线。
- **仍待办**：
  - 全预算重跑（种群 80、150 代、`mc.runs=5`，历史配置）确认前沿端点精确数值——目前只验证了小预算下权衡结构（连续、单调）成立。
  - `k_na_clearance`（净钠盈余衰减半衰期 16.6h）为标定选择，非直接文献测量值，待补 `TODO:SOURCE`。

## 案例二：hypertension_gout/

- **联合优化** `hypertension_gout_opt_joint.yaml`：2026-07-07 用当前配置（种群 60、80 代）重新跑通，60 个非劣解，UA 295.73–296.73 µmol/L、body_weight 68.5–71.4 kg、lm_score 73.96–152.54 天。UA 区间与论文原文吻合；但原文"21 个非劣解""lm_score 76.5–152.5 天""热量缺口 553–686 kcal/天"这三处具体数字与本次可复现结果不符，**论文正文已订正**为"60 个非劣解""74.0–152.5 天""577–700 kcal/天"。原两段更早的历史结果（PK 修复前）保留在 `historical_stale_from_hypertension_gout` / `historical_stale_from_hypertension_gout_3obj` 存档。
- **⚠️ 待你决定**：论文正文里"三目标扩展版本（加入体重作为第三目标）...完全退化为单点...不再报告该扩展版本的结果"这段历史footnote，与当前 `hypertension_gout_opt_joint.yaml`（已合并原 3obj 文件、本身就是三目标）的实际行为**不一致**——本次重新求解显示 body_weight 有真实分布（68.5–71.4 kg），并未退化为单点。也就是说正文当前报告的前沿本来就已经是这个"三目标"版本，这段footnote 读起来像在说一个已经不存在的独立实验。已在论文里加了排查记录标注（`c_paper_s4.md` §3.3 案例二段落下方），需要你决定是删掉这段footnote、还是改写成"体重维度已包含在当前前沿里"。
- **单学科场景** `hypertension_gout_opt_uricacid.yaml` / `hypertension_gout_opt_weight.yaml`：**尚未跑过**，跑通后可与联合场景对比验证"减重 vs 控尿酸"权衡是否在单学科极值之间。
- **仍待办**：
  - 全预算重跑（种群 100、200 代，历史配置）确认前沿端点精确数值。
  - 血压的时间药理学（给药时机）机制尚未实现，当前血压仅作硬约束不参与优化目标。

## 案例三：postpartum_recovery/

- **联合优化** `postpartum_recovery_opt_joint.yaml`：2026-07-07 用当前配置（种群 60、100 代——注意：论文正文此前误写成"80 代"，已订正为"100 代"，与模型文件实际配置一致）重新跑通，60 个候选解从第 2 代起即全部收敛于同一点（lm_baby_nutrition=7.0、lm_mother_wellbeing=165.92、physical_strength=1.0）。这确认了修复 sleep_debt_dynamics ×24 倍放大 bug 之后，"无真实 Pareto 权衡"这一结构性发现依然成立——不是该 bug 的副产物。原 2026-06-16 的历史结果（bug 修复前）保留在 `historical_stale` 存档。
- **单学科场景** `postpartum_recovery_opt_babynutrition.yaml` / `postpartum_recovery_opt_motherwellbeing.yaml`：**尚未跑过**，跑通后可与联合场景交叉验证"无权衡"诊断（若两个单学科最优也收敛到同一点，进一步支持该诊断）。
- **仍待办**：无需全预算重跑（当前种群/代数已与历史配置一致）；睡眠碎片化间接路径的折损系数（0.4）为标定选择，待后续精化依据。

---

## 下次复查时的建议顺序

1. 先处理案例二的"三目标退化"footnote 决策（上面标 ⚠️ 的部分）——这是内容判断，不是计算任务。
2. 跑通 6 个单学科/单目标分场景文件（各案例都还差 2 个），补充论文提到的对比表/交叉验证。
3. 三个案例的全预算重跑（案例一、二各有明确的历史配置数字；案例三不需要）。
4. 全预算重跑完成后，再次核对论文正文数字是否随预算增大发生有意义的变化，若有变化需再次更新 `optimization.results` 和论文正文。

`ckd_protein_pareto/` 文件夹为空，与本论文三个案例无关（属于 Paper 1/S1 的 CKD 案例，不在此说明范围内）。
