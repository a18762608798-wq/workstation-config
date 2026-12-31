# Workstation Shared Agent Config (`/opt/workstation-config`)

工作站全员公共 Agent 配置仓库（覆盖 `dell`、`yijiang`、`xue`、`jinlong`、`wenjing`、`zhenyu` 六名用户），用于将公共配置与个人配置解耦。

## 目录结构

```text
/opt/workstation-config/
├── skills/               # 全机公共高频 Skills（7 个；软链至各用户 ~/.agents/skills/）
├── scientific/           # 科研项目技能源（beads / computing / paper 模板与字体脚本；按项目复制，不全局软链）
├── rules/
│   └── AGENTS.common.md  # 全机公共规则单一真相源
├── overlays/             # 各软件公共配置清单（仅含公共字段，不含任何密钥）
│   ├── t3-settings.json
│   ├── codex-config.json
│   ├── claude-settings.json
│   ├── gemini-config.json
│   ├── gemini-mcp.json
│   └── agy-cli-settings.json
├── docs/adr/             # 重大架构决策记录（ADR）
├── RUNBOOK.md            # 运维活文档（当前架构、同步命令、权限边界、回滚与合规风险）
├── CHANGELOG.md          # 全机公共配置变更日志（单文件按日期倒序）
└── README.md
```

## 日常使用

| 场景 | 操作 |
|---|---|
| 修改**已有**公共 skill（如 `slidev`、`ctx`） | 直接编辑 `/opt/workstation-config/skills/<name>/...`，全员立即生效，**无需同步** |
| **新增/删除**公共 skill | 在 `/opt/workstation-config/skills/` 增删目录后，由 `dell` 先执行 `sudo ws-config-sync sync --dry-run` 核对影响，再执行 `sudo ws-config-sync sync` |
| 添加**个人私有** skill | 直接放进自己的 `~/.agents/skills/<my-skill>/`，不会被公共同步覆盖 |
| 修改**公共规则** | 编辑 `/opt/workstation-config/rules/AGENTS.common.md`，先执行 `sudo ws-config-sync sync --dry-run`，核对后执行 `sudo ws-config-sync sync` |
| 修改**个人规则** | 编辑自己的 `~/.agents/AGENTS.local.md`，**无需 sudo**，执行 `ws-config-sync sync --only rules` |
| 统一修改**模型 / MCP / 插件 / 基线设置** | 编辑 `/opt/workstation-config/overlays/<name>.json`，先执行 `sudo ws-config-sync sync --dry-run`，核对后执行 `sudo ws-config-sync sync` |
| 添加/更新科研项目技能 | 从 `/opt/workstation-config/scientific/` 按需复制到目标项目的 `.agents/skills/`（见 [scientific/README.md](scientific/README.md)），**不经 `ws-config-sync` 全局软链** |
| 仅检查全机同步状态 | `sudo ws-config-sync status`（普通用户运行 `ws-config-sync status` 仅检查自身） |

## 文档导航

- 运维手册（当前状态、权限边界、回滚与安全风险）：[RUNBOOK.md](RUNBOOK.md)
- 变更日志（所有常规配置调整按日期倒序汇总）：[CHANGELOG.md](CHANGELOG.md)
- 重大架构决策：[ADR-0001 公共配置与合并引擎](docs/adr/0001-shared-config-and-overlays.md) · [ADR-0002 Skills 分层与命名](docs/adr/0002-skills-layering-and-naming.md) · [ADR-0003 客户端独立的个人规则](docs/adr/0003-user-rules.md)
- 创建、重构或查找 Skill：[skill-guide](skills/skill-guide/SKILL.md) 及其[目录模板与验证清单](skills/skill-guide/references/structure-and-templates.md)
