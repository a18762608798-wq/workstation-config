# 停用 T3 的 Claude 实例并恢复 Claude Code 默认选模（2026-12-23）

## 变更范围和原因

本次取代同日 AgnxAI 模型调整中有关 Claude Code 和 T3 独立 Claude 实例的设置。涉及 dell、yijiang、xue、jinlong、wenjing、zhenyu。保留 OMP 的 Haiku、官方 Antigravity、Codex 和其他提供商的设置。

- `overlays/t3-settings.json` 显式设置 `providerInstances.claudeAgent.enabled=false`。T3 会补建缺失的内置实例，默认启用 Claude。清除自定义名称、启动路径、模型清单和 `providerModelPreferences.claudeAgent`，保留原有 usageAccess 偏好。六个账号均无项目级 Claude 启用覆盖。
- `overlays/claude-settings.json` 和每个账号的 `~/.claude/settings.json` 移除 `availableModels`、`modelPicker`、`model` 与 `env.ANTHROPIC_DEFAULT_HAIKU_MODEL`。Claude Code 自行选择默认模型。AgnxAI 地址、凭据、推理等级、权限和其余选项保持原样。

## 部署和启动方式

公共配置位于 `/opt/workstation-config/overlays/`。执行 `sudo ws-config-sync sync --dry-run` 预览后执行 `sudo ws-config-sync sync`。同步工具递归合并字典，因此以各用户身份单独清除旧字段。T3 读取 `~/.t3/userdata/settings.json`，dell 的运行实例已确认禁用，无需重启 t3code.service。重新启动 `/usr/local/bin/claude` 即读取默认选模配置。未改动系统二进制、包装脚本或历史会话。

## 权限和合规风险

公共配置和本文为 dell 所有，模式 0644。账号配置保留原属主和权限，各账号的回收站备份目录为 0700。sudo 用于公共同步和切换账号，未分发、输出或修改凭据。备份可能含个人令牌，禁止上传。Claude Code 仍使用 AgnxAI，发送内容和计费仍受网关策略约束。未增加网络服务。

## 回滚

仅在没有后续编辑时由 dell 执行以下命令。若之后有其他修改，按备份选择性恢复上述字段，避免覆盖用户设置和新密钥。回滚会重新启用 T3 Claude 并恢复 Haiku 白名单。

```bash
set -e
stamp=claude-defaults-20261223-213915
cp -p "$HOME/.local/share/Trash/files/$stamp/overlays/"{claude-settings,t3-settings}.json /opt/workstation-config/overlays/
for account in dell yijiang xue jinlong wenjing zhenyu; do
  sudo -Hu "$account" bash -eu -c '
    cd "$HOME"
    for file in .claude/settings.json .t3/userdata/settings.json; do
      cp -p ".local/share/Trash/files/$1/$file" "$file"
    done
  ' bash "$stamp"
done
sudo ws-config-sync sync --dry-run
sudo ws-config-sync sync
```

## 验证与限制

六个账号逐字段对比备份，确认范围外配置不变，复查同步无差异。Claude Code 2.1.347 可运行。T3 的设置页或能力清单仍可能列出已禁用的内置实例，常规模型选择器按启用状态过滤。此次未发起推理，网关不一定支持 Claude Code 默认选中的所有模型。
