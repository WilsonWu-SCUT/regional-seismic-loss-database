# 材料用量与强度指标

材料表包含 602 栋建筑、23,458 个地上分析楼层。编号与建筑目录一致。
整栋用量等于各分析楼层用量之和。混凝土、钢筋和型钢分别提供，不发布构件明细。

| 字段 | 单位 | 定义 |
|---|---|---|
| concrete_m3 | m³ | 混凝土体积 |
| reinforcement_kg | kg | 钢筋质量 |
| structural_steel_kg | kg | 型钢质量 |
| above_ground_area_m2 | m² | 材料统计采用的地上楼面面积 |
| structural_steel_fraction | ratio | 型钢质量 /（钢筋质量 + 型钢质量） |
| steel_composition_class | — | 按当前型钢质量占比确定的含钢类别 |
| material_model_class | — | 论文材料强度模型使用的分组标签 |

`steel_composition_class` 为 `low`、`intermediate`、`high`，分别对应型钢质量占比
小于 10%、不小于 10% 且小于 50%、不小于 50%。
`material_model_class` 为材料强度指标采用的类别，与整栋型钢质量占比对应。
住宅采用 `low` 材料模型；办公楼采用其 `steel_composition_class` 对应的材料模型。

| 建筑功能 | Low | Intermediate | High |
|---|---:|---:|---:|
| 住宅 | 346 | 0 | 0 |
| 办公 | 138 | 98 | 20 |

## 统计范围

材料按地上分析楼层从 1 起编号，计入模型范围内的屋面层。
梁、板、柱、斜撑、墙及跨层构件按其楼层归属汇总。
材料统计楼面面积采用各层平面外轮廓面积；分析模型的楼层面积在 `floors.area_m2` 中另列。
两项面积的定义不同，材料强度指标始终使用 `above_ground_area_m2`。

楼板几何采用由梁、墙围合的平面。住宅楼板采用 100 mm 板厚及 D8@200 双层双向配筋；
办公楼采用相应模型的板厚与配筋假定。洞口与梁柱墙板交界重叠体积未系统扣除。
`quantity_source=estimated` 表示参考估计量，不等同于结算工程量或材料采购量。

## 材料强度指标

设整栋混凝土体积为 VC，地上材料统计楼面面积为 A，钢筋和型钢质量为 MR、MS：

```text
YC = VC / A                                      [m³/m²]

material_model_class = low:
    YR = (MR + MS) / VC                          [kg/m³]
    YS = 0                                      [kg/m²]

material_model_class = intermediate 或 high:
    YR = MR / VC                                [kg/m³]
    YS = MS / A                                 [kg/m²]
```

型钢用量始终在 `structural_steel_kg` 中单独保留。
`YS=0` 表示材料模型中不单独建模型钢强度，不表示该栋型钢质量必为零。
逐层指标使用对应建筑的 `material_model_class`。
读取代码直接返回表内数值。

## 读取

```python
from seismic_database import Database

db = Database("data")
whole = next(r for r in db.read("materials_building") if r["model_id"] == "TB0527")
floors = [r for r in db.read("materials_floor") if r["model_id"] == "TB0527"]
print(whole["reinforcement_kg"], whole["structural_steel_kg"])
print(sum(r["concrete_m3"] for r in floors))
```

缺失留空；0 表示已知零值。单位换算由使用者按需要执行。
