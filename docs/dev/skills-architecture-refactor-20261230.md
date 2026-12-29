# 工作站 Skills 精简架构、工具化命名、合并与 P1 落地记录（2026-12-30）

## 1. 改动内容与原因

### 背景
此前 `/opt/workstation-config/skills/` 扁平堆放了 13 个职责与使用频率差异极大的技能（含早已停用的批量推仓、用户教程写作、USB 打印机排查、仅管理员用的系统文档规范），同时 `gamma-paper-hunter`/`gamma-book-hunter` 以及 `agent-browser`/`workstation-web-auth` 两对技能各自高度耦合，部分入口 `SKILL.md` 过长且缺少负触发边界。

### 最终架构与命名原则（对齐 `~/projects/users/dell/` 的 `development/` 与 `ops/` 分层）
1. **目录表达作用域，保持顶层 5 目录整洁**：`/opt/workstation-config/` 维持 `skills/`、`scientific/`、`rules/`、`overlays/`、`docs/`，不额外引入多余顶层目录。
   - `/opt/workstation-config/skills/`：仅保留 **7 个全员高频公共技能**，经 `ws-config-sync` 软链到 6 账号 `~/.agents/skills/`。
   - `/opt/workstation-config/scientific/`：科研项目套件（`beads` / `computing` / `paper`，14 个），继续保持**不全局裸露**，按项目复制。
   - 维护者私有技能（`ops-app-docs`）：直接放维护者 `dell` 的 `~/.agents/skills/ops-app-docs/`（与 `~/.omp/agent/AGENTS.local.md` 同属个人维护者私有）。
2. **具体工具以工具本身作前缀/名称，去掉笼统的 `ws-` 泛前缀**：

| 原技能 | 处理方式 | 最终名称 / 位置 |
| --- | --- | --- |
| `ctx` | 保持工具本名 | `skills/ctx` |
| `agent-browser` + `workstation-web-auth` | **合并为单一技能**（登录与凭据安全红线下沉至 `references/auth.md`，移除 `hidden: true`） | `skills/agent-browser` |
| `env-proxy` | 以工具命名 + 补负触发与子 shell 代理 | `skills/mihomo-proxy` |
| `gamma-paper-hunter` + `gamma-book-hunter` | **合并为单一技能**（`references/` 分拆 `paper-workflow.md`、`book-workflow.md`、`campus-access.md`、`mcp-ingest.md`，统一上传上限口径） | `skills/gamma-hunter` |
| `slidev` | 保持工具本名与 `disable-model-invocation: true`，索引下沉 `references/feature-index.md` | `skills/slidev` |
| `t3-delegation` | 保持工具前缀，收紧触发边界 | `skills/t3-delegation` |
| `docs/dev/skill-creation.md` + `find-skills` | **合并为工作站 Skill 规范技能**（补充 Codex 内置 `skill-creator`，不重名；外部检索并入 `references/find-external.md`） | `skills/skill-guide` |
| `system-app-docs` | 迁出公共仓库，改为 `dell` 维护者私有目录并移除失效链接 | `~dell/.agents/skills/ops-app-docs` |
| `hp-smart-tank-linux` | **退役**（移入回收站，非 `rm`） | `~/.local/share/Trash/files/skills-refactor-20261230-v2/optional-skills/hw-hp-smart-tank` |
| `git-push-all`、`product-doc-writer` | **退役**（移入回收站，非 `rm`） | `~/.local/share/Trash/files/skills-refactor-20261230/` |

3. **P1 精简与全机引用同步**：
   - 所有 7 个公共技能入口 `SKILL.md` 均精简至 28–54 行，细节下沉至 `references/`，补齐负触发并清理明文账密示例、`/tmp` 固定路径及 `16 MiB` 口径不一致。
   - 同步更新 [AGENTS.common.md](/opt/workstation-config/rules/AGENTS.common.md)、[AGENTS.local.md](/home/dell/.omp/agent/AGENTS.local.md)、[README.md](/opt/workstation-config/README.md)、`/opt/workstation-config/scientific/paper/skills/`、`~/projects/users/dell/` 活跃文档及 `/srv/projects/shared/` 活跃项目文档与镜像 `paper-*` 技能。

> **历史备注（2026-12-29 公共 `skill-creator` 移除）**：原公共 `skill-creator` 因与 Codex 内置重名且依赖 OpenCode 已于 2026-12-29 移入 `~dell/.local/share/Trash/files/workstation-skill-creator-20261229-231635`（提交 `7e55cc9`）；本次由不重名的 `skill-guide` 承担工作站补充规范。

---

## 2. 部署位置和启动方式

- **公共仓库**：`/opt/workstation-config/`（Git 管理），全员公共入口固定为 7 个目录：
  `agent-browser`、`ctx`、`gamma-hunter`、`mihomo-proxy`、`skill-guide`、`slidev`、`t3-delegation`。
- **维护者私有入口**：`/home/dell/.agents/skills/ops-app-docs/`（实体目录，不被 `ws-config-sync` 同步给其他账号）。
- **同步与生效方式**：
  ```bash
  sudo ws-config-sync sync --dry-run
  sudo ws-config-sync sync
  sudo ws-config-sync status
  ```
  无需重启任何 systemd 服务；已有 Agent 会话新开会话即可刷新技能列表。

---

## 3. 权限边界

| 路径 | 属主 | 权限 | 说明 |
| --- | --- | --- | --- |
| `/opt/workstation-config/{skills,scientific,rules,docs}/` | `dell:dell` | 目录 `0755`、普通文件 `0644`、脚本 `0755` | 全机只读、仅管理员 `dell` 可写 |
| `/home/<user>/.agents/skills/<shared-skill>` | `<user>:<user>` | 软链 | 指向 `/opt/workstation-config/skills/<name>`（7 个） |
| `/home/dell/.agents/skills/ops-app-docs/` | `dell:dell` | `0755` / `0644` | 仅维护者可见，与普通账号严格隔离 |
| `/home/dell/.local/share/Trash/files/skills-refactor-20261230*/` | `dell:dell` | `0700` | 退役及合并前目录完整备份 |

- **凭据隔离**：公共仓库不含任何密钥、Cookie、密码或个人资料；`gamma-hunter` 中 `aps_download.mjs` 继续使用各用户私有目录 `~/.local/share/gamma-paper-hunter/aps-chrome`。

---

## 4. 如何回滚

备份位置：
- 退役/合并前原目录：`/home/dell/.local/share/Trash/files/skills-refactor-20261230/` 与 `/home/dell/.local/share/Trash/files/skills-refactor-20261230-v2/`
- 各账号同步前旧软链与 `AGENTS.md`：`/home/<user>/.local/share/Trash/files/ws-config-sync-<timestamp>/`

如需在 `/opt/workstation-config` 回退本次重构（回退至提交 `7e55cc9`）：

```bash
(
  set -eu
  cd /opt/workstation-config
  git revert --no-commit 7e55cc9..HEAD
  sudo ws-config-sync sync --dry-run
)
```

确认预览无误后执行 `sudo ws-config-sync sync` 并提交回退，同时将 `~dell/.omp/agent/AGENTS.local.md` 中 `ops-app-docs` 还原为 `system-app-docs` 并移走 `~dell/.agents/skills/ops-app-docs/`。回滚仅影响技能布局与生成规则文件，不影响会话历史、凭据或业务数据。

---

## 5. 已知限制

1. **运行态目录缓存**：`gamma-hunter/licensed-access/aps_download.mjs` 默认 Chrome 资料目录保持 `~/.local/share/gamma-paper-hunter/aps-chrome`，避免已有本地浏览器会话失效。
2. **共享项目写入租约**：本次已同步更新 `Pak-script`、`master-yijiang`、`random_meas`、`slidev` 共 4 个共享项目的引用；`/srv/projects/shared/variational_qc/.agents/skills/` 同步期间写入权由 `jinlong` 持有（遵守门禁未强写），待租约空闲后更新其 4 份 `paper-*` 引用即可。
3. **跨客户端发现**：已验证 YAML frontmatter、`name == 目录名`、相对链接与 6 账号文件可读性；未逐一重启所有 GUI 客户端实测自动触发。

---

## 6. 合规与安全风险

1. **缩小全员提示词暴露面**：公共技能从 13 个收敛至 7 个高频核心工具，并移除 `agent-browser` 冗余的 `hidden: true` 使登录与凭据安全红线可直接被模型发现。
2. **最小权限与可回滚**：保持 `dell:dell` 写权限与 `0755/0644` 读权限，所有删除与替代目录均经 `mv` 移入回收站备份，同步前均先执行 `--dry-run` 核对。
