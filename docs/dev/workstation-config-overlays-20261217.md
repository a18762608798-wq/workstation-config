# 工作站多软件公共配置合并引擎部署说明（2026-12-17）

## 1. 改动内容与原因

### 原因
工作站上 Codex、OMP、Claude Code、Antigravity 与 T3 Code 的核心配置文件均将“全机公共项（模型清单、公共 MCP、插件开关、KaLM 向量模型、共享项目信任）”与“个人项（密钥/Token、收藏模型、默认选项、个人项目信任）”混写在同一个 JSON/YAML/TOML 文件中，无法使用软链或整文件复制同步，容易出现跨用户漂移。

### 本次改动（阶段二：`overlays/` + `ws-config-sync --only configs`）
1. 在 `/opt/workstation-config/overlays/` 新增 9 份声明式公共配置清单：
   * `t3-settings.json` → `~/.t3/userdata/settings.json`
   * `codex-config.json` → `~/.codex/config.toml`
   * `claude-settings.json` → `~/.claude/settings.json`
   * `omp-config.json` → `~/.omp/agent/config.yml`
   * `omp-models.json` → `~/.omp/agent/models.yml`
   * `omp-mcp.json` → `~/.omp/agent/mcp.json`
   * `gemini-config.json` → `~/.gemini/config/config.json`
   * `gemini-mcp.json` → `~/.gemini/config/mcp_config.json`
   * `agy-cli-settings.json` → `~/.gemini/antigravity-cli/settings.json`
2. 升级 `/usr/local/bin/ws-config-sync`，新增 `configs` 合并引擎：
   * 支持 `enforce`（深合并公共字段）、`defaults`（按点路径仅在缺失时补默认值，绝不深入覆盖已有复合偏好对象）、`union_lists`（列表去重追加）、`merge_env_arrays`（按 `name` 更新 T3 非敏感环境变量，跳过 `sensitive: true`）。
   * 支持 `{HOME}` 与 `{USER}` 模板展开。
   * 内置敏感字段硬拒拦截（`assert_no_secrets_in_spec`），若清单中误含 `apiKey` / `AUTH_TOKEN` / `secret` / `password` / `sensitive: true` 会直接拒绝执行。
   * 写入前执行语义对比（无差异不写盘）与回环解析校验（`json.loads` / `yaml.safe_load` / `tomllib.loads` 必须完全一致），变更前将原文件备份至各自回收站，并保留原属主与文件权限。
3. 同步更新 `/opt/workstation-config/rules/AGENTS.common.md` 与 `README.md`，记录阶段二用法。

---

## 2. 部署位置和启动方式

* **清单目录**：`/opt/workstation-config/overlays/*.json`
* **执行入口**：`/usr/local/bin/ws-config-sync`（依赖系统 Python 3.12 标准库 `json`/`tomllib` 与系统已安装的 `PyYAML`）
* **常用命令**：
  * 检查全员状态：`sudo ws-config-sync status`（可加 `--only configs` 或 `--config t3-settings`）
  * 预览变更：`sudo ws-config-sync sync --only configs --dry-run`
  * 应用变更：`sudo ws-config-sync sync --only configs`（或 `sudo ws-config-sync sync` 全量同步 skills + rules + configs）
  * 普通用户自助检查/同步本人：`ws-config-sync status` / `ws-config-sync sync --only configs --dry-run`
* **生效方式**：CLI 工具下次启动自动读取新配置；T3 Code 在新建会话或对应用户重启 `t3code.service` 后生效。

---

## 3. 权限边界

* `/usr/local/bin/ws-config-sync`：`root:root`，`0755`。
* `/opt/workstation-config/overlays/`：`dell:dell`，目录 `0755`、文件 `0644`（全员只读、仅 `dell` 可编辑）。
* 各用户目标配置文件：更新时严格保留原 `<user>:<user>` 属主与原权限模式（如 `0600`）；备份存入 `/home/<user>/.local/share/Trash/files/ws-config-sync-<timestamp>/configs/`（`0700`）。
* 凭据边界：清单中严禁写入任何密钥或 Token；脚本仅打印变更字段路径，不打印字段原文。

---

## 4. 如何回滚

每次由 `ws-config-sync` 实际修改的文件都会先备份到各用户回收站 `/home/<user>/.local/share/Trash/files/ws-config-sync-<STAMP>/configs/<overlay>-<filename>`。

如需回滚某次配置合并：

```bash
STAMP="<对应的时间戳>"
RB_TS="$(date +%Y%m%d-%H%M%S)"
# 以回滚单个文件为例（按需遍历 6 名用户）：
for u in dell yijiang xue jinlong wenjing zhenyu; do
  bak="/home/$u/.local/share/Trash/files/ws-config-sync-${STAMP}/configs"
  [ -d "$bak" ] || continue
  rb="/home/$u/.local/share/Trash/files/ws-config-rollback-${RB_TS}"
  mkdir -p "$rb"
  # 按需将对应备份文件 mv 回目标路径，并保持属主与原权限：
  # mv "/home/$u/.t3/userdata/settings.json" "$rb/"
  # mv "$bak/t3-settings-settings.json" "/home/$u/.t3/userdata/settings.json"
  # chown "$u:$u" "/home/$u/.t3/userdata/settings.json"
done
```

若要撤回阶段二本身：将 `/opt/workstation-config/overlays` 移入回收站，并将 `/usr/local/bin/ws-config-sync` 恢复为阶段一版本即可（本次初始化时全机 54 项目标均已对齐，未重写任何用户配置文件）。

---

## 5. 已知限制

1. **TOML 注释不保留**：仅当 `codex-config` 发生实际字段变更并重写 `~/.codex/config.toml` 时，基于 `tomllib` 解析结果重新序列化会移除原 TOML 中的行内注释（无语义变化时不会重写文件）。
2. **仅对已存在文件执行合并**：为避免向未初始化某工具的用户强行创建空壳配置，目标配置文件不存在时 `configs` 引擎会自动跳过该项。
3. **删除公共项需显式处理**：`enforce` 和 `union_lists` 默认采用增量/覆盖语义，如需从全员配置中**移除**某个已废弃的 MCP 键，当前需人工或临时脚本移除（防止误删用户私有 MCP）。

---

## 6. 合规与安全风险

* **最小权限与防注入**：`/usr/local/bin/ws-config-sync` 以 `root` 执行时仅解析 `/opt/workstation-config/overlays/*.json` 的静态 JSON 数据，不执行任何外部代码；并强制拦截所有常见密钥字段名与 `sensitive: true` 条目，防止误将 Token 写入公共只读仓库。
* **广域配置影响**：修改 `overlays/` 并执行同步会影响全部 6 名用户的 Agent 模型、权限策略与 MCP 接入，操作前务必先执行 `--dry-run` 核对变更路径，并通过 `/opt/workstation-config` 的 Git 提交记录留痕。
