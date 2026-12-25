# 高层建筑地震数据库

[English](../README.md)

数据库包含 **603 栋高层建筑工程模型**，其中住宅 347 栋、办公楼 256 栋。
数据库提供统一的参考参数与响应值。各表通过稳定的匿名 `model_id` 关联，覆盖建筑基本信息、楼层、模态、输入反应谱、
精细模型地震响应和材料用量。

## 建筑模型

![603 栋目录中的六个真实建筑模型](../assets/building-models.png)

图中为目录内六栋建筑，各图独立缩放，标注地上分析高度和层数。
公开图片为静态示意图，数据范围为整栋和楼层汇总信息。

## 层间位移角响应

![同六栋精细模型的X/Y 层间位移角沿高分布](../assets/drift-profiles.png)

曲线来自精细有限元模型的反应谱分析，保留原模型 X/Y 方向。
各模型对应自身分析工况，横轴以百分数显示位移角，CSV 保留无量纲小数。
响应曲线保留分析范围内的全部楼层。
[示例数据及工况参数](../examples/data/README.md)与图片一同提供。

## 数据获取与读取

当前版本提供完整匿名目录、六栋建筑图片、514 条楼层方向位移角示例、六条一阶平动模态记录、
CSV 模板和 Python 读取代码。完整响应、输入谱、模态及材料数据表尚未发布。
首页示例与完整数据表分别存放，表的可用状态见 `data/manifest.json`。

```python
from seismic_database import Database

db = Database("data")
print(len(db.models()))                       # 603
print(len(db.models(occupancy="office")))     # 256
```

```console
python -m seismic_database inspect data
python -m seismic_database validate data
python examples/read_drift_profiles.py
```

读取未发布的表会抛出 `DataUnavailableError`。完整数据检查使用
`python -m seismic_database validate data --release`。

- [数据范围与字段规范](zh/data-specification.md)
- [抗震设防条件](zh/design-intensity.md)
- [响应与输入反应谱](zh/response-definitions.md)
- [数据贡献指南](zh/publishing.md)
- [完整表读取示例](../examples/read_database.py)

代码和说明文档采用 MIT 许可，公开数据与建筑图片采用
[CC BY 4.0](../DATA_LICENSE.md)。引用时请注明仓库和使用的版本。
