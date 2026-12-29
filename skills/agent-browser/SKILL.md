---
name: agent-browser
description: 用系统级 agent-browser 进行网页交互、动态渲染、截图、浏览器测试，以及本机网站登录、复用持久会话或按用户要求保存和更新凭据时使用。静态资料检索无需加载。
allowed-tools: Bash(agent-browser:*), Bash(npx agent-browser:*)
---

# agent-browser 操作与登录规范

按当前会话的工具约定选择浏览器。使用本机托管的系统级 `agent-browser`，无需另行全局安装。操作限于用户授权的目标和范围。

## 1. 页面交互与工作流

执行浏览器操作前先取与已安装版本匹配的工作流，常规任务只读第一项：

```bash
agent-browser skills get core
agent-browser skills get core --full
agent-browser skills list
```

需要完整参数和模板时加 `--full`。特殊任务先用 `skills list` 核实名称，再按需运行 `agent-browser skills get <name>`（如 `electron`、`dogfood`、`slack`）。查找专用连接器和核实发送授权仍按当前会话规则处理。

使用 Dashboard 时保持在现有面板地址（默认端口 4848），通过面板代理查看会话和状态，无需另外暴露会话端口。

## 2. 网站登录、会话复用与凭据红线

涉及登录、复用持久 Cookie/Storage 或按用户要求保存/更新网站账密时，先读[网页登录与凭据安全规范](references/auth.md)：

- 所有网站账密与会话统一由系统级 `agent-browser` 托管，**禁止**另存进 `.env`、`state.json` 或脚本源码。
- **禁止**读取、打印或复制 `~/.agent-browser/.encryption-key` 与 `~/.agent-browser/auth/*.json` 原文。
- 仅复用当前用户对应站点的会话；登录本身不代表同意保存新凭据；遇验证码或二次认证交由用户处理，不绕过。
