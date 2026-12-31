# Workstation Config 运维手册（Runbook）

本手册是 `/opt/workstation-config/` 的**活文档**，记录当前生效的架构、同步命令、权限边界、通用回滚方式、已知限制与合规风险。变更涉及现状时直接原地更新本文件，流水变更追加至 [CHANGELOG.md](CHANGELOG.md)。

## 1. 当前架构与受管范围

覆盖全机 6 个账号：`dell`、`yijiang`、`xue`、`jinlong`、`wenjing`、`zhenyu`。

- **公共 Skills（`/opt/workstation-config/skills/`）**：全员 7 个高频技能（`agent-browser`、`ctx`、`gamma-hunter`、`mihomo-proxy`、`skill-guide`、`slidev`、`t3-delegation`），通过软链映射到各用户 `~/.agents/skills/<name>`。维护者私有技能（如 `dell` 的 `~/.agents/skills/ops-app-docs/`）与个人技能均保留在各自家目录，不被同步覆盖。
- T3 自动委派时，同批普通并行任务统一使用[委派规则](skills/t3-delegation/SKILL.md)中优先级最高的可用模型。需要跨模型对比同一任务或独立审核时，可另选会员模型。用户指定的目标优先。
- **科研项目技能源（`/opt/workstation-config/scientific/`）**：`beads` / `computing` / `paper` 模板与字体脚本，按项目复制到目标项目的 `.agents/skills/`，不纳入全局软链。
- **规则合并（`/opt/workstation-config/rules/AGENTS.common.md`）**：与各用户 `~/.agents/AGENTS.local.md` 合并生成 `~/.agents/AGENTS.md`；Codex（`~/.codex/AGENTS.md`）、Claude（`~/.claude/CLAUDE.md`）、Antigravity（`~/.gemini/GEMINI.md`）软链指向各自 `~/.agents/AGENTS.md`。
- **多软件配置合并（`/opt/workstation-config/overlays/*.json`）**：按字段合并至 Codex、Claude Code、Antigravity、Gemini CLI 与 T3 Code 配置文件，保留个人密钥、凭据与偏好。
- **同步引擎**：`/usr/local/bin/ws-config-sync`（系统 Python 3.12 + `PyYAML`）。

## 2. 同步与生效方式

```bash
# 查看全机同步状态（普通用户不加 sudo 仅检查自身）
sudo ws-config-sync status

# 全量同步（先预览再执行）
sudo ws-config-sync sync --dry-run
sudo ws-config-sync sync

# 仅同步指定类别
sudo ws-config-sync sync --only skills
sudo ws-config-sync sync --only rules
sudo ws-config-sync sync --only configs --dry-run
sudo ws-config-sync sync --only configs --config t3-settings

# 普通用户修改个人 AGENTS.local.md 后免提权刷新
ws-config-sync sync --only rules
```

- **生效时机**：
  - 修改已有公共 skill 内容：经软链实时对全员生效，新开会话可见，无需重启服务。
  - 变更 `rules` / `overlays`：CLI 工具下次启动生效；T3 Code 在新会话或重启对应用户的 `t3code.service` 后生效。

同步工具在各账号已有的客户端目录中补建缺失的规则链接。遇到其他目标的软链或同名文件时保留原件并告警。先核对内容、将冲突项移到该账号回收站，再运行 `ws-config-sync sync --only rules`。新生成的两份规则文件权限为 `0600`，个人规则只写在本人的 `~/.agents/AGENTS.local.md`。

## 3. 权限与凭据边界

| 路径 | 属主 | 权限 | 说明 |
| --- | --- | --- | --- |
| `/usr/local/bin/ws-config-sync` | `root:root` | `0755` | 提权同步入口 |
| `/opt/workstation-config/` | `dell:dell` | 目录 `0755` / 文件 `0644` / 脚本 `0755` | 全员只读，仅维护者 `dell` 可写 |
| 各用户目标配置与备份目录 | `<user>:<user>` | 保留原权限（如 `0600`），备份目录 `0700` | 不改变属主，不放宽敏感配置权限 |

- **凭据隔离**：`/opt/workstation-config/` 对全机可读，**严禁**写入任何 API Key、Token、Cookie、个人资料或密码。`ws-config-sync` 仅打印变更字段路径，不打印字段值。

## 4. 通用回滚方式

1. **回退公共仓库配置**：在 `/opt/workstation-config/` 用 `git log` 定位目标提交，执行 `git checkout <commit> -- <路径>`（或 `git revert <commit>`），再执行 `sudo ws-config-sync sync --dry-run && sudo ws-config-sync sync`。
2. **恢复单用户被修改的配置文件**：`ws-config-sync` 每次覆写前都会把原文件备份至对应用户的回收站：
   ```text
   /home/<user>/.local/share/Trash/files/ws-config-sync-<TIMESTAMP>/
   ```
   核对时间戳目录后，将备份文件复制回原路径并恢复 `<user>:<user>` 属主与原权限即可。
3. **移除多余字段注意**：`overlays/` 默认执行字典递归合并与列表并集，不会自动删除此前已写入用户配置的历史键；若需彻底清理某历史字段，回滚清单后需同步从 6 个账号的目标配置文件中显式移除该字段。

### 退役 OMP 的回滚边界

Chrome 中已加载的解压扩展可能保留注册记录。原生主机和扩展目录已归档，浏览器无法再启动该桥接。不要为清理记录直接覆写运行中的浏览器配置。

系统备份在 `/root/.local/share/Trash/files/retire-omp-20261230-214956-iNc0/`，用户备份在各自的 `~/.local/share/Trash/files/retire-omp-20261230-214956-iNc0/`。清空回收站会使这些备份失效。个人备份可能包含会话、浏览器状态和授权信息，只在原账号内恢复。不要把凭据复制到公共目录。

恢复时按需将系统备份中的 `opt/omp` 和 `usr/local/bin/omp` 移回原位，以原账号按相对路径恢复 `.omp`、`.local/state/omp`、T3 包装和浏览器原生主机。核对现有文件没有同名冲突。从各自备份的 T3 设置中仅合回 OMP 相关项。Gamma 需要重新支持 OMP 时切回 `/opt/gamma-mcp/versions/2026.12.17-1`。规则可继续留在 `~/.agents`，将恢复的旧规则生成文件移入回收站并从旧位置软链到新位置即可。若需整体撤销，先合并迁移后的个人规则改动，配套恢复旧同步程序、公共配置和各账号旧链接，再预览、同步、检查状态。

## 5. 已知限制

- `/etc/skel` 未配置自动初始化模板；工作站新增第 7 个 Linux 账号时，需将其加入 `/usr/local/bin/ws-config-sync` 的 `DEFAULT_USERS` 后再执行同步。
- 科研项目技能（`scientific/`）以副本形式存在于各项目 `.agents/skills/` 中，更新公共模板后需按需同步至对应项目。

## 6. 合规与安全风险

- **提权广播风险**：`ws-config-sync` 以 `root` 运行并读取 `/opt/workstation-config/` 的纯文本配置，绝不执行其中脚本；但该仓库直接影响全机 6 个账号的 Agent 系统提示词与工作流，必须保持仅 `dell` 可写，并保留 Git 审计历史。
- **多用户可见性**：仓库内所有文件（含 `CHANGELOG.md` 与 `docs/adr/`）对本机登录用户可读，记录变更时避免暴露敏感凭据或私有数据。
