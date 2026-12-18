# Beads 存储与操作约定

已实测基线：官方 `bd 1.4.0`（含原 `1.3.4` 迁移兼容）、Linux、embedded Dolt 与系统托管 Dolt Server 模式。不同版本先核对相关命令帮助，不虚构参数或假定接口完全一致。

## 连接与初始化

对每次命令显式传 `-C PROJECT`。先核对 `where`，避免把当前 shell 目录误当目标项目。

没有数据库且初始化已获授权时，在目标项目执行：

```bash
bd -C "$PROJECT" init --non-interactive --skip-agents --skip-hooks --prefix sci
```

实测这条命令仍会创建 Beads 配置并在 Git 项目中生成初始提交。两个 skip 参数只跳过对应集成，不意味着完全没有其他副作用。未获初始化授权时，可在对话中完成草稿并报告尚未入库。

embedded 模式无需独立 Dolt 服务。首期不管理 Server、远端、Git 提交推送或全局 Agent 集成。

## 配置：合并已有设置

只在已授权写入且缺少设置时修改项目配置。先读取：

```bash
bd -C "$PROJECT" config get types.custom --json
bd -C "$PROJECT" config get status.custom --json
bd -C "$PROJECT" config get lint.sections.spec --json
```

为现有 CSV 值添加缺失项，不覆盖其他类型、状态或章节：

- `types.custom` 加入 `spec`。
- `status.custom` 加入 `spec_draft:frozen,spec_confirmed:frozen,spec_superseded:frozen`。
- `lint.sections.spec` 加入 `Scientific Description,Specification Contract,Objective,Computation Definition,Outputs,Boundary,Validation`。

如果同名状态已有不同含义或分类，报告冲突，不悄悄更改。已有全部配置时不写入。只读请求不修复配置，也不将配置缺失当作已检查通过。

这类 frozen 状态不进入 ready，也默认不进入普通 list。规范查询显式使用 `--all` 或规范状态。

## 唯一规范正文

| 字段 | 用途 |
|---|---|
| `issue_type` | `spec` |
| `title` | 简短科学目标 |
| `description` | 完整 Scientific Description 与 Specification Contract |
| `status` | 独立规范状态 |
| `metadata.scientific_spec_schema` | 整数 `1`，只标记格式，不存科学参数副本 |
| `notes` | 非规范性的修改理由，追加而非覆盖 |
| 原生关系 | 共享关联、来源或替代关系 |

不把同一份 Contract 再写入 `acceptance_criteria`、metadata、comments 或 Markdown 副本。若已有记录用其他字段保存规范，完整读取并报告；首期不悄悄迁移或丢弃这些内容。

一个 Spec 可以被多个实验引用。使用原生 `related` 等非阻塞关系建立关联；`validates` 可以连接未来的验证工作。原生边类型不是任意领域名称，不能直接使用未注册支持的 `implements` 等名称。

不要将执行任务用 `blocks` 直接连到长期规范来代表“规范已确认”：`spec_confirmed` 不等于工作已完成，实测仍会阻塞。需要强制等待时，后续以独立确认/验证工作或 gate 表达。

## 读写命令

```bash
bd -C "$PROJECT" --readonly list --type spec --all --limit 0 --json
bd -C "$PROJECT" --readonly show "$ID" --include-comments --include-dependents --json
bd -C "$PROJECT" --readonly lint "$ID" --json
```

普通 show JSON 是数组；create JSON 是单条对象，update JSON 是数组。检查退出码、形状与目标 ID，不依赖“最后访问记录”隐式选择目标。

长正文使用参数数组、stdin 或短期数据文件传递，避免 shell 展开 LaTeX 中的美元符号、反引号及反斜杠。例如通过 Python `subprocess.run([...], input=body, text=True, check=True)` 调用：

- 创建：`["bd", "-C", project, "create", title, "--type", "spec", "--status", "spec_draft", "--body-file", "-", "--metadata", '{"scientific_spec_schema":1}', "--validate", "--json"]`。
- 更新：`["bd", "-C", project, "update", id, "--body-file", "-", "--status", state, "--append-notes", reason, "--json"]`。

这两个参数数组使用正文作为 subprocess 的 stdin，不拼接 shell 字符串。短期输入不是另一份规范来源；使用完移入回收站，避免覆盖同名内容，不在项目中留下同步副本。

修改前取最新记录，与开始编辑时的正文和状态比较；若被别人改过，先合并并重新检查，不盲目覆盖。此检查不是原子并发锁。`--if-status` 仅保护状态前提，不能防止同状态下的并发正文改动。本期不宣称完整的多写入者安全。

metadata 只改本技能的键，优先 `--set-metadata scientific_spec_schema=1`。本版本实测 `--metadata` 对象合并原有键，仍应读回核对，不假设其他版本相同。

## 章节与补充校验

`create --validate` 可拒绝缺少配置章节的新记录。`lint --json` 有告警时本版本退出码仍为零，读取 `total` 和 `results`。

更新前，对准备好的完整记录 JSON 运行辅助脚本；写入后再核对实际记录：

```bash
set -o pipefail
bd -C "$PROJECT" --readonly show "$ID" --json |
  python3 /path/to/scientific-spec/scripts/check_spec.py
```

跨规范检查时，一次提供相关记录 JSON；历史版本需逐一按指定 commit 读取。脚本不调用 bd、不更改数据库。它检查的是 ID、引用、覆盖与公式定界格式，不重复原生章节 lint，也不验证物理结论。

## 版本与历史

```bash
bd -C "$PROJECT" --readonly history "$ID" --json
bd -C "$PROJECT" --readonly show "$ID" --as-of "$COMMIT" --json
```

确认后选择能读回相同正文和已确认状态的 Dolt commit；报告 `ID@COMMIT`。该表示不是原生命令参数。不要用 show 输出的 `revision` 并发令牌或更新时间代替内容版本。

实测历史 show 会遗漏 `acceptance_criteria` 和 metadata；这正是完整规范正文集中放在 description 的原因。历史检查对辅助 metadata 缺失不报结构失败，可使用 `check_spec.py --historical`。历史快照不能用当前数据补齐成“完整历史”。

固定 commit 依赖对应 Dolt 历史仍被保留。首期不自动执行 compact、flatten、gc、prune 或其他历史清理，也不承诺完整的归档保留策略。

## 其他已知边界

- embedded 模式的 `bd sql` 实测不支持；不用 SQL，也不绕过接口直接读取数据库文件。
- Formula/Molecule 可以组织工作步骤，但不自动执行科学验证。首期不强制创建工作图。
- `ready --mol --json` 与普通 ready 形状不同；`mol pour --dry-run --json` 实测仍可输出文本。不要将一种解析方式套用于所有命令。
- 写入、校验、读回或备注有任一步失败，都区分已经持久化的部分与尚未完成的部分；不把多个 CLI 调用说成一次事务。
