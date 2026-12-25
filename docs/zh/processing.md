# 响应与输入反应谱

## 分析工况

`analysis_cases` 按模型和工况保存 `spectrum_id`、地震水准 `level`、
阻尼比 `damping_ratio` 及谱信息状态 `spectrum_status`。
阻尼比采用 0–1 的比例。`spectra` 提供周期 s 和谱加速度 m/s² 的离散点。

同一工况下的层间位移角、水平位移、楼层加速度和楼层剪力采用一致的输入谱和阻尼。
中震工况标为 `medium_earthquake`，并提供相应的中震输入谱。
查谱使用记录的 `period_spectrum_s`。

`spectral_acceleration()` 在已给出的离散点间作线性插值，不作范围外推。

## 数值与系数

响应表保留精细模型源响应值和公开采用值：

```text
value_published = value_raw * spectrum_factor * shear_weight_factor_applied
```

| 字段 | 定义 |
|---|---|
| value_raw | 当前源分析工况的响应峰值 |
| spectrum_factor | 从源工况到目标工况的纯谱幅值倍率 |
| shear_weight_factor_recorded | 源分析记录中的剪重比调整系数 |
| shear_weight_factor_applied | 从 value_raw 到 value_published 实际追加的剪重比系数 |
| value_published | 当前公开工况采用的响应峰值 |
| adjustment_status | 系数与数值关系的完整性标识 |

源响应已经包含的调整不再次相乘，无追加调整时系数为 1。
`shear_weight_factor_recorded` 是源记录元数据，不参与上述数值恒等式。
谱形或阻尼发生变化时采用独立分析工况；纯幅值倍率仅适用于谱形和阻尼相同的线性分析。

`adjustment_status=verified` 表示系数链完整；`pending` 表示信息不完整；
`missing_source` 表示源响应缺失，此时两个响应值留空。
完整数据发布检查要求可用响应的系数链完整。

`Database.reconstruct_response()` 核验数值关系，`Database.responses()` 返回保存值，
读取时不自动施加任何倍率。

## 坐标和单位

所有响应采用原模型 X/Y 轴，方向不随模态排序改变。
层间位移角为无量纲小数；水平位移为 mm；楼层剪力为 kN；加速度为 m/s²。
楼层加速度的物理定义通过 `acceleration_kind` 给出。
