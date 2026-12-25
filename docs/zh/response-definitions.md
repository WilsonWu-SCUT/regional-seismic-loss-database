# 响应与输入反应谱

## 数据库记录值

本库提供当前版本的统一参考数据。响应表中的 `value` 为对应模型、楼层、
方向和分析工况的响应峰值；各参数按照字段定义读取。
`Database.responses()` 返回该值，读取时不施加额外倍率。

## 周期参数

建筑参数中的 `period_reduction_factor` 为参考周期折减系数，无量纲。
`period_s` 为动力周期，`period_spectrum_s` 为参考查谱周期，单位均为 s：

```text
period_spectrum_s = period_s * period_reduction_factor
```

分析工况中的 `response_period_reduction_factor` 为该工况响应计算使用的系数，
满足 `0 < response_period_reduction_factor <= 1`。系数为 1 时表示不折减周期。
该工况的实际查谱周期为：

```text
case_spectrum_period_s = period_s * response_period_reduction_factor
```

通过 `Database.response_spectrum_period(model_id, case_id, mode_role)` 可读取该工况查谱周期。
参考参数与工况参数分别保存；读取响应时直接返回对应工况的数值。

## 输入反应谱

`analysis_cases` 保存 `spectrum_id`、地震水准 `level`、阻尼比
`damping_ratio` 和谱幅值系数 `spectrum_scale_factor`。
阻尼比以 0–1 的比例表示，谱幅值系数为正数。

`spectra` 给出当前工况实际输入谱的周期 s 与谱加速度 m/s² 离散点。
谱幅值系数作为工况参数保存，读取谱值或响应值时不再次相乘。
同一工况的四类响应使用一致的输入谱、阻尼和响应计算周期系数。
中震工况用 `medium_earthquake` 标识，并提供相应的中震反应谱。

`spectral_acceleration()` 在所给离散点间作线性插值，不作范围外推。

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
