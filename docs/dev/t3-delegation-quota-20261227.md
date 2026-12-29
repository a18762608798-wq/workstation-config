# T3 子任务派发前检查会员额度

## 改动与部署

2026-12-27，工作站的 `t3-delegation` 原先按模型在线状态推定额度，两个会员同时耗尽时会先创建两个失败任务。公共技能 `/opt/workstation-config/skills/t3-delegation/SKILL.md` 现要求每批自动选模前运行同目录下的 `quota.mjs`。现有公共软链使六个账号下次读取技能时生效，无需重启或重新同步。

在当前账号的 T3 环境运行

```bash
/usr/local/bin/bun --no-env-file --cwd=/opt/workstation-config/skills/t3-delegation quota.mjs
```

脚本经本机 T3 的 `server.getConfig` 读取内存快照。Antigravity 由 T3 在实例对应环境中调用 `agy usage --json` 采集，原生 Codex 使用 App Server 的 `account/rateLimits/read`。脚本只取 Gemini 的 5 小时和周窗口、Codex 的 primary 和 secondary。它输出剩余百分比、耗尽时的 UTC 重置时间和首选实例。若两个窗口均耗尽，取较晚的重置时间。

## 权限与合规风险

公共文件由 dell 维护，权限 0644。脚本使用系统 Bun 和 T3，按调用者的 `T3CODE_HOME` 或默认的 `~/.t3` 定位服务，要求回环地址和同一 UID 的服务进程。仅使用当前账号的 `orchestration:read` 临时会话，会话最长 30 秒，结束时主动撤销。该权限可读取编排信息，响应中的其余配置和临时令牌仅在内存中处理。脚本无需 sudo，未新增监听端口、外部余额请求或凭据文件。

查询失败保留会员优先级。仅在会员额度明确耗尽或目标不可用时按既有授权顺序转至可能计费的 AgnxAI。用户指定模型、渠道及预算的限制优先。

## 验证与限制

在 dell 账号下实测读取约 0.54 秒，与原生 Codex 的 5 小时重置时间一致。模拟覆盖两家同时耗尽、单家耗尽、周窗口、无权限、过期、跨模型隔离等 16 项。其余账号的实时额度取决于各自的登录和用量访问设置。

T3 的健康检查通常每 5 分钟更新一次。脚本接受 10 分钟内的快照，允许错过一轮更新。仅当相关窗口已用 100% 且重置时间在未来时提前跳过。过期、缺失、未授权或协议不兼容返回 `unknown`。快照可能滞后，模型单独限额、并发消耗仍可能导致实际派发失败。技能按对话记住实际失败给出的重置时间。已加载旧技能的对话需重新读取。

## 回滚

由 dell 执行。备份只含修改前的公共技能文本。若之后又修改过技能，先合并后续变更。回滚后所有使用该技能的账号恢复按原顺序尝试。

```bash
set -eu
cd /opt/workstation-config/skills/t3-delegation
install -m 0644 "$HOME/.local/state/t3-delegation/20261227-quota/SKILL.md" SKILL.md
mkdir -p "$HOME/.local/share/Trash/files"
saved=$(mktemp -d "$HOME/.local/share/Trash/files/t3-delegation-quota.XXXXXXXX")
mv quota.mjs "$saved/"
```
