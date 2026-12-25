# 仓库发布与后续更新

目标仓库：`WilsonWu-SCUT/regional-seismic-loss-database`，公开仓库。

首次发布范围为已核实的匿名目录、说明、模板和读取代码。
`data/manifest.json` 保留 `documentation_and_catalog` 状态，
不要把仅含表头的模板复制成“已完成”的研究数据。

创建公开空仓库后，推送本地主分支：

```console
git push -u origin main
```

也可通过已连接 GitHub 的编辑工具上传已审核的公开文件。
`.private/`、原始工作簿、模型文件、数据库快照和本地身份映射不在提交范围内。

后续在同一匿名编号下补表，并运行：

```console
python -m unittest discover -s tests -v
python -m seismic_database validate data
python -m seismic_database validate data --release
```

目录和读取代码可以独立发布；完整数据版本需根据核查结果完成周期、谱水准、
加速度定义、材料及图片的核对，再更新 manifest 与版本号。
