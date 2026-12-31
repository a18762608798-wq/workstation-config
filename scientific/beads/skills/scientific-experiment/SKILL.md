---
name: scientific-experiment
description: 管理项目 Beads 的探索对比、独立实验、产品与输入版本、科研图件迭代和正式发布。用于安排工作、查询映射和核对证据。单独维护科学定义使用 scientific-spec。
---

# Scientific Experiment

先核对目标项目、已有记录和用户授权。只读请求使用 `bd --readonly`、`outline`、`map` 或 `audit`。脚本需要 Python 3.10+、系统文件锁和项目 Beads 库。接口见[项目操作约定](references/project-graph.md)。

## 选择最少的工作记录

- 一次性演草可留在会话中。需要跨会话保留比较结论（含负结果）时用 [explore](references/project-graph.md#探索与选型)，按[探索目录约定](references/project-graph.md#探索目录约定)放入 `explore/<work>/`。未定方案不预占大纲编号、不建正式规范。`drop` / `promote` 结案且经 `explore-prune-check` 确认无不可再生文件与断链后，可清出工作树、仅保留 Beads 轻量结论与 `git_ref`，不建 `explore/archive/`。不得以探索名义改动正式文件或提交未经授权的真机任务。
- **独立实验默认一个 task**。复用或登记可独立交付、验收、引用或共用的产品。先核对输入版本和已有结果，绑定已确认的 `SPEC_ID@DOLT_COMMIT`，再用 [task](references/project-graph.md#独立实验) 完成实现、计算与验证。没有论文大纲也能登记产品。技术细节记在工作项，跨实验复用的选择才单列 decision。
- 只在确有分工、阻塞或可复用的阶段时拆任务。真机与模拟对照可用 [pour](references/project-graph.md#生成与推进工作) 复用输入与连线。跨实验或稿件统筹按需用 scientific-study。按[并行执行约定](references/project-graph.md#并行执行)协调独立任务。涉及长时计算、真机提交时遵循项目授权。
- 保留既有 Dxx/Sxx 和产品来源。`outline` 解析需求，`register` 支持自然名称与大纲别名。跨扫描线共用的批次、归一化和统计窗口保持在同一份科学定义内。科学条件变化先用 scientific-spec 更新相关规范。
- **当前版本与先进架构优先**：功能演进、依赖库升级或实验代码重构时，直接采用当前最新库版本与先进架构，**不必兼容旧版库接口、旧脚本或 Beads 历史记录**；历史已结案/已发布的 Beads 记录仅作只读溯源快照，不要为迁就历史任务或旧产物格式保留兼容层、旧字段或版本分支（口径更新时直接登记新任务/新版本）。
- 改图先按[图件草稿与正式采用](references/project-graph.md#图件草稿与正式采用)使用 scientific-figure-style。中间版在草稿目录迭代。正式采用时检查图义、归档和稿件引用。
- 用 [publish](references/project-graph.md#验收报告与映射) 登记通过验证的实际报告和产物，脚本会关闭验收任务。返工后用 audit 复查。map 按需展示来源、版本和证据，HTML 视图沿用[地图配色](references/project-graph.md#html-实验地图的配色)。历史任务勾选和文件存在性均不能代替科学验收。
