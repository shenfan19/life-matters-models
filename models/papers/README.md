# models/papers — 论文专用仿真场景

## 定位

`papers/` 存放**与具体学术论文对应的正式仿真场景**（撰写中或已发表），用于复现论文数值、执行对照实验、生成 Pareto 前沿图。

每个场景文件经过文献参数校准，包含完整的 MC 和 Opt 配置，可复现论文中报告的定量结果。

与 `scenarios/`（客观可用、但尚未关联具体论文的仿真）和 `test/`（仿真器功能测试用例）不同，`papers/` 下的文件直接服务于某一篇论文的写作与审稿。

每个模型文件都欢迎任何用户参与编辑、补充参数来源或修复问题。

## 验证要求

每个场景须通过对应层级的验证协议（层1解析解、层2文献效应量、层3可行域/Pareto结构），协议与执行记录见 [`test_validation/validation_report.md`](../test_validation/validation_report.md)，测试用例见 [`test_fixtures/`](../test_fixtures/)。
