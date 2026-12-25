# Building and drift illustrations

These eight buildings have analysis heights between 100 and 200 m and are part
of the 602-building catalog in `data/models.csv`.
The CSV files contain 622 X/Y storey-direction drift records from their
refined finite-element response-spectrum analyses. They form an illustration
subset, separate from the complete response tables.

| Model | Occupancy | Analysis height (m) | Storeys |
|---|---|---:|---:|
| TB0098 | residential | 100.05 | 33 |
| TB0162 | residential | 124.4 | 43 |
| TB0272 | residential | 149.75 | 46 |
| TB0592 | residential | 194.02 | 58 |
| TB0117 | office | 104.1 | 24 |
| TB0159 | office | 122.1 | 27 |
| TB0275 | office | 150.05 | 33 |
| TB0410 | office | 199 | 47 |

`drift_profiles.csv`: anonymous model ID, storey number, elevation above the
analysis base in metres, case ID, original global direction, response source and
dimensionless drift ratio. The figure displays `idr * 100` in percent. These are the database drift values for the stated cases.
`response_source` is `refined_finite_element` for every record.

`analysis_cases.csv`: model and case IDs, damping ratio, maximum seismic
influence coefficient `alpha_max`, and characteristic period in seconds.
`alpha_max` is a spectral coefficient, not PGA. Cases are identified by
the pair `(model_id, case_id)`.

`modes.csv`: eight first-translational modal records, one per illustrated building
and case. Each record includes the unreduced dynamic period `period_s`,
reference and response-analysis spectrum periods, and their period reduction factors:

- `period_reduction_factor = reference_spectrum_period_s / period_s`.
- `response_period_reduction_factor = response_spectrum_period_s / period_s`.

The record also gives the mode index, original X/Y effective mass participation
fractions and modal direction angle in degrees. The illustration subset includes
only the first-translational role; the five-role full modal table is available in `../../data/modes.csv`.

Each model has its own analysis conditions; these curves do not represent a
common earthquake demand level across buildings. Full input-spectrum ordinates
are outside this illustration subset.

`images/model_id.png` contains the corresponding static structural illustration.
Images are independently scaled. Editable geometry and member records are not distributed.

Read and reproduce the drift figure from the repository root:

```console
python examples/read_drift_profiles.py
python examples/plot_drift_profiles.py
python examples/plot_building_models.py
```

Reading requires only the Python standard library. Plotting additionally requires
Matplotlib. Data and images: CC BY 4.0.

八栋示例均属于正式目录，响应为精细模型 X/Y 层间位移角。
位移角以无量纲小数保存，标高单位为 m。每栋对应自身分析工况，
图片以百分数显示位移角，CSV 保留无量纲小数。示例用于展示完整沿高响应分布，不代表统一地震水准。完整表的可用状态见数据清单。

周期折减系数统一保存在 `modes.csv`。两个系数分别为参考查谱周期、响应工况查谱周期
除以同一模态的未折减动力周期；记录同时给出周期数值、模态序号、质量参与系数与方向角。
