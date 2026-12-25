# 响应与输入反应谱

## 数据库记录值

本库提供当前版本的统一参考数据。响应表中的 `value` 为对应模型、楼层、
方向和分析工况的响应峰值；各参数按照字段定义读取。
`Database.responses()` 返回该值，读取时不施加额外倍率。

## 周期折减系数

周期和周期折减系数统一保存在 `modes`，以 `(model_id, case_id, mode_role)` 标识。
`period_s` 是该模态的未折减动力周期，查谱时使用的周期与它分别保存。

| 周期折减系数 | 分子 | 分母 | 范围 |
|---|---|---|---|
| period_reduction_factor | reference_spectrum_period_s：参考查谱周期 | period_s：未折减动力周期 | (0,1) |
| response_period_reduction_factor | response_spectrum_period_s：该工况响应计算的查谱周期 | period_s：未折减动力周期 | (0,1] |

```text
period_reduction_factor = reference_spectrum_period_s / period_s
response_period_reduction_factor = response_spectrum_period_s / period_s
```

两项均为无量纲的周期折减系数，每个分子与分母对应同一模态。
例如 `period_s=2.0 s`、查谱周期为 `1.8 s`，相应周期折减系数为 `0.9`。
响应计算周期折减系数为 1 时，查谱周期等于未折减动力周期。

通过 `Database.response_spectrum_period(model_id, case_id, mode_role)`
读取指定工况和模态的实际查谱周期。读取响应时不施加额外倍率。

## 输入反应谱

`analysis_cases` 保存 `spectrum_id`、地震水准 `level`、阻尼比
`damping_ratio` 和谱幅值系数 `spectrum_scale_factor`。
阻尼比以 0–1 的比例表示，谱幅值系数为正数。

`spectra` 给出当前工况实际输入谱的周期 s 与谱加速度 m/s² 离散点。
谱幅值系数作为工况参数保存，读取谱值或响应值时不再次相乘。
同一工况的四类响应使用一致的输入谱、阻尼和响应计算周期折减系数。
中震工况用 `medium_earthquake` 标识，并提供相应的中震反应谱。

`spectral_acceleration()` 在所给离散点间作线性插值，不作范围外推。

当前 RS1 工况由逐栋输入谱定义，`level=specified_spectrum`。
`alpha_max` 是谱平台系数，`characteristic_period_s` 为特征周期，
`spectrum_family` 标识谱型。各栋的谱参数分别提供，不代表共同地震水准。
当前响应表提供位移角和等效惯性加速度；水平位移与楼层剪力尚未发布。

## 楼层剪力与剪重比

楼层剪力记录包含：

| 字段 | 定义 |
|---|---|
| value | 当前工况的楼层剪力，kN |
| story_shear_before_adjustment_kn | 同一工况下剪重比设计调整前的楼层剪力，kN |
| shear_weight_factor | 剪重比设计调整系数，无量纲 |

三者满足 `value = story_shear_before_adjustment_kn * shear_weight_factor`。
无剪重比调整时系数为 1。其他响应量的两个剪力专用字段留空。

## 坐标、单位和缺失值

响应按模型 X/Y 轴提供，方向不随模态排序改变。
层间位移角在数据表中为无量纲小数，绘图示例以百分数显示（ratio × 100）。
水平位移为 mm，楼层剪力为 kN，加速度为 m/s²。
加速度定义由 `acceleration_kind` 给出。空值表示缺失，0 表示已知零值。

## 楼层范围

响应记录保留完整分析楼层范围，包括顶层。读取接口不进行楼层筛选或取峰。
统计分析所需的楼层范围与峰值选择由使用者在分析阶段确定。
