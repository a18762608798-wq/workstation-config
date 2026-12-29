---
name: ws-skill-creator
description: 在工作站创建、重构、重命名或规范化 Agent Skill 时使用，补充客户端内置 skill-creator 的工作站目录分层、前缀命名、权限与多用户同步规范。普通编码、能力咨询或仅查找已有技能不触发。
---

# 工作站 Skill 创建与规范补充

若当前客户端提供内置创建工具（如 Codex 的 `skill-creator`），优先用它处理通用编写理念和骨架，并叠加本规范落实工作站分层、命名和同步要求；其他客户端直接按本技能及[目录模板与验证清单](references/structure-and-templates.md)创建。

## 1. 先选作用域与存放位置

防止把一次性工具、项目专用流或维护者规则塞进全局 `skills/`。

| 使用范围 | 工作站存放位置 | 暴露方式 |
| --- | --- | --- |
| 仅当前用户 | `~/.agents/skills/<name>/` | 个人私有，`ws-config-sync` 不触碰 |
| 仅当前项目 | `<project>/.agents/skills/<name>/` | 仅该项目可见，随项目定制 |
| 科研项目套件 | `/opt/workstation-config/scientific/<group>/skills/<name>/` | 不全局软链，按项目复制 |
| 可选/外设/低频技能 | `/opt/workstation-config/optional-skills/<name>/` | 不全局软链，按需读取或个人软链 |
| 维护者专用技能 | `/opt/workstation-config/maintainer-skills/<name>/` | 不全局软链，仅维护者按需个人软链 |
| 全机共享高频技能 | `/opt/workstation-config/skills/<name>/` | 维护者运行 `ws-config-sync` 软链到 6 账号 |

## 2. 前缀命名规范

目录名与 `SKILL.md` 的 `name` 必须完全一致（小写英文、数字与单连字符），按领域加清晰前缀：

- **`ws-`**：工作站全员基础环境、CLI、代理、浏览器与技能规范（如 `ws-ctx`、`ws-proxy`、`ws-browser`、`ws-web-auth`、`ws-skill-creator`）。
- **`t3-` / `gamma-` / `doc-`**：绑定特定公共工具或工作流（如 `t3-delegation`、`gamma-hunter`、`doc-slidev`）。
- **`ops-` / `hw-` / `skill-`**：维护者运维、外设排查、技能元工具（放 `maintainer-skills/` 或 `optional-skills/`）。
- **`scientific-` / `paper-`**：科研项目套件（放 `scientific/`，不全局裸露）。

**准入红线**：单机外设排查、低频一次性批处理或仅管理员使用的规则不得放入全局 `skills/`；个人凭据、密钥、私有路径不得写入 `/opt/workstation-config/`。

## 3. 编写、拆分与同步

- 入口 `SKILL.md` 保持精简（通常 ≤ 80 行），只在 `description` 写明触发条件与负触发；长说明、脚本、模板与客户端配置按需放入 `references/`、`scripts/`、`assets/`、`agents/`，完整目录树与示例见[目录模板与验证清单](references/structure-and-templates.md)。
- 公共与可选目录权限统一目录 `0755`、普通文件 `0644`、可执行脚本 `0755`。
- 增删或重命名全局 `skills/` 后，先全机核对跨 skill 链接、脚本路径、`AGENTS.common.md` 及项目文档引用，再由 `dell` 运行 `sudo ws-config-sync sync --dry-run` 预览并执行 `sudo ws-config-sync sync`。
