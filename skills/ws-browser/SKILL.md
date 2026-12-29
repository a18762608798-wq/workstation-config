---
name: ws-browser
description: 用系统级 agent-browser 进行网页交互、动态渲染、截图或浏览器测试。静态资料检索无需加载。涉及登录和会话复用时同时遵循 ws-web-auth。
allowed-tools: Bash(agent-browser:*), Bash(npx agent-browser:*)
hidden: true
---

# 浏览器操作

按当前会话的工具约定选择浏览器。使用本机托管的 `agent-browser`，无需另行全局安装。登录、复用会话或管理凭据前先读[登录规范](../ws-web-auth/SKILL.md)。操作限于用户授权的目标和范围。

执行浏览器操作前先取与已安装版本匹配的工作流。常规任务只读第一项。

```bash
agent-browser skills get core
agent-browser skills get core --full
agent-browser skills list
```

需要完整参数和模板时加 `--full`。特殊任务先用 `skills list` 核实名称，再按需运行 `agent-browser skills get <name>`。例如桌面应用用 `electron`，探索性测试用 `dogfood`，Slack 操作用 `slack`。查找专用连接器和核实发送授权仍按当前会话规则处理。

使用 Dashboard 时保持在现有面板地址（默认端口 4848），通过面板代理查看会话和状态，无需另外暴露会话端口。
