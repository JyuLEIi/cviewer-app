<p align="right">
  <a href="README.md"><kbd>English</kbd></a>
  &nbsp;|&nbsp;
  <a href="README.zh-CN.md"><kbd>简体中文</kbd></a>
</p>

# CViewer 合成示例项目

本目录可以直接通过 **File > Open project** 打开。

## 1. 目录内容

- `Monitor1.txt` 和 `Monitor2.txt`：标准 DAM5 风格文件，每个包含 32 个
  activity channel；
- `metadata.xlsx`：64 条合成 region 记录，每个 Monitor 的 Region ID 都从 1
  开始；
- `cycledata.csv`：全部轨迹的演示标注，其中少量 Segment 字符串可用于测试
  Adjust 窗口的点击高亮；
- `expected/cycledata.csv`：CViewer 生成的参考输出；
- `generate_example_data.py`：确定性的合成输入生成器。

## 2. 数据说明

所有数据和标签都是合成的。活动曲线从 09:00 开始并在 09:00 附近达到峰值，
不包含任何实验室观测数据。

`generate_example_data.py` 只重新生成输入文件，不会覆盖仓库中包含的
`cycledata.csv` 演示标注。

