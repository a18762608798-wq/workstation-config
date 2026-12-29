# AgnxAI 模型调整与 Antigravity 网关退役（2026-12-23）

## 改动内容与原因

当前密钥的上游目录已无 Gemini。使用 Responses API 实测 GPT-6.3 Astra 可以完成请求。按本次选择，AgnxAI 只展示 GPT-6.2 Sol、GPT-6.3 Astra 和 Claude Haiku 5.5。变更覆盖 dell、yijiang、xue、jinlong、wenjing、zhenyu。

- `overlays/t3-settings.json` 移除 `antigravity-agnxai` 实例、模型偏好和网关环境变量模板。官方 Antigravity 实例与 Gemini Helium 默认选择保持原样。在 T3 的 Claude 和官方 Antigravity 选择器隐藏 Sonnet 5.5、Opus 5.5 和 Fable 5.2。Claude 自定义清单只保留 Haiku，另隐藏内置 Opus 5.6 和 Sonnet 5.6。Codex (AgnxAI) 和 OMP 排序加入 Astra。
- `overlays/claude-settings.json` 精简可用模型和选择器，移除 Sonnet、Opus、Fable 默认映射。保留 Haiku 5.5 及既有认证方式。
- `overlays/omp-models.json` 和 `overlays/omp-config.json` 同步调整 AgnxAI 模型定义与启用清单。Astra 使用 openai-responses。仅 dell 的 OMP 默认角色引用已下架的 Hydrogen，改为 `agnxai/gpt-6.3-astra:medium`。其余角色和其他账号默认值不变。
- 同步工具递归合并字典并对 enabledModels 取并集。单独从六个账号的 T3 设置删除旧实例和偏好，从 Claude 设置删除旧别名，从 OMP 启用清单删除旧模型。同步模板本身不会清除以后从旧备份恢复的这些字段。
- 每个账号从自己的 `~/.codex/model-catalog-without-astra.json` 复制 Astra 描述至 `~/.codex/model-catalog-agnxai-sol.json`，沿用 T3 启动路径，设为可见，使用 HTTP 流式响应。为 `~/.codex/agnxai.config.toml` 追加该目录路径，使 CLI 和 T3 共用两个模型。默认仍为 Sol。新建账号需另行准备该目录和 profile。

## 部署与生效

公共清单位于 `/opt/workstation-config/overlays/`。两轮变更都先执行 `sudo ws-config-sync sync --dry-run`，再执行 `sudo ws-config-sync sync`。正式入口仍为 `/usr/local/bin/{agy,claude,codex,omp}`。停用的两个系统网关入口和 dell 的旧本地包装目录已移到对应回收站。未调整官方 Gemini CLI 的登录或配置。

新开的客户端读取更新后的设置。已对 dell 的 T3 实例使用本机只读短期会话调用 `server.refreshProviders`，刷新 codex-agnxai、omp 和 claudeAgent 后撤销会话。未重启 t3code.service。其他正在运行的客户端如有旧缓存，可从 Providers 刷新模型。原有会话保留历史模型记录。

## 权限与合规风险

公共 JSON 和本文由 dell 维护，权限 0644。退役的系统入口原为 root:root 0755。各用户配置保持原属主及权限，通常为 0600，dell 的 OMP models.yml 保留 0664，父目录限制访问。使用 sudo 同步公共配置，额外迁移与校验按对应用户身份运行。

本次未更换或跨账号复制密钥。移除实例不会吊销上游授权或清理独立凭据存储。共享密钥仍有额度竞争、费用归属和外部数据传输风险。备份可能含凭据，须留在各自的私有目录，禁止上传或提交。未增加网络监听端口。

## 回滚

以下命令供 dell 在本次变更后未发生其他配置编辑时使用。若存在后续编辑，应从备份按字段恢复，避免覆盖个人设置。回滚恢复旧入口和旧模型选择，无法恢复上游 Gemini 供给。按账号保存的完整备份位于 `~/.local/share/Trash/files/agnxai-20261223-211207/`，根目录权限 0700。两轮同步工具的增量备份另存于同一回收站的 `ws-config-sync-20261223-211328` 和 `ws-config-sync-20261223-211502`。

```bash
set -e
stamp=agnxai-20261223-211207
saved="$HOME/.local/share/Trash/files/$stamp"
system="/root/.local/share/Trash/files/$stamp"
sudo mv -n "$system/agy-agnxai" /usr/local/bin/
sudo mv -n "$system/agnxai-acp" /opt/antigravity/
mv -n "$saved/antigravity-agnxai" "$HOME/.t3/bin/"
cp -p "$saved"/overlays/{claude-settings,omp-config,omp-models,t3-settings}.json /opt/workstation-config/overlays/
for account in dell yijiang xue jinlong wenjing zhenyu; do
  sudo -Hu "$account" bash -eu -c '
    cd "$HOME"
    saved=".local/share/Trash/files/$1"
    for f in .t3/userdata/settings.json .claude/settings.json .omp/agent/config.yml .omp/agent/models.yml .codex/model-catalog-agnxai-sol.json .codex/agnxai.config.toml; do
      cp -p "$saved/$f" "$f"
    done
  ' bash "$stamp"
done
sudo ws-config-sync sync --dry-run
sudo ws-config-sync sync
```

## 验证和已知限制

六个账号已按普通用户身份验证模型目录、默认角色、配置权限、Claude 认证字段和 OMP 非模型字段。再次预览均无待同步项。dell 已验证 `omp models agnxai`、Codex profile 加载、以 T3 启动参数执行的 Codex app-server 模型列表及 T3 运行中目录。未在其他账号发起推理请求或刷新其运行中服务。T3 隐藏清单按具体模型 ID 生效，未来内置新版本可能需要单独隐藏。
