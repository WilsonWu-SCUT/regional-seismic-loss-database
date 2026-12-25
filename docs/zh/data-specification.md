# 数据范围与字段规范

## 样本与标识

数据库包含 603 栋高层建筑，使用稳定的匿名编号 `TB0001` 至 `TB0603`。
建筑功能为 `residential`（住宅）和 `office`（办公楼，含公寓）。
分析高度、层数、面积、质量和材料统计采用相同的地上分析范围。各字段为当前版本的数据库记录值。
公开数据包括整栋和逐层信息，以及静态模型图片。

## 建筑与楼层

`building_properties` 包含结构体系、总楼面面积 m²、分析质量 t、平均层高 m、
设防烈度、设计基本地震加速度 g、基本风压 kPa。
设防烈度与设计基本地震加速度分别保存，取值见[抗震设防条件](design-intensity.md)。

`floors` 包含地上层号、层高 m、相对分析基底标高 m、面积 m² 和质量 t。
`storey=1` 为分析范围内最下一层；标高自基底起算。分析质量和结构材料质量分别定义。

## 模态

保留两个主平动模态、与其对应的二阶平动模态和一阶扭转模态。
`mode_role` 的五个值为 `translation_1`、`translation_2`、
`translation_1_second`、`translation_2_second` 和 `torsion_1`。

模态记录以 `(model_id, case_id, mode_role)` 为键，与响应工况关联。
周期折减系数与其对应周期统一放在 `modes`：

| 字段 | 定义 |
|---|---|
| period_s | 未折减动力周期，s |
| reference_spectrum_period_s | 参考查谱周期，s |
| period_reduction_factor | 参考查谱周期 / 未折减动力周期，取值 (0,1) |
| response_spectrum_period_s | 该响应工况实际使用的查谱周期，s |
| response_period_reduction_factor | 该响应工况查谱周期 / 未折减动力周期，取值 (0,1] |

每个系数的分子、分母对应同一条模态记录。系数为 1 表示查谱时不折减该模态周期。
详细关系见[周期折减系数定义](response-definitions.md)。

模态有效质量参与系数按原模型 X/Y 轴给出，为 0–1 的比例。
方向角为相对原模型 X 轴的角度，单位 °。响应仍按模型 X/Y 轴提供。

## 响应

响应为精细有限元模型的楼层质心代表响应。
`response_source` 固定为 `refined_finite_element`，`direction` 为 `X` 或 `Y`。
`case_id` 关联模型的分析工况及输入谱。
响应表覆盖分析范围内全部楼层；使用者在统计分析阶段选择楼层与峰值范围。

| quantity | 单位 | 内容 |
|---|---|---|
| idr | ratio | 层间位移角，无量纲小数 |
| acceleration | m/s2 | 楼层加速度 |
| displacement | mm | 楼层水平位移 |
| story_shear | kN | 楼层剪力 |

加速度记录通过 `acceleration_kind` 区分定义：
`equivalent_inertia` 为楼层惯性力除以楼层质量；
`absolute_pfa` 为包含地面加速度贡献的楼层绝对峰值加速度。
其他响应量的 `acceleration_kind` 留空。

响应统一保存在 `value` 字段。楼层剪力另外保存剪重比设计调整前值
`story_shear_before_adjustment_kn` 和设计系数 `shear_weight_factor`。
输入谱幅值系数保存在分析工况中。具体定义见[响应与输入反应谱](response-definitions.md)。
读取代码直接返回数据库记录值。

## 材料

`materials_floor` 和 `materials_building` 分别给出逐层和整栋的混凝土 m³、
钢筋 kg、结构钢 kg。逐层合计与整栋总量一致。
`quantity_source=design_aggregate` 表示设计汇总量，`estimated` 表示估计量。
楼层材料统计的层归属、跨层分摊和屋面范围随数据版本说明。

材料强度指标：

- `YC = concrete_m3 / above_ground_area_m2`，m³/m²。
- `YR = reinforcement_related_kg / concrete_m3`，kg/m³。
- `YS = separately_modelled_steel_kg / above_ground_area_m2`，kg/m²。

整栋结构钢占钢筋与结构钢合计的比例小于 0.1 时为 `low`，
[0.1, 0.5) 为 `intermediate`，不小于 0.5 为 `high`。
`low` 类的 YR 使用钢筋与结构钢合计，YS 为 0；结构钢用量单独保存。
楼层指标沿用该栋建筑的材料类别。

## 图片与缺失值

模型静态图使用匿名编号，逐栋图片文件名为 `model_id.png`。
统一图例，并说明视角与缩放方式。

空单元格表示缺失，数值 0 表示已知零值。
表头、类型和主键见 `seismic_database/schema.json`，CSV 表头模板在 `templates/`。
