# 高层建筑地震数据库

本库以最新位移角验证采用的 **603 栋模型**为唯一范围。住宅 347 栋；
办公楼 256 栋，其中合并了原标签中的 82 栋酒店公寓。设防烈度按已确认的
6/7/8 度归并，同时保留真实设防加速度。全部表通过匿名
`model_id` 关联。

当前版本已提供真实的 603 栋匿名目录、说明文件、CSV 模板和 Python 读取代码。
完整响应、材料、模态、反应谱和图片仍待补齐，目录状态不代表这些数据已完成发布。

```python
from seismic_database import Database
db = Database("data")
print(len(db.models()))
print(db.models(occupancy="office")[:3])
```

```console
python -m seismic_database inspect data
python -m seismic_database validate data
python -m seismic_database validate data --release
```

最后一条是完整数据发布检查；当前缺少后续表，因此会明确列出未完成项。
读取尚未提供的数据会抛出 `DataUnavailableError`，不会补零或伪造样例。

需要补数据时，先阅读[跨电脑交接](zh/cross-computer-handoff.md)，再按
[字段规范](zh/data-specification.md)填写 `templates/` 中的表头。
当前已发现的问题见[核查结果](zh/audit.md)，调整关系见[处理口径](zh/processing.md)。
