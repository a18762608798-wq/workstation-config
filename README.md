# Workstation Shared Agent Config (`/opt/workstation-config`)

工作站全员公共 Agent 配置仓库（覆盖 `dell`、`yijiang`、`xue`、`jinlong`、`wenjing`、`zhenyu` 六名用户），用于将公共配置与个人配置解耦。

## 目录结构

```text
/opt/workstation-config/
├── skills/          # 公共 Skills 单一真相源（各用户 ~/.agents/skills/<name> 软链指向此处）
├── rules/
│   └── AGENTS.common.md  # 全机公共规则单一真相源
├── docs/dev/        # 变更与维护文档
└── README.md
```

## 日常使用

| 场景 | 操作 |
|---|---|
| 修改**已有**公共 skill（如 `slidev`、`ctx`） | 直接编辑 `/opt/workstation-config/skills/<name>/...`，全员立即生效，**无需同步** |
| **新增/删除**公共 skill | 在 `/opt/workstation-config/skills/` 增删目录后，执行 `sudo ws-config-sync sync` |
| 添加**个人私有** skill | 直接放进自己的 `~/.agents/skills/<my-skill>/`，不会被公共同步覆盖 |
| 修改**公共规则** | 编辑 `/opt/workstation-config/rules/AGENTS.common.md`，执行 `sudo ws-config-sync sync --only rules` |
| 修改**个人规则** | 编辑自己的 `~/.omp/agent/AGENTS.local.md`，**无需 sudo**，执行 `ws-config-sync sync --only rules` |
| 仅检查状态或预览变更 | `sudo ws-config-sync status` / `sudo ws-config-sync sync --dry-run` |

详细部署、权限边界与回滚步骤见 [workstation-config-separation-20261217.md](docs/dev/workstation-config-separation-20261217.md)。
