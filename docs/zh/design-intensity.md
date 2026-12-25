# 抗震设防条件

`fortification_intensity` 表示抗震设防烈度，`design_acceleration_g`
表示设计基本地震加速度，以重力加速度 g 为单位。

| 设防烈度 | 设计基本地震加速度 |
|---|---|
| 6 | 0.05g |
| 7 | 0.10g、0.15g |
| 8 | 0.20g、0.30g |

两个字段分别读取。相同烈度的模型可以具有不同设计基本地震加速度。
输入反应谱通过 `analysis_cases.spectrum_id` 关联，谱平台值与设计基本地震加速度
分别定义；基本风压由 `basic_wind_pressure_kpa` 给出。
