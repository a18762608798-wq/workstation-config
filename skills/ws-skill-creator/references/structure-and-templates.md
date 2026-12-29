# Skill 目录模板、验证与同步清单

## 1. 从单文件开始

`skills/` 或 `.agents/skills/` 下每个技能独占一层扁平目录（各客户端仅扫描一层），入口文件名严格区分大小写 `SKILL.md`：

```text
.agents/skills/
└── meeting-actions/
    └── SKILL.md
```

最小模板：

```markdown
---
name: meeting-actions
description: 用户要求从会议纪要中提取待办、负责人和截止日期时使用。仅校对文字或改写措辞时不触发。
---

每行列出一项已商定的任务、负责人、截止日期和对应的原文依据。
原文未说明的字段填“未指定”。把讨论中的提议单独列为待确认事项。
```

通用模板只需 `name` 与 `description`。`disable-model-invocation: true`、`hidden: true`、`allowed-tools` 等字段由各客户端按需解释，更新已有技能时保留原有调用策略。

## 2. 按需扩展目录

没有用到的子目录直接省略，不要空建骨架：

```text
ws-example/
├── SKILL.md
├── references/
│   └── workflow.md
├── scripts/
│   └── check_rows.py
├── assets/
│   └── template.csv
└── agents/
    └── openai.yaml
```

| 目录 | 何时添加 | 入口引导写法 |
| --- | --- | --- |
| `references/` | 仅部分分支需要的长说明、参数表、排错或案例 | 按需阅读 `[工作流细节](references/workflow.md)` |
| `scripts/` | 需反复执行且要求确定性结果的检查或自动化 | 写明运行命令、参数、依赖与失败处理 |
| `assets/` | 需复制或填充的模板、字体、组件等素材 | 仅在对应产出阶段引用 `assets/template.csv` |
| `agents/` | 客户端专有界面描述（如 Codex `openai.yaml`） | 通用流程仍留在 `SKILL.md` |

- 链接和资源路径以当前技能目录为基准；共享脚本不得依赖维护者家目录，也不向 `/opt/workstation-config/` 写运行产物。
- 实际分层范例可参考 [ws-ctx](../../ws-ctx/SKILL.md)（及其 [examples.md](../../ws-ctx/references/examples.md)）和 [gamma-hunter](../../gamma-hunter/SKILL.md)。

## 3. 验证清单

1. **格式与权限**：解析 YAML frontmatter，核对目录名与 `name` 一致；确认普通 `.md`/配置文件为 `0644`（非 `0755`），目录为 `0755`。
2. **链接与引用**：逐个检查 `references/*` 与跨 skill 相对链接和锚点是否存在；若重命名或退役公共技能，同步检查：
   - `/opt/workstation-config/rules/AGENTS.common.md` 与 `~dell/.omp/agent/AGENTS.local.md`
   - `/opt/workstation-config/skills/`、`scientific/`、`optional-skills/`、`maintainer-skills/` 内的相对链接与 `--cwd`/脚本路径
   - `/opt/workstation-config/README.md` 及相关共享项目文档
3. **脚本测试**：若包含脚本，在隔离临时目录用样例输入分别验证成功和失败路径。
4. **发现与触发**：在目标客户端刷新或新开会话确认名称与路径；分别用“适用请求”和“容易误触的不适用请求”验证边界。工作站已为 Antigravity 配置个人和公共扫描目录，OMP 支持顶层技能目录软链；若某客户端未自动发现，可直接指定 `SKILL.md` 路径要求读取。

## 4. 全机同步与安全边界

- 创建个人或项目 Skill 无需 `sudo`。
- 增删或重命名 `/opt/workstation-config/skills/` 内的公共技能后，由 `dell` 执行：

```bash
sudo ws-config-sync sync --dry-run
sudo ws-config-sync sync
sudo ws-config-sync status
```

- 公共目录属主 `dell:dell`，对 6 账号全局生效；仅放置可公开、无凭据的工作流，重要变更按 `ops-app-docs` 在 `/opt/workstation-config/docs/dev/` 记录回滚步骤。
