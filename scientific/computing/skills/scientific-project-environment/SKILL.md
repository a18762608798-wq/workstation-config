---
name: scientific-project-environment
description: 管理纯 Julia 科学计算与绘图项目的运行环境。用于选择系统 Julia 或预编译镜像（julia-img）、管理 Project.toml / Manifest.toml、接入共享量子计算包（QuKit / QuantumToolboxAddons）、安装字体，以及避免引入 CondaPkg / Python 环境。仅编写数值算法、调整科研绘图样式或进行论文排版时不触发。
---

# Scientific Project Environment

## 核心原则

- **纯 Julia 栈**：计算、硬件交互、数据分析与论文出图全部使用系统级 Julia（`/usr/local/bin/julia`）与共享预编译镜像（`/usr/local/bin/julia-img`），**不再为新项目引入 `CondaPkg`、Python 虚拟环境或 Matplotlib**。
- **当前版本与先进架构优先**：依赖与共享库（如 `QuKit.jl`、`QuantumToolboxAddons.jl`）升级时，直接切到当前最新版本并按新架构更新代码；**不必为兼容旧版库、旧脚本或 Beads 历史记录而锁死旧版本或保留兼容分支**。
- 数值计算依赖锁定在项目本地 `Project.toml` + `Manifest.toml` 中，禁止污染全局 Julia 环境。

## 定位项目根目录

优先以包含 `Project.toml` 或 `.git` 的位置为项目根。即使当前目录是 `src/`、`scripts/` 等子目录，后续所有路径与 `--project=` 参数仍相对于项目根解析。

## Julia 计算环境

常规数值计算、测试与包开发使用系统级 Julia + 项目本地环境（已有 `Project.toml` 时用 `Pkg.instantiate()` 恢复依赖）：

```bash
julia --project=<project-root> --startup-file=no ...
julia --project=<project-root> --startup-file=no -e 'using Pkg; Pkg.instantiate()'
```

添加依赖时通过该项目的 `Pkg` 修改 `Project.toml`，禁止把本机个人路径（如 `/home/<user>/...` 或 `/srv/projects/users/...`）写进共享项目的 `[sources]`。

### 共享量子计算库（按 Git URL 接入）

量子电路模拟、测量分组/去随机化/经典阴影/随机测量估计、真机拓扑基准与 Quafu 提交通道，以及多体 ED/DMRG 优先使用团队维护的两个纯 Julia 库：

- **`QuKit.jl`**（workspace 子包：`QuKitCore`、`QuKitAer`、`QuKitAddons`、`QuKitQuafu`）：
  ```julia
  using Pkg
  Pkg.add(url="https://github.com/a18762608798-wq/qukit.git", subdir="lib/QuKitCore", rev="main")
  Pkg.add(url="https://github.com/a18762608798-wq/qukit.git", subdir="lib/QuKitAer", rev="main")
  Pkg.add(url="https://github.com/a18762608798-wq/qukit.git", subdir="lib/QuKitAddons", rev="main")
  Pkg.add(url="https://github.com/a18762608798-wq/qukit.git", subdir="lib/QuKitQuafu", rev="main")
  ```
- **`QuantumToolboxAddons.jl`**（多体 ED、自旋扇区、批处理 DMRG）：
  ```julia
  Pkg.add(url="https://github.com/a18762608798-wq/QuantumToolboxAddons.git", rev="main")
  ```

### 多线程、BLAS 与 GPU/CUDA 弱检测约定

- 多线程计算按物理核数设置 `--threads`（或 `JULIA_NUM_THREADS`），避免拉满超线程逻辑核；仅独占整机单任务时临时加 `JULIA_EXCLUSIVE=1`；多进程并行或高频小矩阵 BLAS 调用设 `OPENBLAS_NUM_THREADS=1` / `BLAS.set_num_threads(1)`。
- **GPU/CUDA 弱检测与 GPU 优先**：存在 GPU 正收益的批量/大规模计算（如批量 ED/DMRG、大态矢模拟、密集矩阵/张量运算）时，不要出于通用性默认锁死 CPU；采用 CUDA 弱检测（仅在 `CUDA` 可加载且 `CUDA.functional()` 时启用）并默认 `device=:auto` 优先走 GPU，无 GPU 或无正收益小任务自动回退 CPU，同时保留显式 `device=:cpu/:gpu` 开关便于核验。

## 论文出图与共享预编译镜像（`julia-img`）

工作站提供免冷启动的共享预编译 Sysimage 入口 `/usr/local/bin/julia-img`（执行 `julia-img list` 查看全部镜像与预编译包清单）：

- **绘图出图**（`CairoMakie`、`LaTeXStrings`、`Colors`、`NPZ`、`JSON3`、`CSV`、`DataFrames` 等，首图渲染约 1–5 s）：
  ```bash
  julia-img plot <project-root>/scripts/plot_all.jl
  ```
- **量子多体探索/脚本加速**（`ITensors`、`ITensorMPS`、`QuantumToolbox`、`QuantumClifford` 等）：
  ```bash
  julia-img quantum <script.jl>
  ```
- 绘图脚本无需把 `CairoMakie` 加进计算项目的 `Project.toml`（保持计算环境轻量），直接用 `julia-img plot` 运行即可；配套字体通过以下命令安装到项目根目录：
  ```bash
  bash /opt/workstation-config/scientific/install-fonts.sh <project-root> plot
  ```

## 禁止

- 新增 `CondaPkg.toml` / `.CondaPkg/`、`.venv/`、`venv/` 或系统 `pip install`
- 在个人目录下自装私有 `julia` / `juliaup`
- 裸运行 `julia -e` 落入全局 Julia environment
- 在 `Project.toml` `[sources]` 中硬编码个人家目录或工作站私有开发路径
