# 项目实验图

一个科研项目使用一个 Beads 数据库。项目级映射由产品、工作和产物证据生成。每一轮可独立推进的工作可以有一个 Molecule，跨 Molecule 的资源和任务留在原项目库中共享。

| 对象 | 存储和用途 |
|---|---|
| 论文需求 | 大纲保管论文组织与需求，产品 Bead 保留原始 Dxx/Sxx 编号及来源引用。 |
| 数据产品 | `product` 类型的 pinned 记录，以 `sci_product` 查找。派生视图使用 `sci_view_of` 引用源产品。 |
| 科学定义 | `spec` 保留完整正文和条款 ID。执行工作绑定已确认的 `SPEC_ID@DOLT_COMMIT`。共享规范可供多个产品和工作引用。 |
| 技术选择 | 可复用且有独立生命周期的设计用 `decision` 保存，下游用 `related` 引用。单项工作的实现安排直接记录在 对应 issue。 |
| 可执行工作 | 用 task/bug 表达独立交付，使用原生 `blocks` 排顺序，使用 `validates` 标明验收对象。Formula 每次实例化得到一组这样的工作。 |
| 验收与产物 | 文件继续保存在原项目。验收 task 保存报告位置及其哈希、规范版本、输入版本、产品版本与输出文件清单。 |

工作与产物的关系由验收任务上的 `sci_outputs`、`sci_inputs` 和发布备注反查。原生 `related` 和 `validates` 用于导航。长期保留的规范与产品以引用关联，需要等待时让可执行任务依赖对应版本的验收任务。

## 导入大纲需求

按用户指定位置或项目约定选取大纲路径，默认使用 `docs/planning/paper-outline.md`。`outline` 可以在初始化前检查大纲编号，登记和映射查询使用已经初始化的目标项目。就地初始化 Beads 时按项目规则处理生成的配置以及可能创建的 Git 提交。

```bash
tool=/path/to/scientific-experiment/scripts/experiment.py
project=/path/to/research-project
outline=docs/planning/paper-outline.md

python3 "$tool" --project "$project" outline "$outline"
python3 "$tool" --project "$project" register --outline "$outline" D08a D08b D10a D10b
python3 "$tool" --project "$project" register S06 --title '模拟机 VQE 数据'
python3 "$tool" --project "$project" register S04 --title '目标比特与拓扑快照'
python3 "$tool" --project "$project" register S03 --title '最优参数视图' --view-of S06
python3 "$tool" --project "$project" map --outline "$outline"
```

`outline` 识别以 `[Dxx]` 或 `[Sxx]` 开头的 Markdown 列表项，并给出来源行。带子编号的汇总编号标为 group，例如 D10 下的 D10a、D10b。大纲里使用其他格式的需求可人工核对后手动登记。显式选择要登记的编号，重复运行时复用已有记录。原项目的旧实验映射和 Spec 可提供生产归属与科学条件，导入时先核对已有结果和编号，避免把历史步骤重新登记成未实施工作。

## 生成与推进工作

将 `spec_ref` 设置为这轮工作使用的已确认规范，给每一轮取一个在项目中唯一的工作键。

```bash
python3 "$tool" --project "$project" pour --work d10-r1 \
  --spec "$spec_ref" --simulation S06@vqe-r1 --qubits S04@calibration-r1 D10a D10b
```

同一个 Formula 可以在同一数据库分别生成 D08 和 D10 工作图。规范由两轮分别引用，兼容时共享同一个版本的 S06/S04 验收。模拟机步骤只等模拟数据验收，测量数据步骤同时等模拟数据和比特映射验收，组装等两路都齐备。项目脚本核对连线后才关闭 Formula 内的连线任务。如果中断，重跑同一命令恢复连线并复用已生成的 Molecule。手工处理时保留该前置步骤，直到所有外部依赖已接入。

安装项目 Formula 时遇到同名异内容会报告冲突。脚本的写锁协调同一工作目录中的这些命令。直接使用 bd 或其他写入客户端时，维护者负责协调修改。Beads 状态决定就绪顺序，科学验收留给项目验证程序和可核对报告。

查看可执行工作使用 `bd -C "$project" --readonly ready`。根据原规范保持需要同批采集的点位和分支。真机步骤可以消费相容的已归档数据，实际提交工作由项目自身的授权和工具处理。

## 并行执行

1. 从本轮 `ready` 任务中找出可以独立交付的工作。Agent 工具可用时，一次分派多项独立工作，例如共享输入通过验收后，分别处理 D08 和 D10 的模拟图层。还要核对是否争用同一文件、产物目录或计算资源。共用采集批次、归一化或统计窗口的工作按规范一起安排。
2. 协调 Agent 先认领任务并记录分派。每个执行 Agent 收到明确的 issue ID、适用的规范和输入版本、可编辑范围、输出位置和验证要求。共享输入按只读使用。写入范围有交叠时，先隔离到独立工作树或产物目录，再由协调 Agent 合并。无法隔离时串行安排。
3. 执行 Agent 返回改动、产物、验证结果及阻塞情况。协调 Agent 核对证据，通过 `publish` 登记数据产品的验收结果，按各自的验收条件关闭其他任务。协调 Agent 串行更新共享 Beads 库中的认领、依赖和任务状态。每次有任务完成或受阻时，重新检查可推进的工作。

## 验收报告与映射

验证程序应给出可复核证据。下列 JSON 是给 `publish` 的小型机器可读报告格式，可以由项目已有验证输出转换；只在原验证确实通过时设置 `passed`。完整验证明细可由项目另行保留。

```json
{
  "passed": true,
  "spec": "SPEC_ID@DOLT_COMMIT",
  "inputs": {"S06": "vqe-r1", "S04": "calibration-r1"},
  "outputs": {
    "D10a": {"version": "d10-r1", "files": ["data/d10/left.json"]},
    "D10b": {"version": "d10-r1", "files": ["data/d10/right.json"]}
  }
}
```

共享输入验收也使用此格式，`outputs` 记录该输入产品与其指定版本。没有需要登记的上游时，`inputs` 可为空对象。准备好报告后，以 `pour` 返回的共享验收或 `steps.validate` 的任务 ID 登记：

```bash
python3 "$tool" --project "$project" publish "$issue_id" data/validation/report.json
python3 "$tool" --project "$project" map --outline "$outline" --json
```

`publish` 核对版本、报告通过声明、项目内文件与任务前置状态，并保留报告哈希。`map` 检查发布报告和所列文件，并核对报告已有的 SHA-256。它展示某个版本的证据登记情况，科学结论仍由报告本身支撑。

除了内置 Formula，也可通过 bd 录入独立生产任务。为可查询的手工任务设置 `sci_outputs`（产品编号数组）、`sci_inputs`（编号到版本的对象）和 `sci_spec`（固定的规范引用）。有稳定交付键且需要用相同形状的报告发布时，给验收任务设置 `sci_work`。版本命名和产物存储路径由项目负责。同一产品版本应对应同一套可追溯文件。

## 查找稿件所需的实验证据

从稿件或大纲确定相关 Dxx。若在推进 `paper-results`，使用该任务的 `sci_paper_inputs` 确定所需版本。独立改稿时，按项目约定或稿件已有引用确认版本，有歧义时先核对。

1. 用 `python3 "$tool" --project "$project" map --json` 查询产品。需要查看大纲中尚未登记的需求时，加上 `--outline "$outline"`。在产品的 `evidence` 中核对 `version` 和 `status`，使用对应版本且标为「证据已登记」的条目。若当前任务已连到指定验收任务，还要核对条目的 `issue` 与该任务一致。
2. 从条目的 `report` 打开项目内的验证报告，按 `outputs` 中的产品条目定位文件。将条目的 `spec` 拆成 `SPEC_ID` 和 `DOLT_COMMIT`，用 `bd -C "$project" --readonly show "$spec_id" --as-of "$dolt_commit" --json` 读取该版本的 `description`，核对稿件采用的模型、条件和结论。
3. 指定版本的证据、产物或规范有缺口时，说明受影响的产品和稿件位置。依赖缺件的稿件任务保持开放，其他写作可继续。

## 科研插图与规范同步

1. 从大纲和稿件定位图中每个 Dxx。用 `map`、验收报告和固定版本的规范还原上版要求，再查现行规范、相关 `decision` 与项目绘图脚本。合图要查所有组成产品，尤其是分属不同规范的列和图层。旧计划保留迁移时的实现时，先查其适用版本。
2. 用项目的 `scientific-figure-style` 选择色板、字体、线型和导出方式。没有该技能时沿用项目已有约定，需要安装时从科研开发源的 `computing/skills/` 取用。跨图共用的配色含义和图例约定写入项目 `decision`，用 `related` 关联适用的规范或工作。单图实现记在工作项里。通用色板的顺序不决定项目的物理含义。
3. 判断改动是否触及已确认条款。物理量、归一化、误差定义，或 Contract 明定的列序、相区标记、输出和验收条件发生变化时，先用 `scientific-spec` 同步所有受影响条款，沿用 ID，确认新版本。仅调整未受约束的外观时可沿用科学规范。同步大纲、脚本、图例及各语言稿件中实际受影响的部分。
4. 发布前对照条款核对真实图件、面板顺序、颜色及点形含义、图注和数据来源。已有样式清单时，对照文件检查列名、色带覆盖范围、字体和尺寸等字段。逐项记录实测与复用的证据，标明规范版本、技术决策和适用范围。发现既有偏差时保留原报告，另记复核结果。仅更正记录且文件未变时按原哈希复核，避免重复发布同一产品版本。

图件发生变化时执行下节的归档、验收和版本切换。`audit` 检查证据与连线，图义及版式符合性由上面的核查确认。HTML 实验地图另用[地图配色](#html-实验地图的配色)。

## 已验收产物返工

- 只改正文措辞且引用的产物和版本相同，沿用原验收。重绘、合图或重算如果改变了已验收交付件，保留原 Dxx/Sxx，按新产物登记新版本和验收。同一合图可以在一次验收中覆盖多个产品。科学条件变更时，先确认新规范版本，再决定哪些上游版本可以复用、哪些需要重新验收。
- 覆盖路径或移走旧文件前，核对原报告的 SHA-256 并保存可读的旧文件。在原验收任务的 `sci_archive_paths` 中记录原路径到项目内归档路径的映射，保留原报告和版本。仅迁移路径且文件哈希一致时可沿用原验收。没有原始哈希或找不到原件时，在该验收任务记下证据限制。
- 核对新验收引用的上游版本及其 `blocks` 依赖。新版本通过验收后，把采用它的实验和稿件任务连到正确验收，并同步相关版本绑定、已有的来源记录和稿件实际引用。移除当前任务里已被替换的依赖。仍使用旧版的工作保留原绑定。

归档映射示例，原报告须为原路径提供可核对的 SHA-256：

```json
{"sci_archive_paths": {"figs/figure.pdf": "data/validation/artifact-archive/v1/figure.pdf"}}
```

返工后运行只读审计：

```bash
python3 "$tool" --project "$project" audit --json
python3 "$tool" --project "$project" audit --paper-task "$paper_results_id" --json
```

`audit` 核对发布记录、报告与归档证据，检查报告输入和所选稿件版本能否沿原生 `blocks` 到达对应验收。允许经过中间工作步骤。稿件的 `sci_paper_sources` 若为产品来源映射，检查其中的版本、验收和文件；若为旧版章节路径列表，检查章节文件是否存在。报告无哈希的文件只检查存在，并在 JSON 的 `files_without_checksums` 中列出。指定稿件任务后，按它声明的输入版本及下接的上游版本确定范围，其他发布的问题作为范围外提醒。范围内发现问题时仍输出结果并返回 1。根据报告和规范判断复用或重算，这一步由研究者负责。

## HTML 实验地图的配色

导出单文件 HTML 到 `views/experiment-map.html` 时，在 `html` 上加 `class="bm-page"`，将[地图样式](../assets/experiment-map.css)内嵌到 `style`。页面背景、正文、说明、边框、链接同时采用样式中的 `--bm-*` 明暗色对。节点使用 `button.bm-cell`，编号和名称使用正文色，说明使用 `--bm-muted`。在浅色和深色下分别核对独立文件的标题、节点、图例及详情。

| 产品证据状态 | 标记（`.bm-marker` 的 `data-state`） | 判定范围 |
| --- | --- | --- |
| 证据已登记 | 绿色实心圆 `registered` | 所展示的产品及版本在 `map --json` 中均有对应的「证据已登记」条目 |
| 部分已登记 | 琥珀色半实心圆 `partial` | 所展示的多个产品或版本仅有一部分具备可核对证据 |
| 待复核 | 琥珀色空心圆 `open` | 所展示的版本缺少有效证据，或报告、文件仍待核对 |
| 等待上游 | 红色空心菱形 `blocked` | 已核实当前工作被未完成的前置任务阻塞 |

图例给出当前出现的标记及文字，详情和节点的可访问名称也显示状态。按本次展示的产品版本判定，汇总子图时逐项核对。已关闭的任务和产品的 pinned 状态都不能单独证明验收。选中节点设置 `aria-pressed="true"`（浅蓝或深蓝底加粗边），给直接输入节点加 `bm-input`（蓝色细边），两者都保留原有的证据标记。直接输入取所选版本的 `inputs` 和已确认的来源视图。
