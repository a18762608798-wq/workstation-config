# Beads 基础概念与工具定位

> 本文档面向结合 Spec 与多 Agent 协作的工作流，说明 **Beads（`bd` CLI）** 的核心概念、设计动机、数据模型与常用机制。命令与参数以本机已安装的 `bd 1.4.0`（兼容 embedded 与系统托管 Dolt server 模式）为基线；简洁速查表也可参见 [concepts.md](../concepts.md)。

---

## 1. Beads 是什么？起到什么作用？

官方一句话定义是：**"Issues chained together like beads. A lightweight issue tracker with first-class dependency support."**（像珠子一样串在一起的工作项：原生支持依赖关系的轻量级追踪器。）

在传统研发或科研中，常见做法是靠“聊天上下文 + `spec.md` + `tasks.md` + 各类进度看板”推进工作。这种方式在长周期或多 Agent 并行时容易出现四个问题：

1. **上下文丢失**：任务一长，Agent 容易忘记前置条件或漏掉未完成子项。
2. **依赖靠人工/长文维护**：哪一步能并行、哪一步必须等前置完成，需要通读整份 Markdown 才能判断。
3. **多份文档状态漂移**：改了 `spec.md` 忘了同步 `tasks.md` 或状态看板，导致依据不一致。
4. **缺少结构化历史绑定**：很难精确回答“某次实验或代码提交当时依据的是哪一版规范和哪一版输入”。

Beads 在工具链中扮演三个核心角色：

| 角色 | 解决的问题 | 关键机制 |
| --- | --- | --- |
| **外置结构化记忆与调度器** | Agent 无需通读全文即可决定下一步做什么 | `bd --readonly ready --json` 自动计算可执行队列 |
| **单一数据源（Single Source of Truth）** | 避免规范、任务、映射多处同步漂移 | 用统一图数据库保存条目、状态、结构与关系 |
| **带版本历史的因果账本** | 追踪“按哪版规范做、用什么证据验收” | 底层 Dolt commit 历史 + `history` / `--as-of` 回溯 |

> **边界提示**：Beads 只管理**工作图、依赖顺序、状态流转、规范/版本索引与验收证据引用**；源代码、数据产物、LaTeX 文稿等实体文件仍保留在项目原有目录中，真实功能或科学结论仍由项目自身的测试与验证程序判定。

---

## 2. 核心数据模型：Issue / Bead

**Issue**（常称作 **Bead**）是 Beads 中的基本记录单元。它不仅能表示“待办任务”，也可以通过类型扩展表示规范、数据产品或技术决策。

### 2.1 常见内置属性

| 属性 | 说明 | 示例 / 常见值 |
| --- | --- | --- |
| **ID** | 初始化前缀 + 短哈希（或编号） | `sci-a3f2dd`、`bd-42` |
| **Issue Type（类型）** | 决定条目语义；支持通过 `types.custom` 扩展 | 内置：`task`、`bug`、`epic`；自定义：`spec`、`product`、`decision` |
| **Status（状态）** | 条目当前生命周期；支持通过 `status.custom` 扩展 | 内置：`open`、`in_progress`、`blocked`、`closed`；自定义如 `spec_draft:frozen` |
| **Priority（优先级）** | 数值越小优先级越高 | `0`–`4`（`P0` 最高） |
| **Assignee / Lease** | 当前认领者；支持 Agent 认领与心跳续约 | `assignee`、`--claim`、`heartbeat`、`reclaim` |
| **内容字段** | 承载主体说明与讨论 | `title`、`description`、`notes`、`acceptance_criteria`、`comments` |
| **Label & Metadata** | 分类标签与机器可读键值/JSON 元数据 | `labels`、`--set-metadata key=val` |

### 2.2 自定义类型与 `:frozen` 状态

项目可通过 `bd config` 扩展类型和状态。例如在 [scientific-spec 存储约定](../skills/scientific-spec/references/beads-storage.md) 中：

- `types.custom` 加入 `spec`
- `status.custom` 加入 `spec_draft:frozen,spec_confirmed:frozen,spec_superseded:frozen`

这里的 **`:frozen` 状态分类**非常关键：具有 `frozen` 分类的状态**不会进入 `bd ready`**，默认也不会混入常规待办 `bd list`（查询时需显式指定 `--all` 或 `--status`）。这样就可以把“长期规范（Spec）”和“可执行的任务（Task）”安全地存放在同一个库里，而不会污染 Agent 的可执行任务队列。

---

## 3. 依赖图与 Ready 调度

Beads 最核心的能力是把孤立的 Issue 连成**有向依赖图（DAG）**，并自动计算就绪队列。

```mermaid
flowchart LR
    A["前置数据采集 (closed)"] -->|blocks| C["模型拟合与分析 (ready)"]
    B["参数标定 (open)"] -->|blocks| D["真机对照验证 (blocked)"]
    C -->|blocks| D
    S["科学规范 Spec (spec_confirmed)"] -.->|related| C
    S -.->|related| D
```

### 3.1 常用依赖类型（Dependency Type）

`bd dep add` 支持多种边类型，关键是区分**是否阻塞 `bd ready`**：

| 关系类型 | 语义 | 是否阻塞下游进入 `ready` | 典型用途 |
| --- | --- | --- | --- |
| `blocks`（默认） | 前置条目必须先完成（`closed`） | **是** | 任务执行顺序、串行门禁 |
| `parent-child` | Epic 与子任务的层级归属 | 按结构组织 | 把大目标拆分成子任务 |
| `related` / `relates-to` | 弱语义关联 | 否 | 任务引用长期 Spec、关联参考 |
| `validates` | 标明验收/验证对象 | 否 | 把验收任务关联到目标产品或规范 |
| `supersedes` | 新条目替代旧条目 | 否 | 规范或方案迭代替代 |
| `discovered-from` | 执行过程中新发现的衍生工作 | 否 | Agent 在干活时顺手登记新问题 |

> **常见易错点**：
> 1. **方向不要写反**：`bd dep add A B` 等价于 `bd dep add A --blocked-by B`，也等价于 `bd dep B --blocks A`，意思是 **B 阻塞 A（A 依赖 B）**。
> 2. **不要用 `blocks` 把任务直接连到长期 `spec`**：只有 `closed` 状态才会解除 `blocks` 阻塞；`spec_confirmed` 属于 `frozen` 而非 `closed`，若用 `blocks` 相连会导致下游任务永远处于 `blocked`。长期规范应通过 `related`、元数据引用或独立的确认/Gate 节点表达依赖。

### 3.2 `ready` 与 `blocked`

- **`bd --readonly ready`**：只返回状态为 `open` 且**所有 `blocks` 前置条件均已满足**（以及不存在环或未关闭阻塞者）的条目。在多 Agent 协作中，协调 Agent 可以直接从 `ready` 结果里一次性派发多个互不冲突的任务并行执行。
- **`bd --readonly blocked`**：列出当前因前置条件未满足而受阻的条目及阻塞原因。
- **`bd dep cycles` / `bd dep tree <ID>` / `bd graph`**：用于检测依赖环、查看依赖树与整体图结构。

---

## 4. 可复用工作流：Formula、Proto、Molecule、Wisp 与 Gate

当某一类流程需要反复执行（例如“模拟 → 真机采集 → 数据组装 → 验证发布”）时，Beads 提供了类“物态变化”的工作流模板机制：

```mermaid
flowchart LR
    F["Formula (TOML/JSON 声明)"] -->|cook| P["Proto (模板 Epic)"]
    P -->|pour: 固化为液态| M["Molecule (持久化的真实 Issue 图)"]
    P -->|wisp create: 气态| W["Wisp (临时工作流, 可 burn 或 promote)"]
```

| 概念 | 含义与作用 |
| --- | --- |
| **Formula** | 用 TOML 或 JSON 声明工作步骤、参数变量（`{{key}}`）、前置依赖与门禁的文件（例如 `sci-research-study.formula.toml`）。 |
| **Proto** | 由 Formula 编译（`cook`）出来的模板 Epic（带有 `template` 标签），本身不是正在执行的工作。 |
| **Molecule** | 从 Proto 实例化（`pour`）出的一轮具体、持久化的工作流，会在库里创建出真实的 Issue 和 `blocks` 依赖边。同一套 Formula 可以反复 `pour` 出多轮互不干扰的 Molecule（比如分别推进 D08 和 D10 两组实验）。 |
| **Wisp** | 轻量临时工作流（ephemeral），适合一次性探索或高频短流程，完成后可直接 `burn` 清理，或用 `promote` 转正为永久 Bead。 |
| **Gate** | 异步等待条件节点，用于让工作流步骤暂停并等待外部事件，包括五种内置类型：`human`（人工 `bd gate resolve` / `bd close`）、`timer`（超时触发）、`gh:run`（GitHub Actions）、`gh:pr`（PR 合并）、`bead`（等待另一条 Bead 关闭）。 |

此外还支持 `bd mol bond`（组合多个 Proto/Molecule）、`bd mol squash`（压缩归档执行摘要）与 `bd mol distill`（从已有手建 Epic 反向抽取模板）。

---

## 5. 存储架构与版本历史：Dolt

Beads 的底层存储是 **Dolt**（一个具备 Git 风格分支、提交与合并语义的 SQL 数据库）。

### 5.1 Embedded 模式 vs Server 模式

| 模式 | 初始化方式 | 特点与适用场景 |
| --- | --- | --- |
| **Embedded（默认）** | `bd init` | 进程内直连 `.beads/embeddeddolt/`，零配置、无需后台服务；单协调者或文件锁保护下串行写入。 |
| **Server 模式** | `bd init --server` | 连接外部 `dolt sql-server`，适合高并发多写入者场景。 |

### 5.2 版本历史与不可变引用（`ID@COMMIT`）

在 Embedded 模式下，默认每次写入都会自动生成一个 Dolt commit（由 `--dolt-auto-commit` 控制）。这带来两个重要工程能力：

1. **精确时间旅行**：通过 `bd --readonly history <ID> --json` 查看某条记录的提交历史，再用 `bd --readonly show <ID> --as-of <COMMIT> --json` 读回**当时那一刻的正文内容**。
2. **规范与产物的版本绑定**：在结合 Spec 的工作流中，即使一条规范后来被修改并回到 `spec_draft`，已完成的实验或论文任务仍可以通过 `SPEC_ID@DOLT_COMMIT` 精确回溯当时所依据的那一版规范定义。

> **注意事项**：
> - `bd export` / `bd import` 生成的 JSONL 用于导入导出，团队或跨机同步依赖的是 Dolt remote（`bd dolt push` / `bd dolt pull` / `bd sync`）。
> - 在 `bd 1.3.4` / `1.4.0` 实测中，历史 `--as-of` / `history` 读取可能会遗漏 `acceptance_criteria` 和 `metadata` 等辅助字段，因此 `scientific-spec` 约定将完整的规范正文集中存放在 `description` 字段中，确保历史快照完整可读。

---

## 6. 与 `agents/` 中 Spec 工作流的对应关系

原先分别写在 spec、plan 和 tasks 文档中的科学定义、实验任务与验收记录，在本项目中由下列三个技能管理。计算、绘图和论文技能的选用方法见[科研技能总览](../../README.md)。

1. **[scientific-spec](../skills/scientific-spec/SKILL.md)**：用 `spec` 类型 + `description` 保存唯一规范正文，用 `lint.sections.spec` 检查共有标题，按规范版本用 check_spec.py 核对结构，用 `spec_draft` / `spec_confirmed` / `spec_superseded` 控制状态，用 Dolt commit 固定已确认版本。
2. **[scientific-experiment](../skills/scientific-experiment/SKILL.md)**：用 explore 保存选型过程，product 登记独立产品，可用 Dxx/Sxx 或自然名称。普通实验使用 task，图件草稿使用 figure-draft。复杂对照可通过 pour 复用输入与组织依赖；验收通过后用 `publish` 写入验证报告路径、哈希与产物清单；随时用 `map` 动态生成映射报告，不再手工维护 `experiment-map.md`。
3. **[scientific-study](../skills/scientific-study/SKILL.md)**：用上层 Formula 统筹实验分支与论文写作分支，让多个 Agent 从 `bd --readonly ready` 并行认领独立任务，在稿件需要实验数据时直接从产品验收记录反查产物路径及当时的 `SPEC_ID@DOLT_COMMIT`。

---

## 7. 高频命令速查

```bash
# 1. 初始化与状态查看
bd -C /path/to/project init --prefix sci
bd -C /path/to/project --readonly where
bd -C /path/to/project --readonly status

# 2. 只读查询与调度（Agent 常用）
bd -C /path/to/project --readonly ready --json
bd -C /path/to/project --readonly blocked --json
bd -C /path/to/project --readonly list --all --json
bd -C /path/to/project --readonly show <ID> --include-comments --include-dependents --json

# 3. 创建、更新与关闭
bd -C /path/to/project create "任务标题" -t task -p 1 -d "详细描述" --json
bd -C /path/to/project update <ID> --claim --json
bd -C /path/to/project close <ID> --reason "已完成并通过验证"

# 4. 依赖管理与校验
bd -C /path/to/project dep add <下游ID> <前置ID>          # 默认创建 blocks 边
bd -C /path/to/project dep add <任务ID> <SpecID> -t related
bd -C /path/to/project --readonly dep tree <ID>
bd -C /path/to/project --readonly dep cycles
bd -C /path/to/project --readonly lint <ID> --json

# 5. Dolt 版本回溯与工作流
bd -C /path/to/project --readonly history <ID> --json
bd -C /path/to/project --readonly show <ID> --as-of <COMMIT> --json
bd -C /path/to/project --readonly formula list
bd -C /path/to/project --readonly mol show <MOL_ID>
```
