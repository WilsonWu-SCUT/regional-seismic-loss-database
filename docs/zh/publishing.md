# 数据贡献指南

新增数据使用目录中已有的匿名 `model_id`，按 `templates/` 的表头组织 CSV。
数据范围为精细模型的建筑和楼层汇总，模型图片使用匿名静态 PNG。

提交前检查单位、坐标、工况关联、输入谱和阻尼，并核验逐层与整栋材料合计。
缺失值留空，已知零值填写 0。完整响应包括同一工况下的 X/Y 方向及四类响应量。

```console
python -m unittest discover -s tests -v
python -m seismic_database validate data
python -m seismic_database validate data --release
```

`validate` 检查已提供的表；`--release` 同时检查完整数据覆盖。
`data/manifest.json` 记录表的可用状态，完整表与首页示例分别列示。
数据变更应更新版本、发布说明和引用信息，并保持已发布编号稳定。
