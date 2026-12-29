# 在项目中实例化一轮研究

按项目需要将完整技能目录复制到目标项目的 `.agents/skills/`。在开发源 `/opt/workstation-config/scientific/` 中，`beads/skills/` 提供三个工作流技能，`computing/skills/` 提供计算和绘图技能，`paper/skills/` 提供论文技能。项目已有同名技能时先对照差异，保留项目定制。

独立实验不需要实例化研究 Formula。研究中的 plan 只核对范围和依赖，无需另建实施计划文档。实验生产使用同项目中的 `scientific-experiment`，需要修改科学定义时使用 `scientific-spec`。采用论文分支的项目继续按需使用其已有 Paper skills、文献库和 LaTeX 工程。

## 选择分支

先核对目标项目的 Beads 库。将 [Formula](../assets/sci-research-study.formula.toml) 放到项目的 `.beads/formulas/`。如果同名文件已存在，先比较内容并保留项目定制。

```bash
bd -C "$project" mol pour sci-research-study --var study='对照实验第一轮' --json
bd -C "$project" mol pour sci-research-study --var study='D10 结果与稿件第一轮' --var paper=true --json
```

这两条命令是两种不同的启动方式。每次 `pour` 都创建一轮工作，用返回的 `new_epic_id` 恢复。各步骤 ID 在返回的 `id_mapping` 中，例如 `sci-research-study.experiment-evidence`。省略 `paper` 或传 `paper=false` 时，只生成 `plan` 和 `experiment-evidence`。传 `paper=true` 才会生成三个论文步骤。

## 接到实际实验产物

在 `plan` 步骤中识别交付范围与当前产品版本。已有生产任务或 Molecule 直接复用。需要生成对照实验时，通过 `scientific-experiment` 生成并取得其返回的 `steps.validate` ID。使用以下两个方向添加依赖：

```bash
bd -C "$project" dep add "$experiment_evidence_id" "$product_validation_id"
bd -C "$project" dep add "$paper_results_id" "$paper_product_validation_id"
bd -C "$project" update "$paper_results_id" --metadata '{"sci_paper_inputs":{"D10a":"d10-r1","D10b":"d10-r1"}}'
```

第一条对本轮实验交付需要等待的每个验收任务执行。论文分支为实际使用的数据逐一添加第二条所示的依赖，再用第三条把预期产品和版本写入 `sci_paper_inputs`，示例中的编号和版本用本轮的值替换。同一验收任务可以服务多个实验或论文工作。若已存在相容的发布记录，查阅报告及实际产物后可以接到已完成的验收任务。连线、版本和覆盖都核对后再关闭 `plan`。

`paper-prepare` 在 `plan` 关闭后即可开始。`paper-results` 等待文稿准备及所引用的数据验收，即使本轮有其他实验仍在运行。按[稿件证据查询方法](../../scientific-experiment/references/project-graph.md#查找稿件所需的实验证据)核对本任务绑定的产物、报告和规范版本。把相关稿件位置和证据交给本轮使用的 Paper skills。Beads 的 `ready` 反映任务依赖，报告内容决定实验结果能支持哪些主张。

## 论文工作与实验返工

- 文献核验和引用绑定走项目现有 Gamma 流程，核验结果按原有来源记录维护。
- 按[项目路径约定](paper-outline.md#项目路径)解析大纲、理论笔记和稿件的位置。调用 Paper skills 时把实际路径和已查到的实验证据一并交给它们。Beads 工作项保留稿件位置、实际采用的 Dxx 版本及报告位置。
- 制图或改图时，按[科研插图与规范同步](../../scientific-experiment/references/project-graph.md#科研插图与规范同步)调用 `scientific-figure-style`。在论文结果和复核步骤检查合图中各 Dxx 与面板的对应关系、各语言稿件的图例说明、图注及正文引用。引用已验收图件时沿用其项目约定。
- 仅调整外观时用 figure-draft 连续试排，不改变稿件绑定。涉及新实验、重分析、正式采用重绘或合图时，按 [已验收产物返工](../../scientific-experiment/references/project-graph.md#已验收产物返工) 处理版本、依赖与归档。完成受影响的稿件绑定后，以本轮稿件任务为范围运行 `audit`。
- 全部选定工作完成后，Molecule 记录本轮交付。论文正文继续使用 Git 的版本历史。
