<p align="right">
  <a href="INSTALLATION.md"><kbd>English</kbd></a>
  &nbsp;|&nbsp;
  <a href="INSTALLATION.zh-CN.md"><kbd>简体中文</kbd></a>
</p>

# CViewer 零基础手动安装与首次运行

本文面向第一次使用 Python、Anaconda、PyCharm 或命令行安装项目的用户。
示例以 Windows 为准。

## 1. 安装前提

CViewer 本身是 Python 源码，不是双击即可运行的独立程序。运行它需要：

1. Python 解释器；
2. PyQt6、NumPy、pandas、SciPy 等第三方库；
3. CViewer 源码和 QSS/图标资源；
4. 一个包含 DAM 数据和 metadata 的项目目录。

Anaconda 用来管理 Python 和独立的软件环境，避免不同项目互相覆盖依赖。

## 2. 安装 Anaconda

1. 打开 Anaconda 官方下载页，下载 Windows 64-bit 安装程序；
2. 按默认选项安装；
3. 安装完成后，从开始菜单打开 **Anaconda Prompt**；
4. 输入：

   ```powershell
   conda --version
   ```

如果显示版本号，例如 `conda 25.x.x`，说明 Conda 已可用。若 Windows
PowerShell 提示找不到 `conda`，优先使用 **Anaconda Prompt**，而不是修改
系统环境变量。

## 3. 获取 CViewer

假设 CViewer 目录为：

```text
D:\path\to\CViewer
```

在 Anaconda Prompt 中进入该目录：

```powershell
cd /d D:\path\to\CViewer
dir
```

- `cd`：切换当前目录；
- `/d`：Windows 下允许同时切换盘符；
- `dir`：列出文件，用于确认当前目录正确。

目录中应能看到：

```text
README.md
requirements.txt
src\
assets\
examples\
```

## 4. 创建独立 Conda 环境

```powershell
conda create -n cviewer python=3.12 -c conda-forge
```

参数解释：

- `create`：创建新环境；
- `-n cviewer`：环境名为 `cviewer`；
- `python=3.12`：指定 Python 版本；
- `-c conda-forge`：从 conda-forge 通道查找软件包。

创建过程中输入 `y` 确认。完成后激活：

```powershell
conda activate cviewer
```

检查当前 Python 是否来自新环境：

```powershell
python --version
where python
```

`where python` 的第一行应指向名称中含 `cviewer` 的环境目录。

## 5. 安装依赖

先升级 pip：

```powershell
python -m pip install --upgrade pip
```

安装项目依赖：

```powershell
python -m pip install -r requirements.txt
```

参数解释：

- `-m pip`：调用当前 Python 环境里的 pip，避免装到其他 Python；
- `install`：安装软件包；
- `-r requirements.txt`：读取项目声明的全部依赖和版本范围。

安装完成后检查：

```powershell
python -m pip check
```

正常结果应包含：

```text
No broken requirements found.
```

## 6. 运行示例

仍在 CViewer 根目录：

```powershell
python src\cviewer.py
```

`python` 运行主程序，`src\cviewer.py` 是 GUI 入口。不要直接在资源管理器里双击
`.py` 文件，因为可能不是当前 Conda 环境。

程序打开后：

1. 选择 **File > Open project**；
2. 选择仓库中的 `examples` 文件夹；
3. 示例包含两台 Monitor 和 32 个 Region，因此主界面每页显示 20 条轨迹，并可
   翻到第二页的 12 条；
4. 使用 **Txt name** 切换 Monitor 分组；
5. 使用 **Region group** 切换 20 条轨迹的分页；
6. 右键任一张图的外层图表 Widget，选择 **Detailed info** 或
   **Adjust cycle**；
7. 示例 `cycledata.csv` 带有合成 Segment，可点击标签测试高亮；
8. 选择 **File > Save** 保存。

## 7. 使用自定义项目

建立以下目录：

```text
my-experiment\
  Monitor1.txt
  Monitor2.txt
  metadata.xlsx
```

然后选择 **File > Open project** 打开 `my-experiment`。

metadata 工作簿默认名称为 `metadata.xlsx`，默认 sheet 名称为 `metadata`。
如果你的实验模板不同，先打开 **File > Project setup**：

- **Time shifting (day)**：最多读取并显示多少天；
- **Xlsx name**：metadata 文件名；
- **Sheet name**：工作簿中的 sheet 名称；
- **Language**：当前主要可用语言为 English。

点击 **Submit** 保存项目设置。

metadata 和 DAM 文件的字段要求见
[DATA_FORMAT.zh-CN.md](DATA_FORMAT.zh-CN.md)。

## 8. 配置文件位置

CViewer 把本地配置保存为：

```text
CViewer\config.local.json
```

它位于仓库根目录，不在 `src\`。代码以当前源文件为基准计算仓库根目录，因此
从命令行或 PyCharm 启动时，不依赖终端当前所在目录。

`config.local.json` 被 `.gitignore` 排除，不会上传 GitHub。它保存最近打开的
项目、CSV 路径、CSP 参数和双图参数。删除这个文件后，下次启动会重新生成默认
配置，因此不会自动打开旧项目。

如果 PyCharm 启动后没有恢复设置，请确认运行配置里的脚本是：

```text
D:\path\to\CViewer\src\cviewer.py
```

## 9. 常见问题

### 9.1 `conda` 不是可识别命令

先使用开始菜单中的 **Anaconda Prompt**。不要为了临时解决问题随意修改系统
Path。

### 9.2 PyQt6 导入成功但没有窗口

确认运行在桌面会话中，而不是远程无桌面终端。无显示环境只能运行测试中的
offscreen 模式，不适合正常使用 GUI。

### 9.3 打开项目时报 metadata 或 sheet 不存在

检查 **File > Project setup** 中的工作簿名称和 sheet 名称，并确认文件就在
项目目录中。

### 9.4 修改依赖版本后程序异常

重新激活环境并执行：

```powershell
python -m pip install -r requirements.txt
python -m pip check
```

## 10. Agent 自动环境准备提示词

可以直接使用
[中文环境准备提示词](INSTALLATION_AGENT_PROMPT.zh-CN.txt)。它要求 Agent
先检查、再执行，避免覆盖已有 Conda 环境。

```text
请帮我在 Windows 上配置并验证 CViewer。

项目目录：<替换为 CViewer 的绝对路径>
已有 Conda 安装路径（如果知道）：<可选>

要求：
1. 先检查 conda、现有环境和项目目录，不要删除或覆盖任何已有环境；
2. 优先使用或创建名为 cviewer 的 Python 3.12 Conda 环境；
3. 激活环境后从项目 requirements.txt 安装依赖，并运行 pip check；
4. 从 CViewer 根目录运行 python src/cviewer.py，确认 GUI 能启动；
5. 使用 examples 作为测试项目，确认 Txt name、Region group 分页、右键菜单
   和 Adjust cycle 可打开；
6. 运行项目单元测试和 tests/smoke_gui.py --offscreen；
7. 不修改原始数据，不执行 git init、commit 或 push；
8. 每一步先说明命令目的，失败时给出实际错误和环境信息。
```

如果 Agent 没有图形桌面权限，应完成依赖安装、单元测试和 offscreen 测试，并
明确说明无法人工检查 GUI 窗口。

