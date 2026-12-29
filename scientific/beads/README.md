# Beads 科研工作流

[科研技能总览](../README.md) · [概念速查](concepts.md) · [概念详解](docs/concepts.md) · [验证记录](VALIDATION.md)

此目录维护三个科研工作流技能。一个科研项目使用一个 Beads 数据库，保存数据产品、规范、工作依赖及验收证据。

独立实验默认用一个 task 执行与验收，复用规范和产品。需要协调研究交付时再用 `scientific-study` 实例化，按需启用论文。具体实验、数据产品和证据使用 `scientific-experiment` 管理，科学规范使用 `scientific-spec`。论文大纲、正文和产物文件保存在项目中。

## 选择入口

- [新规范](skills/scientific-spec/assets/spec-template.md)使用 Objective、Definition、Validation 三节。保留原规范、固定提交与旧条款 ID。
- [独立实验](skills/scientific-experiment/references/project-graph.md#独立实验)使用 register、task、publish。产品支持自然名称和 Dxx/Sxx 大纲别名。
- [试排图件](skills/scientific-experiment/references/project-graph.md#图件草稿与正式采用)使用 figure-draft，确定采用后才登记版本。
- [比较方案](skills/scientific-experiment/references/project-graph.md#探索与选型)使用 explore、explore-prune-check 与 conclude，无需预先登记论文产品；`drop` / `promote` 结案后可清出工作树，仅保留 Beads 轻量结论与 `git_ref`，不建 `explore/archive/`。
- 升级已有项目时先核对差异，再按[存储约定](skills/scientific-spec/references/beads-storage.md)调整 lint.sections.spec。首次使用 explore 自动合并类型。项目如有固定工作约定，同步注明草稿和探索的范围。

## 开发源与项目数据

- 本目录的模板、参考文件和脚本属于可复用技能资源。
- 每个科研项目使用自己的 Beads 数据库；本源码目录不初始化实验数据库。
- 实验规范完整正文只存入 Beads，查看时按需渲染，不持续同步 `spec.md`。
- 大纲中的 Dxx 和共享 Sxx 通过产品记录进入项目图。实验映射按需从 Beads 生成，产物版本和验证报告可从中定位。
- 代码、论文、数据和 checkpoint 保持各自原有存储位置，规范通过引用关联它们。
- 工作流技能位于 [skills/](skills/)。[计算与绘图](../README.md#计算与绘图)和[论文](../README.md#论文)技能按需选用，也能在未采用 Beads 的项目中独立使用。

## 项目目录约定

优先用用户指定的位置和项目已有约定，例如 `docs/README.md`。项目没有特别约定时，使用以下默认位置。

| 位置 | 用途 |
| --- | --- |
| `docs/planning/paper-outline.md` | 论文主线、章节安排和需要的图表与数据。 |
| `docs/experiment-notes/` | 跨实验复用的模型、记号、假设和简要推导。 |
| `docs/paper/` | LaTeX 稿件、参考文献和引用核验记录。 |
| `.beads/` | 科学规范、产品、工作依赖和验收证据。 |
| `explore/<work>/` | 进行中或搁置的选型材料、脚本和结果记录（结案后可清出）。 |
| `figs/.drafts/<work>/` | 各版草图和输入版本清单。 |

只做计算的项目按需使用理论笔记和 Beads。需要论文大纲时，可以让 `scientific-study` 根据研究目标、交付要求或章节结构起草，并在同一份大纲上迭代。单独起草大纲无需先初始化 Beads。

## 文件入口

- [scientific-study](skills/scientific-study/SKILL.md) 从上层 Formula 生成一轮研究，也可单独起草论文大纲。
- [论文大纲起草方法](skills/scientific-study/references/paper-outline.md) 说明如何从研究目标整理初稿，并把确认后的数据需求接入 Beads。
- [研究工作流用法](skills/scientific-study/references/workflow.md) 说明如何将研究和论文工作接到已验收的实验产物。
- [scientific-experiment](skills/scientific-experiment/SKILL.md) 登记数据需求，创建项目 Molecule，查看实验映射及验收信息。
- [项目操作约定](skills/scientific-experiment/references/project-graph.md) 介绍记录关系、命令和验收报告格式。
- [scientific-spec](skills/scientific-spec/SKILL.md) 管理科学规范。
- [规范规则](skills/scientific-spec/references/scientific-contract.md)：科学语义、约束标识、澄清和变更规则。
- [Beads 存储约定](skills/scientific-spec/references/beads-storage.md)：项目配置、记录字段、命令和已知限制。
- [规范模板](skills/scientific-spec/assets/spec-template.md)：填充后写入 Beads 的正文结构；不是项目输出文件。

## 在项目中使用

从 [科研技能源](../README.md#在项目中使用) 将所需的完整技能目录复制到项目的 `.agents/skills/`，保留项目已有定制。三组技能共用该目录。

- 从 `beads/skills/` 选取工作流技能。`scientific-study` 使用同项目的 `scientific-experiment` 安排实验，需要起草规范时同时复制 `scientific-spec`。只有大纲时，可先用 `experiment.py outline` 只读检查数据产品编号。
- 从 [computing/skills/](../computing/skills/) 选取环境、数值计算、包开发或绘图技能。制作论文插图时按[科研插图与规范同步](skills/scientific-experiment/references/project-graph.md#科研插图与规范同步)使用 [scientific-figure-style](../computing/skills/scientific-figure-style/SKILL.md)。实验地图使用单独的[状态标记与配色](skills/scientific-experiment/references/project-graph.md#html-实验地图的配色)。
- 从 [paper/skills/](../paper/skills/) 选取写作、文献核验、排版或审阅技能。论文分支按[稿件取证约定](skills/scientific-experiment/references/project-graph.md#查找稿件所需的实验证据)使用已验收产品。

## 验证

已实测接口的基线是 `bd 1.4.0`（支持 embedded Dolt 与系统托管 Dolt Server 模式；原 `1.3.4` 基线已验证并迁移）。Python 校验器只使用标准库。在本目录中运行下列检查。

```bash
python3 skills/scientific-spec/evals/test_check_spec.py
python3 skills/scientific-experiment/evals/test_workflow.py
python3 skills/scientific-experiment/evals/test_lightweight.py
python3 skills/scientific-study/evals/test_study.py
```

以下命令通过项目的 Beads 库读取目标规范。

```bash
set -o pipefail
bd -C /path/to/project --readonly show SPEC_ID --json |
  python3 skills/scientific-spec/scripts/check_spec.py
```

隔离工作流测试使用合成报告和产物。它验证 Formula、项目内依赖和发布校验，科学结果由实际项目的验证程序判定。

实验工作流和规范 skill 的验证结果见 [VALIDATION.md](VALIDATION.md)。
