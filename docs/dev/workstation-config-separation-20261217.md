# 工作站公共 Agent 配置分离部署说明（2026-12-17）

## 1. 改动内容与原因

### 背景与问题
此前全机 6 个用户（`dell, yijiang, xue, jinlong, wenjing, zhenyu`）各自保存一份独立的 `~/.agents/skills/` 副本，且 `~/.omp/agent/AGENTS.md` 将公共规则与 `dell` 私人规则混写在同一文件中。每次更新公共 skill（如 `slidev`）或公共规则都需要手动 `sudo` 复制同步，既繁琐又容易覆盖个人配置或引入漂移；同时仅有 `dell` 存在 `~/.gemini/config/skills.json` 且硬编码了 `/home/dell/.agents/skills`。

### 本次改动（阶段一：公共 Skills + `AGENTS.md` 规则分离）
1. 建立公共配置目录 `/opt/workstation-config/`（Git 管理），统一托管：
   * 13 个公共 Skills：`/opt/workstation-config/skills/<name>/`（`agent-browser`, `ctx`, `env-proxy`, `find-skills`, `gamma-book-hunter`, `gamma-paper-hunter`, `git-push-all`, `hp-smart-tank-linux`, `product-doc-writer`, `skill-creator`, `slidev`, `system-app-docs`, `workstation-web-auth`）。
   * 公共规则源：`/opt/workstation-config/rules/AGENTS.common.md`。
2. 拆分个人规则：将 `dell` 原有的「私人规则」迁入 `/home/dell/.omp/agent/AGENTS.local.md`，为其余 5 名用户创建空的 `~/.omp/agent/AGENTS.local.md`。
3. 部署系统级幂等同步工具 `/usr/local/bin/ws-config-sync`：
   * 将各用户 `~/.agents/skills/<shared-skill>` 替换为指向 `/opt/workstation-config/skills/<shared-skill>` 的符号链接（原有目录移入各自回收站备份），不触碰任何用户私有 skill 目录。
   * 统一全机 6 名用户的 `~/.gemini/config/skills.json` 为 `["/opt/workstation-config/skills", "~/.agents/skills"]`（保留用户额外自定义的条目，消除 `/home/dell` 硬编码）。
   * 将 `/opt/workstation-config/rules/AGENTS.common.md` 与各人 `~/.omp/agent/AGENTS.local.md` 拼接并原子写入 `~/.omp/agent/AGENTS.md`；原有的 `~/.codex/AGENTS.md`、`~/.claude/CLAUDE.md`、`~/.gemini/GEMINI.md` 软链保持不变。
4. **未包含项（留待阶段二）**：Codex `config.toml`、OMP `config.yml`/`models.yml`、Claude `settings.json`、T3 `settings.json` 等软件级配置文件的公共字段合并暂未实施，纯个人凭据与状态文件（`auth.json`、`agnxai.key`、`agent.db`、`.env`、`service.env` 等）未做任何改动。

---

## 2. 部署位置和启动方式

* **公共配置仓库**：`/opt/workstation-config/`
  * 公共 Skills：`/opt/workstation-config/skills/`
  * 公共规则：`/opt/workstation-config/rules/AGENTS.common.md`
  * 说明文档：`/opt/workstation-config/docs/dev/workstation-config-separation-20261217.md`
* **同步脚本**：`/usr/local/bin/ws-config-sync`（Python 3 标准库实现，无第三方依赖）
* **用户侧入口**：
  * `~/.agents/skills/<name> -> /opt/workstation-config/skills/<name>`
  * `~/.gemini/config/skills.json`
  * `~/.omp/agent/AGENTS.local.md`（个人规则源）
  * `~/.omp/agent/AGENTS.md`（由 `ws-config-sync` 自动生成，`codex`/`claude`/`gemini` 均软链指向它）
* **常用命令与生效方式**：
  * 修改已有公共 skill：直接编辑 `/opt/workstation-config/skills/<name>/...`，下次会话/读取即时生效，**无需重启服务或运行同步命令**。
  * 新增/删除公共 skill 或修改 `AGENTS.common.md`：`sudo ws-config-sync sync`（先用 `sudo ws-config-sync sync --dry-run` 预览）。
  * 普通用户修改本人 `AGENTS.local.md`：无须提权，直接运行 `ws-config-sync sync --only rules`。
  * 状态巡检：`sudo ws-config-sync status`（普通用户运行 `ws-config-sync status` 仅检查自身）。
  * 不涉及 systemd 守护进程重启；已在运行中的 Agent 会话如需加载最新规则或 skill 索引，新开会话即可生效。

---

## 3. 权限边界

| 路径 | 属主 | 权限 | 说明 |
|---|---|---|---|
| `/usr/local/bin/ws-config-sync` | `root:root` | `0755` | 仅 root 可修改，保证 `sudo ws-config-sync` 执行链不可被非特权用户篡改 |
| `/opt/workstation-config/` | `dell:dell` | `0755` | 管理员 `dell` 可日常免 `sudo` 编辑公共 skill/规则并做 Git 记录；其他用户仅只读遍历 |
| `/opt/workstation-config/skills/` 与 `rules/` | `dell:dell` | 目录 `0755`、文件 `0644`（脚本 `0755`） | `ws-config-sync` 同步前自动收敛为 `u+rwX,go+rX,go-w`（已修复原 `ctx` skill `0700/0600` 不可读问题）；普通用户无写权限 |
| `/home/<user>/.agents/skills/` | `<user>:<user>` | `0755` | 保持用户自有目录，用户可自由添加/删除个人 skill；不放宽 `/home/<user>` 的 `0750` 权限 |
| `/home/<user>/.omp/agent/AGENTS*.md` | `<user>:<user>` | `0644` | 严格按用户隔离，非 root 执行 `ws-config-sync` 时禁止指定其他 `--user` |
| `/home/<user>/.local/share/Trash/files/ws-config-sync-*` | `<user>:<user>` | `0700` | 迁移与更新备份留在各自回收站，不跨用户存放 |

* **凭据隔离**：`/opt/workstation-config/` 不存放任何 API Key、Token、Cookie、密码或个人资料文件。

---

## 4. 如何回滚

2026-12-17 首次迁移前的全量原始文件已按用户分别备份在各自回收站：
`/home/<user>/.local/share/Trash/files/ws-config-sync-20261217-225900/`
（包含 `skills/<13个skill>`、`omp/AGENTS.md`，以及 `dell` 的 `gemini/skills.json`）。

如需完整回滚到迁移前状态（由 `dell` 使用 `sudo` 执行）：

```bash
STAMP="20261217-225900"
ROLLBACK_TS="$(date +%Y%m%d-%H%M%S)"
for u in dell yijiang xue jinlong wenjing zhenyu; do
  bak="/home/$u/.local/share/Trash/files/ws-config-sync-${STAMP}"
  rb="/home/$u/.local/share/Trash/files/ws-config-rollback-${ROLLBACK_TS}"
  mkdir -p "$rb/skills" "$rb/omp" "$rb/gemini"
  # 1. 还原 13 个 skill 实体目录（先将软链移走）
  for s in "$bak"/skills/*; do
    name="$(basename "$s")"
    [ -L "/home/$u/.agents/skills/$name" ] && mv "/home/$u/.agents/skills/$name" "$rb/skills/$name"
    mv "$s" "/home/$u/.agents/skills/$name"
  done
  # 2. 还原原 AGENTS.md
  if [ -f "$bak/omp/AGENTS.md" ]; then
    mv "/home/$u/.omp/agent/AGENTS.md" "$rb/omp/AGENTS.md"
    mv "$bak/omp/AGENTS.md" "/home/$u/.omp/agent/AGENTS.md"
  fi
  # 3. 还原或移走 skills.json
  if [ -f "$bak/gemini/skills.json" ]; then
    mv "/home/$u/.gemini/config/skills.json" "$rb/gemini/skills.json"
    mv "$bak/gemini/skills.json" "/home/$u/.gemini/config/skills.json"
  elif [ -f "/home/$u/.gemini/config/skills.json" ]; then
    mv "/home/$u/.gemini/config/skills.json" "$rb/gemini/skills.json"
  fi
  chown -R "$u:$u" "/home/$u/.agents/skills" "/home/$u/.omp/agent/AGENTS.md" "$rb"
done
# 可选：移走同步脚本与公共配置目录（使用 mv 移入回收站，不用 rm）
# sudo mv /usr/local/bin/ws-config-sync /root/.local/share/Trash/files/
# sudo mv /opt/workstation-config /root/.local/share/Trash/files/
```

回滚影响范围：6 名用户恢复为各自独立的 skill 实体副本与原 `AGENTS.md`，不会影响任何个人会话历史、记忆库、凭据或软件设置。

---

## 5. 已知限制

1. **直接编辑 `~/.omp/agent/AGENTS.md` 会被下次同步覆盖**：用户应编辑 `~/.omp/agent/AGENTS.local.md`（公共规则改 `/opt/workstation-config/rules/AGENTS.common.md`）；不过覆盖前旧文件会自动备份到用户回收站，不会丢失内容。
2. **新增公共 skill 仍需运行一次同步命令**：修改已有公共 skill 实时生效；但新增或删除公共 skill 目录名时，需要 `dell` 运行一次 `sudo ws-config-sync sync` 为 6 名用户增删对应软链。
3. **软链跟随兼容性**：已检查 OMP 源码显式支持顶层目录软链，并已通过 `skills.json` 让 Antigravity 直接扫描 `/opt/workstation-config/skills`；若未来有第三方工具不支持 `~/.agents/skills/` 内目录软链，可改由其配置直接指向 `/opt/workstation-config/skills`。
4. **未覆盖范围**：`/etc/skel` 未配置自动初始化模板，若未来在工作站新建第 7 个 Linux 用户，需将其用户名加入 `/usr/local/bin/ws-config-sync` 的 `DEFAULT_USERS` 后执行同步。

---

## 6. 合规与安全风险

1. **提权执行边界**：`/usr/local/bin/ws-config-sync` 以 `root` 运行时会读取 `/opt/workstation-config/`（属主 `dell:dell`）中的纯文本与目录名，**绝不执行**其中任何脚本或代码；但仍需注意 `/opt/workstation-config/` 具备对全机 6 名用户 Agent 系统提示词（`AGENTS.common.md`）与工作流指令（`skills/`）的广播影响力，应严格限制为仅管理员 `dell` 可写，并保留 Git 提交审计记录。
2. **多用户可见性**：`/opt/workstation-config/` 对本机所有登录用户可读（`0755/0644`），严禁将个人资料、私有 Token、内网密码或敏感实验数据写入该目录；所有凭据与个人配置必须留在各用户的受保护家目录内。
3. **已有 skill 文本中的路径示例**：部分原有 skill 文档（如 `hp-smart-tank-linux`、`gamma-*-hunter`、`git-push-all`）包含 `/home/dell/...` 作为历史示例或宿主机挂载路径说明，不影响文件读取与权限边界，后续可按需逐步泛化。
