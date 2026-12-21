# models/scenarios — 客观可用仿真场景库

## 定位

`scenarios/` 存放**客观可用、但尚未关联到具体论文的仿真场景**。

与 `papers/`（服务于某篇论文写作）和 `test_fixtures/`（测试仿真器功能）不同，`scenarios/` 是一个开放的场景候选库：每个场景本身可独立运行，描述一个真实或历史人物/群体在特定条件下的动力学过程，供后续论文、教学或案例研究挑选使用。

## 目录结构

```
medical/   医学健康相关场景（疾病管理、营养、运动等）
social/    社会/历史/人文相关场景（历史人物、群体事件等）
```

`medical/` 下的 `virtual_human_daily_2026.yaml` 与 `virtual_human_decade_weekly_2026.yaml` 是虚拟人体场景，导入 `references/medical/physiology/human_body/` 下的十五个组件文件。前者以一天为步长覆盖两年的十九个饮食、运动和疾病方案，后者以七天为步长覆盖十年的七个慢性病累积方案。`virtual_human_appetite_daily_2026.yaml` 在全身系统上加入可选的食欲与摄入调节组件，以反馈增益 0 和 1 成对比较睡眠不足、压力、限食执行程度和过量进食。`appetite_energy_regulation_subset_2026.yaml` 只导入摄入、消化、体成分、神经内分泌、睡眠压力和食欲六个文件，用于睡眠时长与压力负荷的剂量反应扫描。

## 内容可信度

本目录下的场景文件由 AI 大量辅助生成，大部分尚未经过相关领域专家核实，验证程度以每个文件 `metadata.ratings.confidence` 字段为准（0-1 连续量表，定义见 [`docs/authoring/ratings.md`](../../docs/authoring/ratings.md)），完整可信度边界见仓库根 README「内容可信度声明」一节。

每个模型文件都欢迎任何用户参与编辑、补充参数来源或修复问题。
