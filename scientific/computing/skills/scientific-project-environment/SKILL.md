---
name: scientific-project-environment
description: 管理纯 Julia 科学计算与绘图项目的运行环境。用于选择系统 Julia 或预编译镜像（julia-img）、管理 Project.toml / Manifest.toml、接入共享量子计算包（QuKit / QuantumToolboxAddons）、安装字体，以及避免引入 CondaPkg / Python 环境。
---

# Scientific Project Environment

## 核心原则

- **纯 Julia 栈**：计算、硬件交互、数据分析与论文出图全部使用系统级 Julia（`/usr/local/bin/julia`）与共享预编译镜像（`/usr/local/bin/julia-img`），**不再为新项目引入 `CondaPkg`、Python 虚拟环境或 Matplotlib**。
- 环境属于项目根目录（包含 `Project.toml` / `.git` 的目录），不属于当前 shell 工作目录。
- 数值计算依赖锁定在项目本地 `Project.toml` + `Manifest.toml` 中，禁止污染全局 Julia 环境。

## 定位项目根目录

优先以包含以下文件或目录的位置为项目根：

- `Project.toml`
- `.git`

当前目录可能是 `src/`、`scripts/` 等子目录；后续所有路径与 `--project=` 参数均相对于项目根目录解析。

## Julia 计算环境

常规数值计算、测试与包开发使用系统级 Julia + 项目本地环境：

```bash
julia --project=<project-root> --startup-file=no ...
```

已有 `Project.toml` 时恢复依赖：

```bash
julia --project=<project-root> --startup-file=no \
  -e 'using Pkg; Pkg.instantiate()'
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

### 多线程与 BLAS 约定

- 多线程计算时按物理核数设置 `--threads`（或 `JULIA_NUM_THREADS`），避免直接拉满超线程逻辑核数导致屏障同步退化。
- 仅在独占整机运行单个大型多线程任务时在命令前临时加 `JULIA_EXCLUSIVE=1`，不写入全局环境，也不用于多进程或多人共享并发场景。
- 使用多进程并行（或多线程内含高频小矩阵 BLAS 调用）时，将单进程 BLAS 线程数设为 `1`（`OPENBLAS_NUM_THREADS=1` / `BLAS.set_num_threads(1)`）。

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

项目内不要：

- 新增 `CondaPkg.toml` / `.CondaPkg/`、`.venv/`、`venv/` 或系统 `pip install`
- 在个人目录下自装私有 `julia` / `juliaup`
- 裸运行 `julia -e` 落入全局 Julia environment
- 在 `Project.toml` `[sources]` 中硬编码个人家目录或工作站私有开发路径
