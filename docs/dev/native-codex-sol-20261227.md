# 在原生 Codex 与 T3 Code 中恢复 GPT-6.2 Sol

2026-12-27，适用于 dell、yijiang、xue、jinlong、wenjing、zhenyu。

## 改动与原因

六个账号的原生 Codex 目录已包含完整的 `gpt-6.2-sol` 描述，但该条目的 `visibility` 为 `hide`，T3 也单独隐藏了它。各账号的 `~/.codex/model-catalog-without-astra.json` 中仅将该值改为 `list`。保留原文件名以兼容 `~/.codex/config.toml` 中的目录路径。

在 `/opt/workstation-config/overlays/t3-settings.json` 的 `enforce.providerModelPreferences.codex` 下，从 `hiddenModels` 移除 Sol，在 `modelOrder` 中放到 Astra 与 Luna 之间。运行 `sudo ws-config-sync sync --dry-run` 确认只涉及这两项，再执行 `sudo ws-config-sync sync`。各账号的目标文件为 `~/.t3/userdata/settings.json`。

确认原生调用和 T3 运行时目录后，移除 `skills/t3-delegation/SKILL.md` 中临时增加的 6.1 Sol 回退。第二项使用 `codex` 和 `gpt-6.2-sol`。第一、三、四项及原有切换条件保持不变。未更改默认模型、推理等级、OMP 或 AgnxAI 实例。

## 部署与生效

启动入口仍为 `/usr/local/bin/codex` 和 `/usr/local/bin/t3`，分别指向原有的 `/opt/codex/current/bin/codex` 和 `/opt/t3/current/t3`。未更换二进制，未重启用户级 `t3code.service`。新启动的 Codex 进程使用新目录。已在 dell 的本机 T3 调用 `server.refreshProviders`，指定 `instanceId=codex`、`fresh=true` 和 `refreshModels=true`。其他已启动的客户端若仍展示旧列表，可在 Providers 中刷新 Codex。技能文件通过已有软链接共享，重新读取技能时生效。

## 权限边界与合规风险

公共模板和技能由 dell 维护，权限 0644。使用 sudo 以每个普通账号的身份备份和变更其模型目录。模型目录与 T3 设置保持对应账号所有、权限 0600。私有备份位于各账号的 `~/.local/state/model-defaults/20261227-191907-native-sol/`，目录权限 0700，文件 `catalog.json` 和 `t3.json` 权限 0600。dell 的同名目录另有公共模板与技能的原始副本。备份可能包含个人配置，禁止上传或提交。

仅刷新 dell 的本地服务，使用短期受限会话，操作后撤销。未新增对外监听端口，未复制登录凭据或改变模型授权。实际请求使用调用者自己的订阅及额度，后续按既有降级规则转入 AgnxAI 可能计费。

## 验证与已知限制

逐账号核对路径、属主、权限和 JSON 差异，确认仅变动一项模型可见性和两项 T3 偏好。六个技能入口校验和一致，再次同步预览无待处理项。dell 通过官方 OpenAI 实例执行只读、临时的 Sol 请求得到 SOL_OK。T3 刷新返回 ready，委派目录返回原生 Sol 且允许子任务。未替其他账号发起推理请求。新账号需具备相应的原生模型目录，现有同步工具只同步目录路径与 T3 偏好。旧的 2026-12-14 Astra 迁移脚本会再次隐藏 Sol，不应重跑该历史迁移。

## 回滚

以下命令由 dell 执行，回到本次变更前的状态，包括临时的 6.1 回退。仅在备份后未另改相关文件时整份恢复。若已有后续变更，仅按以上字段合并。T3 设置由公共模板重建，保留其余个人设置。

```bash
set -eu
tag=20261227-191907-native-sol
saved="$HOME/.local/state/model-defaults/$tag"
cd /opt/workstation-config
cp -p "$saved/SKILL.md" skills/t3-delegation/SKILL.md
cp -p "$saved/t3-settings.json" overlays/t3-settings.json
sudo ws-config-sync sync --dry-run
sudo ws-config-sync sync
for name in dell yijiang xue jinlong wenjing zhenyu; do
  sudo -Hu "$name" bash -eu -c '
    cd "$HOME"
    cp -p ".local/state/model-defaults/$1/catalog.json" .codex/model-catalog-without-astra.json
  ' bash "$tag"
done
sudo ws-config-sync sync --dry-run
```

回滚后刷新各运行中实例的 Codex 模型列表，确认 Sol 已隐藏。
