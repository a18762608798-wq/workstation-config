# Workstation Shared Agent Config (`/opt/workstation-config`)

工作站全员公共 Agent 配置仓库（覆盖 `dell`、`yijiang`、`xue`、`jinlong`、`wenjing`、`zhenyu` 六名用户），用于将公共配置与个人配置解耦。

## 目录结构

```text
/opt/workstation-config/
├── skills/               # 公共 Skills 单一真相源（各用户 ~/.agents/skills/<name> 软链指向此处）
├── scientific/           # 科研项目技能源（beads / computing / paper 模板与字体脚本；按项目复制，不全局软链）
├── rules/
│   └── AGENTS.common.md  # 全机公共规则单一真相源
├── overlays/             # 各软件公共配置清单（仅含公共字段，不含任何密钥）
│   ├── t3-settings.json
│   ├── codex-config.json
│   ├── claude-settings.json
│   ├── omp-config.json
│   ├── omp-models.json
│   ├── omp-mcp.json
│   ├── gemini-config.json
│   ├── gemini-mcp.json
│   └── agy-cli-settings.json
├── docs/dev/             # 变更与维护文档
└── README.md
```

## 日常使用

| 场景 | 操作 |
|---|---|
| 修改**已有**公共 skill（如 `slidev`、`ctx`） | 直接编辑 `/opt/workstation-config/skills/<name>/...`，全员立即生效，**无需同步** |
| **新增/删除**公共 skill | 在 `/opt/workstation-config/skills/` 增删目录后，由 dell 先执行 `sudo ws-config-sync sync --dry-run` 核对影响，再执行 `sudo ws-config-sync sync` |
| 添加**个人私有** skill | 直接放进自己的 `~/.agents/skills/<my-skill>/`，不会被公共同步覆盖 |
| 修改**公共规则** | 编辑 `/opt/workstation-config/rules/AGENTS.common.md`，执行 `sudo ws-config-sync sync --only rules` |
| 修改**个人规则** | 编辑自己的 `~/.omp/agent/AGENTS.local.md`，**无需 sudo**，执行 `ws-config-sync sync --only rules` |
| 统一修改**模型 / MCP / 插件 / 基线设置** | 编辑 `/opt/workstation-config/overlays/<name>.json`，先 `sudo ws-config-sync sync --only configs --dry-run` 预览，确认后去掉 `--dry-run` 执行（可加 `--config <name>` 只同步单个软件） |
| 添加/更新科研项目技能 | 从 `/opt/workstation-config/scientific/` 按需复制到目标项目的 `.agents/skills/`（见 [scientific/README.md](scientific/README.md)），**不经 `ws-config-sync` 全局软链** |
| 仅检查全机同步状态 | `sudo ws-config-sync status`（普通用户运行 `ws-config-sync status` 仅检查自身） |

没有内置创建工具的客户端可以直接编写 [Skill 最小示例](docs/dev/skill-creation.md#创建一个-skill)。该说明也记录了公共 `skill-creator` 的移除和恢复步骤。

详细部署、权限边界与回滚步骤见下列文档。
* [阶段一：Skills 与 AGENTS.md 分离](docs/dev/workstation-config-separation-20261217.md)
* [阶段二：多软件配置按字段合并（overlays）](docs/dev/workstation-config-overlays-20261217.md)
* [科研项目技能源迁入 `/opt/workstation-config/scientific`](docs/dev/workstation-config-scientific-migration-20261218.md)
