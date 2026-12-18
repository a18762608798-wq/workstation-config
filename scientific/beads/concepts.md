# Beads 基础概念

Beads 用条目和依赖关系记录工作。日常先看 **Issue、Dependency、Type、Status 和 Ready**，就能知道有哪些工作、彼此如何关联，以及当前可以先做什么。

## 1. 核心数据模型

| 概念 | 含义 |
| --- | --- |
| Issue / Bead | 一条带 ID 的记录，可以是任务、缺陷、规范或数据产品。 |
| Issue Type | 条目的用途。Beads 内置 `task`、`bug`、`epic` 等类型。项目可通过 `types.custom` 加入 `spec` 等自定义类型。 |
| Dependency | 两条 issue 之间的关系，例如一项工作要等另一项工作验收。 |
| Dependency Type | 关系的含义。`blocks` 表示必须等待，`parent-child` 表示父子结构，`related` 表示一般关联。 |

## 2. Issue 的属性

| 属性 | 含义 |
| --- | --- |
| Status | 条目当前的状态，例如 `open`、`in_progress`、`closed`。项目可通过 `status.custom` 扩展状态。 |
| Priority | 优先级，从 P0 到 P4，P0 最高。 |
| Assignee | 当前负责人，可以是成员或 Agent。 |
| Label | 用于分类和筛选的标签。 |
| 内容字段 | 标题、正文、设计说明、备注和验收条件等。 |
| Comment | 随条目保存的协作讨论。 |

例如，「实现登录」可以是一条类型为 `task`、状态为 `open` 的 issue。它的正文说明工作内容，验收条件说明怎样确认实现达标。

## 3. 任务组织与查询

| 概念 | 含义 |
| --- | --- |
| Epic | 一种可以组织多项子任务的 issue 类型。 |
| Ready | 根据状态和阻塞依赖计算出的可开始工作，可用 `bd --readonly ready` 查询。 |
| Blocked | 任务正在等待前置条件，可用 `bd --readonly blocked` 查看受阻条目。`blocked` 也是可以显式设置的状态。 |
| Graph | 由条目和依赖关系组成的图，可以沿边追查前置任务或验收。 |

例如，「确认登录接口」通过 `blocks` 阻塞「实现登录」。接口任务关闭后，若实现任务的其他前置条件也已满足，它就可以出现在 `bd --readonly ready` 的结果里。

```bash
bd --readonly ready
bd --readonly blocked
bd --readonly show ISSUE_ID
```

## 4. 可复用工作流

| 概念 | 含义 |
| --- | --- |
| Formula | 用 TOML 或 JSON 声明工作步骤、参数和依赖的文件。 |
| Proto | 从 Formula 编译出来、可以实例化的模板。 |
| Molecule | 一轮具体的、持久保存的工作流，包含实际的 issue 和依赖。 |
| Wisp | 以临时条目保存的工作流实例。 |
| Gate | 等待人工批准、定时条件或外部检查完成的同步节点。 |

例如，发布 Formula 可以定义构建、验证和发布三个步骤。每次发布都可以从同一模板生成新的 Molecule，由各自的 issue 记录进度。

## 5. 存储与版本

Dolt 是 Beads 的底层版本化数据库。条目和依赖保存在库中，Dolt 历史保存提交后的数据版本，事件记录条目的创建、修改和关闭等操作。

不同机器或工作副本也可通过配置好的 Dolt 远端交换版本。官方文档介绍了依赖图、可执行任务和工作流的完整用法。 [How Beads Works](https://github.com/gastownhall/beads/blob/v1.4.0/docs/core-concepts/index.md)
