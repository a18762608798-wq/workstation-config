# 在工作站创建 Skill

## 创建一个 Skill

有文件写入权限的 Agent 可以直接创建目录和 `SKILL.md`。先按用途选择位置，检查同名文件和软链，避免误改公共内容。

| 使用范围 | 工作站约定位置 |
| --- | --- |
| 仅当前用户 | `~/.agents/skills/<name>/SKILL.md` |
| 仅当前项目 | 项目根目录下的 `.agents/skills/<name>/SKILL.md` |
| 全机共享 | 由维护者在 `/opt/workstation-config/skills/<name>/SKILL.md` 创建，按下文预览并同步 |

例如，在 `meeting-actions/SKILL.md` 中写入以下内容。

```markdown
---
name: meeting-actions
description: 用户要求从会议纪要中提取待办、负责人和截止日期时使用。
---

每行列出一项已商定的任务、负责人、截止日期和对应的原文依据。
原文未说明的字段填“未指定”。把讨论中的提议单独列为待确认事项。
```

目录名和 `name` 保持一致。长示例、详细流程可放在 `references/`，在入口说明何时查阅。只有需要重复执行的操作才另加脚本。

## 验证发现和行为

在目标客户端刷新技能列表或新开会话，确认名称和来源路径。用“从这份纪要提取待办”和“帮我校对这份纪要”分别检查适用和不适用的情形。再用一条没有负责人或日期的纪要检查输出是否忠实。

工作站已为 Antigravity 配置个人和公共搜索目录，OMP 支持顶层技能目录软链，详见[部署记录](workstation-config-separation-20261217.md#5-已知限制)。不同客户端对项目目录和可选字段的支持有差异。若没有自动发现，可直接要求 Agent 读取指定路径的 `SKILL.md` 并应用，或按客户端支持的路径安装。显式读取成功只验证内容可用。

## 2026-12-29 公共版移除与权限

公共 `skill-creator` 与 Codex 内置版本重名，且公共版的触发评估依赖 OpenCode。已将整个公共目录移入维护者回收站，保留 Codex 内置版本。其他客户端失去原公共入口和配套评估脚本。本文位于技能扫描目录之外，不新增常驻指令。

维护者 dell 在公共仓库操作，使用管理员权限执行以下两步。无需重启系统服务，已有会话可能保留旧的技能列表。

```bash
sudo ws-config-sync sync --dry-run
sudo ws-config-sync sync
```

预览和执行都只涉及六个账号的失效链接。同步后用各账号验证该链接已消失、其余 13 个公共入口均可读。未逐客户端实测自动触发。

## 安全与合规

公共目录属主为 `dell:dell`，目录权限为 `0755`，普通说明文件为 `0644`。公共指令会影响六个账号，仅放置可公开的工作流。凭据、个人数据和受限材料留在各自授权范围。同步前核对预览中的其他变更。创建个人 Skill 无需 sudo。

## 回滚

完整目录备份位于维护者的 `~/.local/share/Trash/files/workstation-skill-creator-20261229-231635`，也可从移除前的 Git 提交恢复。由 dell 在确认目标路径空闲后执行下列命令，恢复会重新向六个账号提供同名技能。

```bash
(
  set -eu
  cd /opt/workstation-config
  test ! -e skills/skill-creator && test ! -L skills/skill-creator || exit 1
  git restore --source=da3941d77f0056e143223c63f1f1c36dc3b657df --worktree -- skills/skill-creator
  sudo ws-config-sync sync --dry-run
)
```

核对预览后运行 `sudo ws-config-sync sync`，并在公共仓库提交恢复的目录。
