# 工作站 Skills 分层架构、前缀命名、Gamma 合并与 P1 精简记录（2026-12-30）

## 1. 改动内容与原因

### 背景
此前 `/opt/workstation-config/skills/` 扁平堆放了 13 个职责与使用频率差异极大的技能（从高频 CLI 工具到 USB 打印机排查、极低频批量推仓、仅管理员使用的系统文档规范），同时 `gamma-paper-hunter` 与 `gamma-book-hunter` 在连接、校园访问与 MCP 入库文档上高度重复，部分入口 `SKILL.md` 过长（超过 200 行）且缺少负触发约束。

### 本次改动
1. **目录四层隔离**（类比 `~/projects/users/dell/` 分层）：
   - `/opt/workstation-config/skills/`：仅保留 **8 个全员高频/跨项目公共技能**，经 `ws-config-sync` 软链到 6 账号 `~/.agents/skills/`。
   - `/opt/workstation-config/scientific/`：科研项目套件（`beads` / `computing` / `paper`，14 个），继续保持**不全局裸露**，按项目复制。
   - `/opt/workstation-config/optional-skills/`：外设排查与低频可选技能（`hw-hp-smart-tank`、`skill-find`），不纳入全局软链，按需读取或个人软链。
   - `/opt/workstation-config/maintainer-skills/`：维护者专用技能（`ops-app-docs`），不纳入全局软链，仅在维护者 `dell` 账号的 `~/.agents/skills/ops-app-docs` 建立个人软链。
2. **统一前缀命名与合并/退役**：

| 原名称 | 处理方式 | 新名称 / 位置 |
| --- | --- | --- |
| `ctx` | 重命名（加 `ws-` 前缀） | `skills/ws-ctx` |
| `env-proxy` | 重命名 + 补负触发 | `skills/ws-proxy` |
| `agent-browser` | 重命名（保留 `hidden: true` 与 `allowed-tools`） | `skills/ws-browser` |
| `workstation-web-auth` | 重命名 | `skills/ws-web-auth` |
| `t3-delegation` | 保留（已有 `t3-` 前缀） | `skills/t3-delegation` |
| `gamma-paper-hunter` + `gamma-book-hunter` | **合并为单一技能**（拆分 `paper-workflow.md` / `book-workflow.md` / 合并 `campus-access.md` 与 `mcp-ingest.md`） | `skills/gamma-hunter` |
| `slidev` | 重命名（保留 `disable-model-invocation: true`） | `skills/doc-slidev` |
| `docs/dev/skill-creation.md` | **转为公共补充 Skill**（补充 Codex 内置 `skill-creator`，不重名） | `skills/ws-skill-creator` |
| `system-app-docs` | 迁出全局，移入维护者目录并移除失效链接 | `maintainer-skills/ops-app-docs` |
| `hp-smart-tank-linux` | 迁出全局，移入可选目录 | `optional-skills/hw-hp-smart-tank` |
| `find-skills` | 迁出全局，移入可选目录并修复 `0644` 权限 | `optional-skills/skill-find` |
| `git-push-all` | **退役**（移入回收站，非 `rm`） | `~/.local/share/Trash/files/skills-refactor-20261230/git-push-all` |
| `product-doc-writer` | **退役**（移入回收站，非 `rm`） | `~/.local/share/Trash/files/skills-refactor-20261230/product-doc-writer` |

3. **P1 精简与安全收尾**：
   - 将长入口全部瘦身至 12–54 行，细节下沉到 `references/`（`doc-slidev/references/feature-index.md`、`hw-hp-smart-tank/references/{setup,scan}.md`、`skill-find/references/search-and-install.md`、`gamma-hunter/references/{paper-workflow,book-workflow,campus-access,mcp-ingest}.md`、`ws-skill-creator/references/structure-and-templates.md`）。
   - 修正 `gamma-hunter/references/` 中上传上限 `16 MiB` 口径不一致、去除明文环境变量账密示例及 `/tmp` 固定文件名。
   - 同步更新全机引用：[AGENTS.common.md](/opt/workstation-config/rules/AGENTS.common.md)、[AGENTS.local.md](/home/dell/.omp/agent/AGENTS.local.md)、[README.md](/opt/workstation-config/README.md)、`/opt/workstation-config/scientific/paper/skills/`、`~/projects/users/dell/` 活跃文档及 `/srv/projects/shared/` 活跃项目文档与镜像 `paper-*` 技能。

> **历史备注（2026-12-29 公共 `skill-creator` 移除）**：原公共 `skill-creator` 因与 Codex 内置版本重名且依赖 OpenCode 已于 2026-12-29 移入 `~dell/.local/share/Trash/files/workstation-skill-creator-20261229-231635`（提交 `7e55cc9`）；本次由不重名的 `ws-skill-creator` 承担工作站补充规范。

---

## 2. 部署位置和启动方式

- **公共仓库**：`/opt/workstation-config/`（Git 管理）
  - 全员公共入口：`/opt/workstation-config/skills/<name>/`（8 个）
  - 维护者专用：`/opt/workstation-config/maintainer-skills/ops-app-docs/` → `~dell/.agents/skills/ops-app-docs`
  - 可选技能：`/opt/workstation-config/optional-skills/{hw-hp-smart-tank,skill-find}/`
- **同步与生效方式**：
  ```bash
  sudo ws-config-sync sync --dry-run
  sudo ws-config-sync sync
  sudo ws-config-sync status
  ```
  - `ws-config-sync` 自动把旧的 `/opt/workstation-config/skills/<old-name>` 失效软链备份移入各用户 `~/.local/share/Trash/files/ws-config-sync-<timestamp>/stale-links/`，并建立新的 8 个公共软链及重新生成 6 账号的 `~/.omp/agent/AGENTS.md`。
  - 无需重启任何 systemd 服务；已打开的 Agent 会话新开会话即可刷新技能列表。

---

## 3. 权限边界

| 路径 | 属主 | 权限 | 说明 |
| --- | --- | --- | --- |
| `/opt/workstation-config/{skills,optional-skills,maintainer-skills,scientific,rules,docs}/` | `dell:dell` | 目录 `0755`、普通文件 `0644`、脚本 `0755` | 全机只读、仅管理员 `dell` 可写 |
| `/home/<user>/.agents/skills/<shared-skill>` | `<user>:<user>` | 软链 | 指向 `/opt/workstation-config/skills/<name>` |
| `/home/dell/.agents/skills/ops-app-docs` | `dell:dell` | 软链 | 仅维护者可见，不被 `ws-config-sync` 同步给其他 5 账号 |
| `/home/dell/.local/share/Trash/files/skills-refactor-20261230/` | `dell:dell` | `0700` | 退役及合并前目录完整备份 |

- **凭据隔离**：本次改动不包含任何 API Key、Cookie、密码或个人资料；`gamma-hunter` 中 `aps_download.mjs` 继续使用各用户私有的 `~/.local/share/gamma-paper-hunter/aps-chrome` 浏览器配置目录。

---

## 4. 如何回滚

备份位置：
- 退役/合并前原目录：`/home/dell/.local/share/Trash/files/skills-refactor-20261230/`（含 `git-push-all`、`product-doc-writer`、`gamma-book-hunter`、`skill-creation.md`）
- 2026-12-29 `skill-creator` 备份：`/home/dell/.local/share/Trash/files/workstation-skill-creator-20261229-231635`
- 各账号同步前旧软链与 `AGENTS.md`：`/home/<user>/.local/share/Trash/files/ws-config-sync-<timestamp>/`

如需在 `/opt/workstation-config` 回退本次重构（回退至提交 `7e55cc9`）：

```bash
(
  set -eu
  cd /opt/workstation-config
  git revert --no-commit HEAD
  sudo ws-config-sync sync --dry-run
)
```

确认预览无误后执行 `sudo ws-config-sync sync` 并提交回退，同时将 `~dell/.omp/agent/AGENTS.local.md` 中 `ops-app-docs` 还原为 `system-app-docs` 并移走 `~dell/.agents/skills/ops-app-docs` 软链。回滚仅影响技能名称、目录分层与生成规则文件，不影响任何会话历史、凭据或业务数据。

---

## 5. 已知限制

1. **运行态目录缓存**：`gamma-hunter/licensed-access/aps_download.mjs` 默认 Chrome 用户目录保持 `~/.local/share/gamma-paper-hunter/aps-chrome`，避免已有本地浏览器会话失效。
2. **共享项目写入租约**：本次已同步更新 `Pak-script`、`master-yijiang`、`random_meas`、`slidev` 共 4 个共享项目的引用；`/srv/projects/shared/variational_qc/.agents/skills/` 同步时写入权由 `jinlong` 持有（遵守租约门禁未强写），待租约空闲后同步这 4 份 `paper-*` 引用即可。
3. **跨客户端发现**：未逐一在所有 GUI 客户端中重启测试自动触发；已验证 YAML Frontmatter、`name` 与目录名一致、相对链接及 6 账号文件可读性。

---

## 6. 合规与安全风险

1. **全员指令广播面**：`/opt/workstation-config/skills/` 与 `rules/AGENTS.common.md` 影响全机 6 名用户的 Agent 行为；将维护者专用和外设低频技能迁出全局目录降低了无关会话的误触发面与提示词污染。
2. **权限最小化**：严格保持 `dell:dell` 写权限与 `0755/0644` 读权限，同步前固定使用 `--dry-run` 核对变更范围，所有移除文件均经 `mv` 移入回收站备份。
