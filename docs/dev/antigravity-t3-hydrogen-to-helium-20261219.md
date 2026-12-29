# Antigravity 与 T3 Code 公共配置从 Hydrogen 切换至 Helium（2026-12-19）

## 1. 改动内容与原因

### 原因
Google DeepMind 于 2026-12-18 正式发布 `Gemini Helium`（模型 ID：`gemini-helium`），作为 `Gemini 4 Hydrogen` 的直接替代版本，且本机原生 Antigravity（`agy 1.5.31`）的 Google 账号目录已下发 `gemini-helium`。为使工作站全部 6 名用户（`dell`、`yijiang`、`xue`、`jinlong`、`wenjing`、`zhenyu`）默认使用新模型并保持下拉列表整洁，将原生 Antigravity 与 T3 Code 的公共配置从 Hydrogen 迁移至 Helium。

### 改动清单
1. **公共配置清单**（`/opt/workstation-config/overlays/`）：
   - `/opt/workstation-config/overlays/t3-settings.json`：
     - `enforce.providerModelPreferences.antigravity.hiddenModels`：新增 `"gemini-4-hydrogen"`。
     - `enforce.providerModelPreferences.antigravity.modelOrder`：将 `"gemini-4-hydrogen"` 替换为 `"gemini-helium"`（顺序为 `["gemini-helium", "claude-opus-5-5", "claude-sonnet-5-5"]`）。
     - `defaults.defaultModelSelection.model`：由 `"gemini-4-hydrogen"` 改为 `"gemini-helium"`（保持 `instanceId: "antigravity"` 与 `thought_level: "medium"`）。
   - `/opt/workstation-config/overlays/agy-cli-settings.json`：
     - `defaults.model`：由 `"Gemini 4 Hydrogen (High)"` 改为 `"gemini-helium"`。
2. **6 个用户既有默认项平滑迁移**：
   - 因 `ws-config-sync` 的 `defaults` 语义仅在字段缺失时补齐，不覆盖既有值，本次额外将 6 个用户中原本指向 `antigravity` / `gemini-4-hydrogen` 的 `~/.t3/userdata/settings.json`（保留各自原有 `thought_level` 档位，`dell` 维持 `high`，其余 5 人维持 `medium`）以及 `~/.gemini/antigravity-cli/settings.json` 中原本的 `"Gemini 4 Hydrogen (High)"` 原子更新为 `"gemini-helium"`。
3. **刻意保留项（未改动）**：
   - `antigravity-agnxai`（`t3-settings.json` 中的 `AGY_LLM_GATEWAY_MODELS`、`/opt/antigravity/agnxai-acp/agy`、`/usr/local/bin/agy-agnxai`）与 OMP 的 `agnxai/gemini-4-hydrogen`（`omp-models.json`、`omp-config.json`、`t3-settings.json` 中 `omp.modelOrder`）**暂维持 `gemini-4-hydrogen`**。原因：2026-12-19 实测 `portal.agnxai.com/v1/models` 及 `POST /v1/chat/completions` 对 `gemini-helium` 返回 HTTP 404（`No available channel for model gemini-helium under group official`），待 AgnxAI 上游上架后再行切换。

## 2. 部署位置和启动方式

- **公共清单路径**：
  - `/opt/workstation-config/overlays/t3-settings.json`
  - `/opt/workstation-config/overlays/agy-cli-settings.json`
- **同步入口**：`/usr/local/bin/ws-config-sync`（本次执行 `sudo ws-config-sync sync --only configs --config t3-settings --config agy-cli-settings`）。
- **生效方式**：
  - T3 Code 支持热加载 `~/.t3/userdata/settings.json`，**无需重启 `t3code.service`**；新建线程及模型下拉列表将立即生效。
  - Antigravity CLI（`agy`）在新启动会话时读取 `~/.gemini/antigravity-cli/settings.json`。

## 3. 权限边界

- `/opt/workstation-config/overlays/*.json` 保持 `dell:dell`、`0644`（全员可读、普通用户不可写），不含任何密钥或敏感字段。
- 6 个用户的目标配置文件全部保持原属主 `<user>:<user>` 与原权限模式：
  - `~/.t3/userdata/settings.json`：`0600`（`dell`、`yijiang`、`xue`、`jinlong`、`wenjing`、`zhenyu` 各属本人）。
  - `~/.gemini/antigravity-cli/settings.json`：`0600`（各属本人）。
- 跨账号同步与迁移仅通过管理员 `sudo` 执行，未放宽任何个人家目录或配置目录权限，并已以普通账号 `yijiang` 验证 `ws-config-sync status` 正常。

## 4. 如何回滚

### 4.1 回滚公共清单
在 `/opt/workstation-config/` 中恢复 `overlays/t3-settings.json` 与 `overlays/agy-cli-settings.json`（或手动将上述 `gemini-helium` 改回 `gemini-4-hydrogen` / `Gemini 4 Hydrogen (High)` 并从 `antigravity.hiddenModels` 移除 `gemini-4-hydrogen`），再执行：

```bash
sudo ws-config-sync sync --only configs --config t3-settings --config agy-cli-settings --dry-run
sudo ws-config-sync sync --only configs --config t3-settings --config agy-cli-settings
```

### 4.2 回滚 6 个用户的配置文件
本次变更前已在各用户回收站留存完整备份（`ws-config-sync` 备份位于 `~/.local/share/Trash/files/ws-config-sync-20261219-*/configs/`，既有默认项迁移前备份位于 `~/.local/share/Trash/files/hydrogen-to-helium-20261219-013611/`）。如需整文件恢复至迁移前状态（注意：会同时撤销该时间点之后用户的个人 T3/agy 设置变更）：

```bash
RB_TS="$(date +%Y%m%d-%H%M%S)"
for u in dell yijiang xue jinlong wenjing zhenyu; do
  # 若需回到 ws-config-sync 之前，优先取 ws-config-sync-* 目录中的 t3-settings-settings.json
  bak_mig="/home/$u/.local/share/Trash/files/hydrogen-to-helium-20261219-013611"
  rb="/home/$u/.local/share/Trash/files/helium-rollback-${RB_TS}"
  sudo -H -u "$u" mkdir -p -m 700 "$rb"
  if [ -f "$bak_mig/agy-cli-settings.json" ]; then
    sudo -H -u "$u" mv "/home/$u/.gemini/antigravity-cli/settings.json" "$rb/agy-cli-settings.json"
    sudo -H -u "$u" cp -p "$bak_mig/agy-cli-settings.json" "/home/$u/.gemini/antigravity-cli/settings.json"
  fi
done
```

回滚后原生 Antigravity 与 T3 默认模型恢复为 `gemini-4-hydrogen` / `Gemini 4 Hydrogen (High)`，不影响已有会话历史与登录态。

## 5. 已知限制

- **AgnxAI 线路未同步切换**：`Antigravity (AgnxAI)` 与 OMP 下的 `agnxai/gemini-4-hydrogen` 依赖第三方网关 `portal.agnxai.com`，当前上游尚未提供 `gemini-helium`。
- **`agy 1.5.31` 本地缓存的 `optionDescriptors`**：`agy 1.5.31` 发布于 `gemini-helium` 上线之前，T3 Code 在首次选择 `gemini-helium` 前，其缓存中的 `optionDescriptors` 可能为空，实际选择该模型并建立会话后会由 ACP 动态同步思考档位选项。
- **已运行会话不受影响**：已打开的 T3 线程与运行中的 `agy` 终端会话保持其原选定模型，新开线程或新启动 CLI 时生效。

## 6. 合规与安全风险

- 本次仅修改公共模型名称与显示偏好，不涉及任何 API Key、OAuth 凭据或网络边界变更；`/opt/workstation-config/overlays/` 继续受 `ws-config-sync` 的敏感字段硬拒校验保护。
- 跨账号修改采用逐用户回收站备份 + 原子写盘 + 回环 JSON 解析校验，未更改任何账号的个人密钥与目录权限。
