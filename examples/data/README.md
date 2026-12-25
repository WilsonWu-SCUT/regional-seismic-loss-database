# Building and drift illustrations

These six buildings are part of the 603-building catalog in `data/models.csv`.
The CSV files contain 514 X/Y storey-direction drift records from their
refined finite-element response-spectrum analyses. They form an illustration
subset, separate from the complete response tables.

| Model | Occupancy | Analysis height (m) | Storeys |
|---|---|---:|---:|
| TB0029 | residential | 61.1 | 21 |
| TB0095 | office | 99.85 | 30 |
| TB0527 | residential | 140 | 41 |
| TB0378 | office | 181 | 39 |
| TB0420 | residential | 202 | 55 |
| TB0457 | office | 280 | 71 |

`drift_profiles.csv`: anonymous model ID, storey number, elevation above the
analysis base in metres, case ID, original global direction, response source and
dimensionless drift ratio. The figure displays `idr * 100` in percent. These are the database drift values for the stated cases.
`response_source` is `refined_finite_element` for every record.

`analysis_cases.csv`: model and case IDs, damping ratio, maximum seismic
influence coefficient `alpha_max`, characteristic period in seconds and
response-analysis period reduction factor `response_period_reduction_factor`
(in the interval (0, 1]). `alpha_max` is a spectral coefficient, not PGA.
Cases are identified by the pair `(model_id, case_id)`.
Each model has its own analysis conditions; these curves do not represent a
common earthquake demand level across buildings. Full input-spectrum ordinates
are outside this illustration subset.

`images/model_id.png` contains the corresponding static structural illustration.
Images are independently scaled. Editable geometry and member records are not distributed.

Read and reproduce the drift figure from the repository root:

```console
python examples/read_drift_profiles.py
python examples/plot_drift_profiles.py
```

Reading requires only the Python standard library. Plotting additionally requires
Matplotlib. Data and images: CC BY 4.0.

六栋示例均属于正式目录，响应为精细模型 X/Y 层间位移角。
位移角以无量纲小数保存，标高单位为 m。每栋对应自身分析工况，
图片以百分数显示位移角，CSV 保留无量纲小数。示例用于展示完整沿高响应分布，不代表统一地震水准。完整表的可用状态见数据清单。
