# 科研技能

这里统一维护 14 个技能。项目可以单独选用计算和论文技能，也可以通过 Beads 协调研究、实验交付和稿件取证。各组的 `skills/` 保存开发源，项目用到的技能放在本项目的 `.agents/skills/` 下。功能演进、重构与依赖库更新一律以**当前版本和先进架构优先**，不必兼容旧版库、旧脚本或 Beads 历史记录（历史记录仅作只读溯源）。

## Beads 工作流

[工作流入口](beads/README.md) · [概念速查](beads/concepts.md) · [概念详解](beads/docs/concepts.md) · [验证记录](beads/VALIDATION.md)

| 技能 | 用途 |
| --- | --- |
| [scientific-study](beads/skills/scientific-study/SKILL.md) | 起草大纲，统筹一轮研究及可选的论文工作 |
| [scientific-spec](beads/skills/scientific-spec/SKILL.md) | 维护科学定义、约束和规范版本 |
| [scientific-experiment](beads/skills/scientific-experiment/SKILL.md) | 管理探索、独立实验、产品、图件迭代与验收 |

## 计算与绘图

工作站科研项目默认优先考虑 GPU。CUDA 可用时，根据本机已有经验、任务规模和所需精度，对预期有收益的任务优先选 GPU。拿不准时再比较代表性任务的端到端耗时。CUDA 不可用或预计 CPU 更合适时，自动模式使用 CPU。项目入口尊重显式指定，记录实际设备，并将 `:gpu` 或 `:cpu` 传给共享库。共享库中省略 `device`、传 `:auto` 或 `:cpu` 都走 CPU，仅显式 `:gpu` 请求 GPU。

| 技能 | 用途 |
| --- | --- |
| [scientific-project-environment](computing/skills/scientific-project-environment/SKILL.md) | 管理纯 Julia 计算与 `julia-img` 绘图环境（接入 `QuKit` / `QuantumToolboxAddons`，不再引入 `CondaPkg`） |
| [scientific-research-computing](computing/skills/scientific-research-computing/SKILL.md) | 设计、实现和复查纯 Julia 数值实验与绘图脚本 |
| [scientific-package-development](computing/skills/scientific-package-development/SKILL.md) | 开发可复用的 Julia 包和公共接口 |
| [scientific-figure-style](computing/skills/scientific-figure-style/SKILL.md) | 管理 Julia `CairoMakie`（`FigureStyle.jl` + `julia-img plot`）科学绘图与矢量导出。默认 Sugawa 色板、Times New Roman + STIXGeneral 字体 |

## 论文

| 技能 | 用途 |
| --- | --- |
| [paper-assembly](paper/skills/paper-assembly/SKILL.md) | 协调整篇论文与实验证据 |
| [paper-writing-section](paper/skills/paper-writing-section/SKILL.md) | 撰写章节，维护[共同写作规则](paper/skills/paper-writing-section/references/writing-policy.md) |
| [paper-gamma-hunter](paper/skills/paper-gamma-hunter/SKILL.md) | 通过 Gamma 核验文献并绑定引用 |
| [paper-figure-layout](paper/skills/paper-figure-layout/SKILL.md) | 安排 LaTeX 图表位置和组合布局 |
| [paper-latex-formatting](paper/skills/paper-latex-formatting/SKILL.md) | 管理模板、排版和编译前检查 |
| [paper-revision](paper/skills/paper-revision/SKILL.md) | 根据反馈修订稿件 |
| [paper-self-review](paper/skills/paper-self-review/SKILL.md) | 自审论文和核查证据 |

## 在项目中使用

在项目根目录执行以下示例。按需把 `group` 设为 `beads`、`computing` 或 `paper`，并选取该组中的技能。保留完整的技能目录和原有名称，各组在项目中共用同一层目录，便于技能之间互相引用。

```bash
source_root="/opt/workstation-config/scientific"
group=computing
skill=scientific-figure-style
source_dir="$source_root/$group/skills/$skill"
target=".agents/skills/$skill"
if [[ -e "$target" || -L "$target" ]]; then
    diff -ru --exclude=__pycache__ "$source_dir" "$target"
else
    mkdir -p .agents/skills
    cp -a -- "$source_dir" "$target"
fi
```

已有同名技能时示例只显示差异。更新时保留项目定制，按需合并改动。Beads 项目可按[工作流说明](beads/README.md#在项目中使用)选择配套技能。

论文技能共享写作规则、引用检查脚本和排版参考。整篇写作时建议一起复制七个 `paper-*` 目录。涉及文献时再按项目需要使用 Gamma MCP 和已有的文献检索技能。

### 字体

从开发源运行 [install-fonts.sh](install-fonts.sh)。将下列命令的 `.` 替换为项目根目录即可在其他位置调用。

```bash
bash /opt/workstation-config/scientific/install-fonts.sh . plot
```

- `plot` 安装 STIXGeneral / STIXNonUnicode-Italic 数学字体及 [LICENSE_STIX](computing/assets/fonts/stix/LICENSE_STIX)，并从本地复制 Times New Roman 四种字形。公开仓库中的绘图安装需要将 `WORKSTATION_TIMES_FONT_DIR` 设为存放四份获授权 TTF 文件的本地目录。文件名见 [Times New Roman 授权与配置说明](computing/assets/fonts/times-new-roman/README.md)。
- `paper` 安装 Noto Serif CJK SC 常规体、粗体和 [LICENSE](paper/assets/fonts/noto-serif-cjk/LICENSE)。
- `all` 一次检查并安装两组。内容相同的文件会跳过，发现冲突时在复制前停止。

保留各自的授权说明。编译已嵌入字体的 PDF 插图无需另装绘图字体。

## 维护范围

计算与论文技能分别从旧版科研计算技能包 0.3.0 和论文技能包 0.4.3 提取，字体授权说明保留原包名。后续统一在本目录维护技能源（旧 SDD 历史归档不随公共源分发）。项目自己的数据库、数据、图件、绘图脚本和验收记录仍由项目管理。
