# 虚拟人体仿真报告

本目录汇总虚拟人体仿真的开发状态。虚拟人体由一个输入层文件和十四个人体系统组件，加一个可选的食欲组件构成，所有组件共用同一变量命名空间，直接读取彼此状态，导入到同一个场景文件后即可联合推进。本目录回答四个问题，即每个系统能在什么输入范围内工作，哪些系统可以组合，组合后与全系统是否一致，以及已设置好的仿真场景如何重新运行并解释曲线。

所有组件与场景的评分中 `reviewed` 均为 false，系数为方向依据文献、幅度未校准的经验取值，本目录的数字只用于方案之间的相对比较，不是对个体的预测。

## 结论摘要

- 十五个系统组件合计 140 个状态变量。全部 4020 个组合，包括 15 个单系统、105 个两两组合、455 个三三组合、抽样的 4 至 12 系统组合、全部的 13 与 14 系统组合和完整系统，无一出现失败判定。1098 个组合完全无问题，2922 个仅有边界饱和类警告，详见 [combinations.md](combinations.md)。
- 任意两个系统都可以组合。105 个两两组合无一失败，27 个含警告，其中 13 个涉及血液与铁，原因是铁蛋白在极端输入下耗竭。其余警告是免疫的 C 反应蛋白触顶，神经的交感张力和抑郁症状评分触边，胰岛素敏感性、脂肪量与内脏脂肪触边，以及食欲与体成分组合中稳态饥饿对步长敏感，前几类是设计边界，最后一类来自反馈滞后随步长变化。
- 组合后的行为与全系统一致。输入层加五个系统构成的食欲与能量调节子集，对同一组方案在第 364 天的体重与全系统相差不超过 0.6 kg，见 [scenario_appetite_subset.md](scenario_appetite_subset.md)。
- 读取者所依赖的调节者若不在组合里，会被固定在参考值，效应随之消失。体成分读取消化系统的吸收能量，因此单独导入体成分时能量摄入没有作用，需要同时导入消化系统。各系统读取的对象见 [components.md](components.md)。
- 其他输入保持参考值、单个输入恒定八年时，能量摄入的不越线区间为 1900 至 2600 kcal，酒精为每日 0 至 6 g，有氧运动为每日 18 分钟以上，睡眠为 7.3 小时以上，压力负荷为 0.45 以下。蛋白占比、碳水占比只在范围低端越线，膳食纤维、钠摄入、饮水、抗阻运动、吸烟、吸收不良程度、食欲反馈增益和饮食克制程度在试验范围内全部不越线。完整表格见 [operating_range.md](operating_range.md)。
- 最常先越线的指标是肝脂肪，原因是参考个体的肝脂肪为 4.0 percent，距 5.5 percent 的切点只有 1.5 个百分点。
- 可选的传染病与营养缺乏病组件加入肠道感染、结核、疟疾、寄生虫、外伤感染、流行病、坏血病、碘缺乏和脚气病，由饮水卫生、居住拥挤、蚊媒、外伤、流行病压力、维生素与碘摄入和医疗水平九个输入驱动。同一个身体放进中世纪欧洲农民环境，十年存活概率约 0.81，加上现代医疗后约 0.97，见 [virtual_human_report_scenario_historical.md](virtual_human_report_scenario_historical.md) 与 [ADR 0162](../../../../docs/decisions/0162-2026-10-23_model_virtual-human-infectious-and-nutritional-disease-component.md)。不导入该组件时其余系统的输出与之前逐位一致，含该组件的 16 系统组合有 1462 个，无一失败。
- 基线方案是不动点，两年内体重变化小于 0.2 kg，1 天、3 天、7 天步长的终值相差小于 1 percent。
- 过量进食加久坐的方案中，肝脂肪在第 9 天越线，收缩压在第 172 天越过 140 mmHg，体质指数在第 317 天越过 30，空腹血糖在第 683 天越过 126 mg/dL，糖化血红蛋白在第 703 天越过 6.5 percent。一年后开始生活方式干预，第二年结束时肝脂肪回到 1.7 percent，空腹血糖回到 87.2 mg/dL，见 [scenario_full_body_daily.md](scenario_full_body_daily.md)。
- 饮食克制程度决定限食是否有效。24 周限食 1500 kcal，严格执行时体重最低降到 59.2 kg，半克制降到 68.6 kg，克制为零时食欲反馈完全抵消限食，体重停在 76.2 kg，见 [scenario_appetite_daily.md](scenario_appetite_daily.md)。
- 十年尺度上，长期高压力加短睡眠使健康评分降到 29.5，每日吸烟 20 支使一秒用力呼气量降到 83.8 percent，优化生活方式的健康评分保持在 100，见 [scenario_decade_weekly.md](scenario_decade_weekly.md)。
- 十年肥胖方案的多个终点触及上界，只说明该输入没有治疗介入时的方向。肥胖五年后干预可以回到健康水平，长病程后的缓解率可能被高估，这一点已列入局限。

## 文档索引

| 文档                                                                                                             | 回答的问题                               |
| -------------------------------------------------------------------------------------------------------------- | ----------------------------------- |
| [components.md](components.md)                                                                                 | 十五个系统各自读取什么、被谁读取、单独运行是否稳定、局限是什么     |
| [combinations.md](combinations.md)                                                                             | 哪些系统可以组合，依赖矩阵，4020 个组合的稳定性汇总，两两组合矩阵 |
| [operating_range.md](operating_range.md)                                                                       | 每个输入取多大范围时模型内部不触边、主要指标不越线           |
| [scenario_full_body_daily.md](scenario_full_body_daily.md)                                                     | 全身十四系统日步长两年，19 个方案                  |
| [scenario_decade_weekly.md](scenario_decade_weekly.md)                                                         | 全身十四系统周步长十年，7 个方案                   |
| [scenario_appetite_daily.md](scenario_appetite_daily.md)                                                       | 全身加食欲反馈，19 个方案                      |
| [scenario_appetite_subset.md](scenario_appetite_subset.md)                                                     | 六文件子集的剂量反应，以及与全系统的一致性               |
| [virtual_human_report_scenario_historical.md](virtual_human_report_scenario_historical.md) | 古代欧洲与三国时期的十年轨迹，传染病与营养缺乏病的负担和存活概率，12 个方案 |
| [human_body_stability_report.md](../../../test_validation/human_body_stability/human_body_stability_report.md) | 稳定性阶梯的判据与逐变量结果                      |

## 已设置好的仿真模型

| 文件 | 步长与时长 | 方案数 | 用途 |
|---|---|---|---|
| [virtual_human_daily_2026.yaml](../virtual_human_daily_2026.yaml) | 1 天，两年 | 19 | 饮食、运动、睡眠、压力、物质暴露、感染、缺铁等单一干预的全身响应 |
| [virtual_human_decade_weekly_2026.yaml](../virtual_human_decade_weekly_2026.yaml) | 7 天，十年 | 7 | 慢性暴露与老化，含肥胖进程和晚期干预 |
| [virtual_human_appetite_daily_2026.yaml](../virtual_human_appetite_daily_2026.yaml) | 1 天，两年 | 19 | 打开食欲反馈后限食、过量进食、睡眠与压力的体重响应 |
| [appetite_energy_regulation_subset_2026.yaml](../appetite_energy_regulation_subset_2026.yaml) | 1 天，一年 | 15 | 六文件子集，睡眠与压力的剂量反应，验证组合与全系统一致 |
| [test_validation/human_body_stability](../../../test_validation/human_body_stability) | 7 天，八年 | 每个系统 18 至 60 | 十五个系统各自独立运行的验证 sim |

## 重新仿真出曲线

图形界面。启动 LM Reference Engine 后，在左侧模型树中打开上表的场景文件，Simulation 页中每个方案是一个独立会话，选中方案运行即得全部输出变量的曲线，也可以直接修改方案里的输入分段再运行，观察结论如何随输入变化。

命令行。模型库路径通过环境变量 `LM_MODELS_PATH` 指向本仓库的 `models` 目录，然后运行

`python cli/main.py <模型库>/models/scenarios/medical/virtual_human_daily_2026.yaml --sim-only`

每个方案输出一个 `*_sim__<方案名>.csv`，路径在运行结束时打印。

## 设计依据与回归测试

- 共用命名空间、钩子接入、桩文件子集和稳定性阶梯的设计决策见 [ADR 0156](../../../../docs/decisions/0156-2026-09-19_model_virtual-human-shared-namespace-and-stability-ladder.md)，现实度补丁、性别层、死亡风险层与软封顶的决策见 [ADR 0161](../../../../docs/decisions/0161-2026-10-23_model_virtual-human-realism-patches-sex-layer-and-mortality-layer.md)。
- 引擎仓库 `test_verification/models/virtual_human_daily` 与 `virtual_human_appetite_daily` 下有 27 个场景回归测试，检查基线不动点、能量摄入与睡眠限制的方向、七天步长与一天步长一致、克制程度的序关系，模型库不在路径上时自动跳过。`models/test_validation/human_body_realism` 下有 84 条文献共识区间的现实度锚点回归测试，落入区间只说明量级可信，不是校准完成。
- 各组件变量与方程的 `reference` 字段中，本模型自定义的量已写明，文献来源逐条核对过，仍无来源的少数条目保留 `TODO:SOURCE`。

## 状态与局限

- 系数未校准。各系统组件的 `metadata.todo` 写明了具体系数和建议来源，优先级从高到低是饥饿与限食，过量进食，睡眠限制，抗阻训练与蛋白，糖尿病进展，肾小球滤过率下降速率。
- 参考个体为 35 岁成年人，输入 `sex_female` 切换男性与女性参考，女性路径含绝经进程对骨、血脂、血压、尿酸与月经失铁的影响，没有儿童、青少年和妊娠。女性路径的稳定性阶梯单独运行，不在本目录的组合统计里。
- 疾病用连续强度输入近似，未含药物治疗、手术、遗传病和肿瘤。
- 含病原暴露 `pathogen_challenge` 的方案优先使用日步长。病原暴露按步长内持续源项处理，长窗口的 C 反应蛋白峰值对步长近似不变，同一剂量 0.3 持续 28 天，1、3、7 天步长下峰值分别为 154.7、131.1、93.4 mg/L，但短暴露仍随步长变化，持续 3 天时分别为 5.8、7.7、20.7 mg/L。周步长场景不含感染方案，不受影响。
- 衰老与健康汇总组件含死亡风险层，输出年风险率与存活概率。风险比各项取自队列荟萃，基础风险与吸烟系数按 Jha 2013 标定，体力活动项按 Moore 2012 两个端点取定，这些点不构成独立检验。层内不含遗传、既往疾病与社会因素，不是个体预测。久坐肥胖这类同时进入血压、糖耐量、滤过率与体能下降的人设，联合效应的期望寿命损失明显大于 Moore 2012 的 7.2 年，确定性模拟代表的是最坏情形而不是人群中位数。
- 低体脂的内分泌后果、C 反应蛋白与三酰甘油的软封顶，幅度为设计选择，方向有文献共识。极端输入下这些量会触到软封顶，只说明量级受限，不构成对极端人群的预测。
- 现实度锚点为文献共识区间，落入区间只表示量级可信，不表示校准完成，部分锚点的来源仍在逐条核对。
- 稳定性阶梯对 4 至 12 个系统的组合只做抽样，每个规模 303 至 411 个，穷举覆盖 1 至 3 个和 13 至 15 个系统。
- 食欲反馈下睡眠 5 小时使有效摄入比基线高约 100 至 150 kcal，略低于睡眠限制随机试验报告的 150 至 450 kcal，饱腹与设定点反馈在数周内抵消了一部分，见 [scenario_appetite_daily.md](scenario_appetite_daily.md)。

## 重新生成本目录内容

图和数据表由 life-matters-reference-engine 仓库 `reference_engine/scripts` 下的三个脚本生成，各文档中被 `BEGIN` 与 `END` 注释包住的部分会被原位替换，正文由人工撰写。

1. `human_body_stability_ladder.py run` 生成稳定性阶梯的逐组合结果。
2. `human_body_envelope.py run` 扫描各输入的工作范围，结果保存为 [data/envelope.json](data/envelope.json)。
3. 用 `cli/main.py` 运行四个场景，`human_body_report.py all` 读取这些结果，重绘 figures 下的图并替换各文档中的数据表。
