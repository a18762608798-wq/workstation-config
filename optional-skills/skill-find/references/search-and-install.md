# 搜索与安装示例

## 检索外部来源

先看 [skills.sh](https://skills.sh/) 是否有合适的项目。按任务加技术栈搜索，必要时换同义词或指定维护者。

```bash
npx skills find react performance
npx skills find pr review
npx skills find changelog --owner <owner>
```

核对源仓库、维护者、近期变更、安装量和实际文件。区分 README 中的安装示例与脚本运行时写死的路径。检查脚本、钩子、网络访问及凭据要求，说明未能核实的部分。给出候选名称、匹配原因、来源链接、兼容性和具体安装命令。

## 安装已选定的单项

```bash
npx skills add <owner/repo> \
  --skill <skill-name> \
  --global \
  --agent codex \
  --copy \
  --yes
```

替换占位符后执行。工作站用 `--global --agent codex --copy` 定位当前用户的 `~/.agents/skills/`。`--yes` 跳过 CLI 交互，只适用于已获授权的安装。先核对当前版本的目标路径，避免覆盖同名目录或软链。安装后核实真实路径、`SKILL.md` 与所需资源，向用户说明目标客户端是否已发现它。
