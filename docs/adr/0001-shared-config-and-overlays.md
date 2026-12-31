# ADR-0001：全机公共配置仓库分离、字段合并引擎与科研技能源独立托管

- **状态**：已实施（2026-12-17 起分阶段落地）
- **适用范围**：`dell`、`yijiang`、`xue`、`jinlong`、`wenjing`、`zhenyu`

## 背景与问题

1. 早期全机 6 个账号各自维护 `~/.agents/skills/` 副本与混写了公共/私人条款的 `~/.omp/agent/AGENTS.md`，更新繁琐且极易跨账号漂移。
2. Codex、OMP、Claude Code、Antigravity、T3 Code 的配置文件将全机公共项（模型列表、MCP、插件开关）与个人项（API Key、Token、偏好）混在同一个 JSON/YAML/TOML 文件里，无法整文件软链或覆盖。
3. 科研项目技能原存放在 `/home/dell/.agents/scientific/`，受 `/home/dell`（`0750`）权限限制，其余 5 名普通用户无法直接读取或复用。

## 决策

1. **单一公共真相源**：建立 `/opt/workstation-config/`（`dell:dell`，全员可读 `0755/0644`，Git 管理），统一托管 `skills/`、`rules/AGENTS.common.md`、`overlays/` 与 `scientific/`。
2. **规则与技能分层解耦**：
   - 公共 Skills 通过 `/usr/local/bin/ws-config-sync` 软链到各用户 `~/.agents/skills/<name>`，个人私有 skill 保留原样不触碰。
   - 公共规则与各用户 `~/.omp/agent/AGENTS.local.md` 合并生成 `~/.omp/agent/AGENTS.md`，其余客户端统一软链到该文件。
3. **声明式配置合并（`overlays/`）**：仅声明公共字段，不含任何密钥；`ws-config-sync --only configs` 按字段合并并严格保留原文件属主、权限（如 `0600`）与回收站备份。
4. **科研技能源独立存放**：迁入 `/opt/workstation-config/scientific/`，按项目复制到各自 `.agents/skills/`，不纳入全局软链，避免污染非科研会话。

## 权衡与边界

- **优点**：消除跨用户漂移与家目录硬编码，修改已有公共 skill 实时生效，个人密钥与偏好零侵入。
- **代价/约束**：
  - `overlays/` 的递归合并与并集策略不自动删除历史残留键，退役旧配置项时需显式清理各账号目标文件。
  - 仓库对本机所有登录用户可读，严禁写入任何密钥或个人隐私；`ws-config-sync` 以 `root` 运行时仅解析纯文本配置，绝不执行仓库内脚本。
  - 新增第 7 个 Linux 用户时需手动加入 `ws-config-sync` 的 `DEFAULT_USERS`。
