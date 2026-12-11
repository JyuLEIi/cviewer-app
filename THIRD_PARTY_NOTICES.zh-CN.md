<p align="right">
  <a href="THIRD_PARTY_NOTICES.md"><kbd>English</kbd></a>
  &nbsp;|&nbsp;
  <a href="THIRD_PARTY_NOTICES.zh-CN.md"><kbd>简体中文</kbd></a>
</p>

# 第三方声明

CViewer 使用 `GPL-3.0-only`。以下版本于 2026-12-01 在测试环境中核对。
依赖通过 `requirements.txt` 单独安装，不在本仓库中重新分发源码。

## 1. 运行依赖

| 组件 | 测试版本 | 许可证 | 项目主页 |
|---|---:|---|---|
| PyQt6 | 6.10.1 | GPL-3.0-only 或商业许可 | https://www.riverbankcomputing.com/software/pyqt/ |
| PyQt6-Qt6 中分发的 Qt 库 | 6.10.1 | LGPL-3.0、GPL-3.0 或商业许可 | https://www.qt.io/ |
| PyQt6-sip | 13.10.3 | BSD-2-Clause | https://github.com/Python-SIP/sip |
| pyqtgraph | 0.14.0 | MIT | https://www.pyqtgraph.org/ |
| NumPy | 2.4.0 | BSD-3-Clause | https://numpy.org/ |
| pandas | 2.3.3 | BSD-3-Clause | https://pandas.pydata.org/ |
| SciPy | 1.16.3 | BSD-3-Clause | https://scipy.org/ |
| matplotlib | 3.10.8 | Matplotlib License | https://matplotlib.org/ |
| openpyxl | 3.1.5 | MIT | https://openpyxl.readthedocs.io/ |

PyQt6 按 GNU GPL v3 选项使用，仓库以 `GPL-3.0-only` 发布。

## 2. 示例数据

`examples/` 下的全部内容由 `examples/generate_example_data.py` 生成，均为
合成数据，不包含原始实验观测。

