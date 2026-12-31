---
name: scientific-study
description: 根据研究目标、交付要求或文章结构起草及调整论文大纲，或在项目的 Beads 库里安排一轮研究。用于整理 paper-outline、选择仅实验或实验加论文、实例化研究 Formula，以及把稿件结果关联到已验收的数据版本。普通改稿使用项目已有的 Paper skills。
---

# Scientific Study

用户要求起草或调整论文大纲时，按[论文大纲起草方法](references/paper-outline.md)维护项目的一份大纲。可以独立起草，验收和任务安排由后续研究工作处理。

单个实验默认由 scientific-experiment 的 task 直接推进。多方案比较可先用 explore，结论采纳后再按需补大纲和产品。已有任务不重复拆分。

需要统筹实验交付、多个阶段或论文分支时，使用 [研究 Formula](assets/sci-research-study.formula.toml) 和 [实例化及连线方法](references/workflow.md)。

1. 根据本轮范围选择仅实验或实验加论文。默认仅实验。已有 Molecule 可以继续推进，新一轮再实例化。
2. 启用论文时，先按[大纲与项目路径约定](references/paper-outline.md#项目路径)定位大纲、稿件和相关理论笔记。用户要求准备大纲且尚无大纲时，用已有研究目标和结构起草。
3. 在 `plan` 步骤中核对本轮的产品、已确认的科学规范和已有实验任务。使用 `scientific-experiment` 安排实验，复用相容的已发布产物。把实验交付接到本轮所需产品的验收任务，把 `paper-results` 接到稿件实际使用的产品版本。理论准备和文献核验可以与实验并行。缺实验数据时，由实验入口评估新增需求。
4. 仅实验的 Molecule 在交付验收后收尾。含论文的 Molecule 同时核对文稿引用的实验版本、实际文献支撑与编译结果。Beads 记录工作状态及证据引用，正文和图表保存在项目文件里。

推进研究时，优先将已就绪、可独立交付的工作分派给多个 Agent 并行推进。例如一边整理论文的理论依据，一边执行已有输入的模拟任务。按 [并行执行约定](../scientific-experiment/references/project-graph.md#并行执行)认领、划分边界并汇总验证结果。新一轮研究、功能演进或依赖库升级时，**以当前版本与先进架构优先**，不必为迁就 Beads 历史记录或旧版实验脚本而保留旧兼容设计。

科研插图由 `scientific-figure-style` 和项目绘图脚本处理，按[论文工作与实验返工](references/workflow.md#论文工作与实验返工)核对规范、图件和稿件。写作、改稿、文献核验、排版和自审沿用项目已有 Paper skills。提交真机任务或对外投稿需要相应的用户授权。
