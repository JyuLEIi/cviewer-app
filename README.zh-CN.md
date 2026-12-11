<p align="right">
  <a href="README.md"><kbd>English</kbd></a>
  &nbsp;|&nbsp;
  <a href="README.zh-CN.md"><kbd>简体中文</kbd></a>
</p>

# CViewer

## 1. 项目概况

CViewer 是一个基于 Python 和 PyQt6 开发的桌面软件，用于果蝇 DAM 和 pySolo
活动记录的可视化分析、质量核对与人工注释。它把 metadata 分组浏览、chi-square
periodogram、交互式周期调整和 Segment 局部标签整合到同一套注释流程中。当前
版本面向 DAM/pySolo 数据，后续可能扩展到其他时间序列来源。

本仓库包含注释 GUI，以及把已标注片段转换为 Python list pickle 并进行预览的
演示工具。最终任务特定数据集格式和 `tf.data.Dataset` 构建链路不在本项目范围内。

### 1.1 运行环境

需要 Python 3.11 或更高版本。本发布版本使用 Python 3.12.12 测试。

| 软件包 | 版本要求 | 测试版本 | 用途 |
|---|---:|---:|---|
| Python | >=3.11 | 3.12.12 | 程序运行环境 |
| PyQt6 | >=6.7,<7 | 6.10.1 | 桌面 GUI |
| NumPy | >=1.26,<3 | 2.4.0 | 数值数组 |
| pandas | >=2.2,<4 | 2.3.3 | 表格和 CSV |
| SciPy | >=1.12,<2 | 1.16.3 | Chi-square 统计 |
| matplotlib | >=3.8,<4 | 3.10.8 | 预览绘图 |
| openpyxl | >=3.1,<4 | 3.1.5 | 读取 metadata 工作簿 |
| pyqtgraph | >=0.13,<1 | 0.14.0 | 交互式绘图 |

完整依赖范围以 [`requirements.txt`](requirements.txt) 为准。

## 2. 工作流程

![CViewer 工作流程](docs/images/cviewer-workflow-zh.svg)

1. **打开数据文件夹。** 通过 **File > Open project** 把 DAM 文件和实验 metadata
   作为一个项目载入。
2. **注释数据。** 查看自动周期结果，检查单条轨迹，并调整周期性、周期或局部
   Segment 标签。
3. **保存结果。** 把注释表作为 `cycledata.csv` 写入项目目录或指定位置。
4. **演示：合并数据与标签。** 跨项目文件夹把已标注片段和原始数据合并为
   Python list pickle，并通过命令行预览结果。

## 3. 打标决策树

![CViewer 打标决策树](docs/images/annotation-decision-tree-zh.svg)

1. CSP 自动估计整条序列的周期性和周期。
2. 在 4 行 × 5 列总览中为每条轨迹选择 `Yes`、`No` 或 `Unknown`。
3. 自动结果需要核对时，在图表 Widget 上右键打开 **Adjust cycle**，结合周期图和
   double plot 调整周期。
4. 如果同一序列的不同区域需要不同判断，为局部行范围选择周期并使用
   Adopt/Discard 添加 Segment。单击记录可以查看对应高亮区域。

Adopt/Discard 表示该局部区域的周期性判断；后续采集脚本决定如何把该片段转换为
训练样本。

## 4. 快速开始

### 4.1 手动安装

手动安装请按照
[零基础手动安装与首次运行](docs/INSTALLATION.zh-CN.md)逐步操作。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/cviewer.py
```

然后通过 **File > Open project** 打开 `examples/`。示例中的
[`cycledata.csv`](examples/cycledata.csv) 已包含合成 Segment 标签，可直接测试
点击高亮。

### 4.2 使用 Agent 自动准备环境

可直接使用
[中文环境准备提示词](docs/INSTALLATION_AGENT_PROMPT.zh-CN.txt)，让 Agent 检查
已有 Conda、创建独立环境、安装依赖、运行测试，并避免执行 Git 操作。

## 5. 合成示例项目

示例包含：

- 两个标准 DAM5 风格 Monitor；
- 每个 Monitor 有 Region ID 1-32；
- 共 64 条合成轨迹；
- 3 天的一分钟采样；
- 09:00 开始并具有早晨活动峰；
- 少量用于界面测试的合成 Segment。

重新生成输入文件：

```powershell
python examples/generate_example_data.py
```

生成器不会覆盖仓库中包含的演示 `cycledata.csv`。

## 6. 项目输入与配置

![配置菜单](docs/images/config.png)

### 6.1 打开项目

![File 菜单与项目打开](docs/images/file-open_save.png)

一个项目目录包含：

```text
my-project/
  Monitor1.txt
  Monitor2.txt
  metadata.xlsx
  cycledata.csv      # 可选
```

通过 **File > Open project** 选择项目目录。文件行通过 metadata 的 `file` 字段
与 DAM 文件匹配。

### 6.2 项目设置

![项目设置](docs/images/file-project_setup.png)

**File > Project setup** 可配置：

- 最多读取多少天；
- metadata 工作簿名称；
- metadata sheet 名称；
- 界面语言设置。

### 6.3 Chi-square periodogram

![CSP 参数](docs/images/config_chi2_setup.png)

**Config > Chi2 periodogram** 可设置测试周期范围、候选周期间隔和 P 值阈值。
默认值分别为 18-32 小时、0.1 小时和 0.01。

### 6.4 Double plot

![Double plot 参数](docs/images/config_double_plot.png)

**Config > Double plot** 设置重复周期图中每多少个连续分钟合并为一个显示值。

### 6.5 本地配置文件

永久设置保存在：

```text
CViewer/config.local.json
```

该文件位于仓库根目录，不在 `src/`；被 Git 忽略，保存最近项目路径、CSV 路径、
CSP 参数和绘图参数。删除后会恢复默认设置。

## 7. 主界面初步核对

![Txt name 与 Region group 分页](docs/images/txt_name-region_group.png)

主界面用于快速完成一个 region page 的初步核对。

### 7.1 选择分组和页面

- **Txt name** 选择 metadata/file/genotype 分组；
- **Region group** 每页显示最多 20 条轨迹；
- **Previous** 和 **Next** 在分页之间切换。

示例中每个 Monitor 有 32 个 region，因此形成 `20 + 12` 两页。

### 7.2 批量设置状态

![Apply status](docs/images/apply_status.png)

**Apply status** 把 `Yes`、`No` 或 `Unknown` 应用于当前页全部轨迹。适合先完成
有把握的批量判断，再单独修正异常轨迹。

### 7.3 选择显示模式

![Apply mode](docs/images/apply_mode.png)

- `24hr.` 假设显示周期为 24 小时；
- `Chi2` 使用自动估计或人工选择的周期。

当前模式保存在 `config.local.json`。

## 8. Adjust Cycle：单条轨迹精细核对与标记

![图表 Widget 右键菜单](docs/images/context-menu.png)

在包含图表的**外层图表 Widget** 上右键，会打开两个辅助窗口。

### 8.1 数据详情

![数据详情窗口](docs/images/detailed-info.png)

**Detailed info** 显示 metadata、轨迹状态、提取设置、原始重复周期矩阵，以及
double plot 使用的分箱矩阵。

### 8.2 整条轨迹的周期调整

![周期微调窗口](docs/images/adjust-cycle.png)

**Adjust cycle** 用于整条轨迹的精细核对：

- 查看完整 chi-square periodogram；
- 拖动周期滑杆或选择 manual cycle；
- 对比按该周期重新展开的 double plot；
- 提交整条轨迹的 **Periodic** 或 **Non-periodic** 判断。

本节只说明整条轨迹的周期调整；Segment 创建和预览见 8.3。

### 8.3 创建、预览和调整 Segment

![Segment 高亮预览](docs/images/segment-preview.png)

Segment 标签在同一个 **Adjust cycle** 窗口中创建：

#### 8.3.1 创建 Segment

1. 选择局部区域的起始行和结束行；
2. 保留描述该区域的周期；
3. 点击 **Adopt** 或 **Discard** 添加记录；
4. 如需多个局部标签，可重复添加。

#### 8.3.2 预览和调整已保存标签

单击已保存记录可恢复对应周期并高亮相应行；双击可以删除记录。

#### 8.3.3 提交 Segment 标签

点击 **Periodic** 或 **Non-periodic** 提交轨迹，当前 Segment 列表才会写入
标注表。

### 8.4 Segment 编码

```text
operate|cycle|start_row-end_row
```

例如：

```text
1|24.0|1-2;0|23.9|2-2
```

`operate=1` 表示 Adopt，`operate=0` 表示 Discard。多个记录用分号连接。GUI 中
行范围两端都包含。行号对应显示周期图，不是原始 DAM 时间戳。

## 9. 保存标注

- **File > Save** 把 `cycledata.csv` 写入当前项目目录；
- **File > Save as** 选择其他路径。

表格包含 metadata、周期图统计量、选择周期、周期性判断和 Segment 字符串。完整
字段见 [`docs/DATA_FORMAT.zh-CN.md`](docs/DATA_FORMAT.zh-CN.md)。

## 10. 演示 collector 与预览

### 10.1 收集带标签序列

```powershell
python tools/collector/collect_sequences.py
```

选择包含一个或多个 CViewer 项目的根目录，输出：

```text
SUN_LABELED_DATA_PERIOD-YYMMDD/
  Periodic.pkl
  Non-Periodic.pkl
```

```text
Periodic.pkl      -> [[series, info, cycle], ...]
Non-Periodic.pkl  -> [[series, info], ...]
```

### 10.2 预览 pickle

```powershell
python tools/collector/preview_sequences.py Periodic.pkl --index 0
```

不传路径时会打开 tkinter 文件选择框。Matplotlib 窗口显示所选序列。终端输入
`n` 查看下一条、`p` 查看上一条、整数跳转、`q` 退出。

## 11. 验证与测试

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
python tests/smoke_gui.py --offscreen
python -m unittest discover -s tools/collector/tests -p "test_*.py" -v
```

GUI 测试覆盖 64 条轨迹、分页、周期图计算、标注导出和 Segment 点击高亮。

## 12. 推荐预筛

人工标注前，有条件时先做自动预筛：

- 删除死亡或无效记录；
- 标记记录中断或时间戳缺口较大的数据；
- 标记持续高活动且没有明显高低分区的轨迹；
- 标记周期或周期性难以判断的轨迹；
- 检查运动伪影和其他采集异常。

这样可以减少重复劳动并提高标签一致性。筛选阈值和采样标准应根据数据集用途确定。

## 13. 局限与规划

以下工作的发布时间暂未确定。

- 当前分析假设一分钟采样；
- 计划支持可配置的时间尺度和间隔单位，并把这些设置写入 `cycledata.csv`；
- 时间缺口会补成规则时间轴，但不会自动插补；
- metadata 和 DAM 列映射目前较为严格；
- 计划评估 Lomb-Scargle 等更多周期图；
- Segment 行号依赖当前 double plot 窗口和选择周期；
- 计划提供打包好的 Windows exe。

## 14. 致谢

本项目的 DAM 测试工作得到[湖北大学脑功能与疾病中心（CBFD）](https://cbfd.hubu.edu.cn/index.htm)
支持。所有示例记录和标签均为合成数据。

## 15. 许可证

CViewer 使用 `GPL-3.0-only`。

参见 [LICENSE](LICENSE) 和
[第三方声明](THIRD_PARTY_NOTICES.zh-CN.md)。

