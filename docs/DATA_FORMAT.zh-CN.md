<p align="right">
  <a href="DATA_FORMAT.md"><kbd>English</kbd></a>
  &nbsp;|&nbsp;
  <a href="DATA_FORMAT.zh-CN.md"><kbd>简体中文</kbd></a>
</p>

# 数据格式

## 1. 项目目录

一个项目就是一个目录，其中包含一个 metadata 工作簿和一个或多个 DAM 文本文件：

```text
my-project/
  metadata.xlsx
  Monitor1.txt
  Monitor2.txt
  cycledata.csv        # 可选；由 CViewer 创建或更新
```

文件名根据 metadata sheet 中的 `file` 字段匹配。工作簿和 sheet 名称可在
**Project setup** 中修改。

## 2. Metadata 工作簿

默认工作簿为 `metadata.xlsx`，默认 sheet 为 `metadata`。该 sheet 必须按以下
顺序包含这些列：

| 位置 | 列名 | 预期内容 |
|---:|---|---|
| 1 | `file` | DAM 文件名，例如 `Monitor1.txt` |
| 2 | `region_id` | DAM 通道整数编号 |
| 3 | `dead` | `Yes` 或其他值；`Yes` 可被过滤 |
| 4 | `genotype` | 显示和分组标签 |
| 5 | `experiment_group` | 实验分组标签 |
| 6 | `start_datetime` | `YYYY-MM-DD HH:MM:SS` |
| 7 | `stop_datetime` | `YYYY-MM-DD HH:MM:SS` 或 `YYYY-MM-DD` |
| 8 | `sex` | 显示用 metadata |
| 9 | `temperature` | 显示用 metadata |
| 10 | `rearing` | 显示用 metadata |
| 11 | `DD_start` | 显示用 metadata |
| 12 | `LD_days` | 分析窗口前经过的 LD 天数 |

具有相同 `file`、`genotype` 和 `experiment_group` 的行会显示为同一组。该组中的
`region_id` 每页最多显示 20 个。

## 3. DAM 文本文件

文件使用 TAB 分隔，每分钟一行，至少包含 10 个固定列和若干 activity channel。
读取器使用前三列作为行编号、日期和时间：

| 从 1 开始的列号 | 含义 |
|---:|---|
| 1 | 行/记录编号 |
| 2 | 日期，格式 `DD Mon YY`，例如 `01 Jan 24` |
| 3 | 时间，`HH:MM:SS` |
| 4-10 | 提取时保留的固定 DAM 字段 |
| 11 起 | Activity channel 1、2、3…… |

对于 metadata 中的 Region ID `r`，CViewer 读取从 1 开始的 DAM 第 `r + 10`
列。例如 Region 1 对应第 11 列。Region ID 在每个 Monitor 文件中都从 1 重新
开始。合成数据包含两个 Monitor，每个有 32 个 activity channel，共选择 64 条
轨迹。

预期采样间隔为一分钟。时间戳缺口超过 110 秒时，CViewer 会插入对齐占位行，
保持时间轴规则；不会自动插补 activity 值，因此完整分析应使用连续记录。

## 4. 时间对齐

每条 metadata 行从 `start_datetime` 开始提取。如果 `LD_days` 不为零，会先跳过
对应天数。提取窗口长度来自配置中的 `time_shifting`。

日相位会归一化到声明开始时间之前最近的午夜。分析器随后使用每分钟 activity。
默认周期图会先把连续 6 分钟合并为一个 bin，再构造候选周期。

## 5. 预期输出

`cycledata.csv` 保留 12 个 metadata 字段，并增加：

| 列名 | 含义 |
|---|---|
| `periodic_pattern` | 手工设置的 `True`、`False` 或空/未知 |
| `chi2_power` | 超过阈值的周期图功率占比 |
| `chi2_cycle` | `Qp` 最大的周期 |
| `max_Qp` | 最大 chi-square periodogram 统计量 |
| `P_value` | 最大周期显著性，使用 `-log10(P)` |
| `select_cycle` | 人工选择的周期 |
| `select_Qp` | 人工周期处的 `Qp` |
| `select_P` | 人工周期处的 `-log10(P)` |
| `segment` | 分号分隔的 Segment 记录 |

参考输出位于 `examples/expected/cycledata.csv`。

`examples/cycledata.csv` 是可以直接打开的演示项目标注表，包含少量合成 Segment
字符串，用于测试标签高亮，无需先手工创建标注。

## 6. Segment 格式

单条记录格式为：

```text
operate|cycle|start_row-end_row
```

`operate=1` 表示 Adopt，`operate=0` 表示 Discard。多条记录使用分号连接。GUI
中的行范围两端都包含。行号对应当前重复周期图的显示行，行宽由小时单位的
`cycle` 决定；它们不是原始 DAM 时间戳。

`tools/collector/` 中的演示 collector 会把显示行范围转换为原始序列范围。转换后
使用多长的上下文窗口仍由具体任务决定。

## 7. 算法假设

周期图采用 Sokolove-Bushell 构造。候选周期在配置范围内测试，`Qp` 衡量组间
方差相对于总方差的比例。`P (-log10)` 由自由度为“bin 数量减 1”的 chi-square
分布计算。

合成轨迹包含 23.5、24 和 24.5 小时周期成分。实验从 09:00 开始，活动峰在早晨，
仅用于界面和回归测试，不代表生物学结论。

