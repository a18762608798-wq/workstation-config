# 外部技能查找与安装

仅在用户明确要求查找、比较或安装现有外部 Agent 技能时使用。

## 1. 先查本机，再检索外部来源

1. 先检查当前客户端可见技能与 `/opt/workstation-config/scientific/`；用户只问本机能力时到此为止。
2. 需要外部候选时，可查 [skills.sh](https://skills.sh/) 并按任务加技术栈检索：

```bash
npx skills find react performance
npx skills find pr review
npx skills find changelog --owner <owner>
```

3. 热度只作参考，务必核对源仓库、维护者、近期变更、`SKILL.md`、脚本、钩子、网络访问及凭据要求；区分 README 示例与运行时硬编码路径，说明兼容性和风险。仅查找或推荐时给出候选、来源与适用理由，没有合适结果时说明缺口。

## 2. 安装已选定的单项

只在用户明确要求安装时执行，目标为当前用户的 `~/.agents/skills/`，遇同名目录或公共软链先核实、不能覆盖：

```bash
npx skills add <owner/repo> \
  --skill <skill-name> \
  --global \
  --agent codex \
  --copy \
  --yes
```

工作站用 `--global --agent codex --copy` 定位当前用户的 `~/.agents/skills/`。`--yes` 跳过 CLI 交互，只适用于已获授权的安装。若运行依赖其他客户端专属路径、命令或钩子且无法兼容，报告具体冲突并跳过安装。安装后核实真实路径、`SKILL.md` 与所需资源。
