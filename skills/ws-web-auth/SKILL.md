---
name: ws-web-auth
description: 本机网站登录、复用持久会话或按用户要求保存和更新凭据时使用。无需登录的页面操作由 ws-browser 指南处理。
---

# 网页登录与浏览器会话规范

本机所有网页自动化登录、会话复用与网站账密存储统一由系统级 `agent-browser` 托管，不再分散保存到 `.env`、独立 `state.json` 或脚本源码中。

页面交互和 CLI 用法见 [ws-browser](../ws-browser/SKILL.md)。仅复用当前用户对应站点的会话，登录本身不代表同意保存新凭据。

## 1. 检查与复用已有凭据 / 会话

1. 先查看是否已有托管的登录凭据（仅返回名称、用户名与 URL，不返回密码）：
   ```bash
   agent-browser auth list
   ```
2. 结合 `--session <name> --restore` 持久化浏览器 Cookie 与 Storage：
   ```bash
   agent-browser --session <name> --restore open <target-url>
   ```
3. 会话失效需要重新登录时，优先使用 Auth Vault 自动填表：
   ```bash
   agent-browser --session <name> --restore auth login <profile-name>
   # 若页面已在登录表单（如前一步处理过弹窗/跳转），加 --no-navigate：
   agent-browser --session <name> --restore auth login <profile-name> --no-navigate
   ```

## 2. 新增或更新网站账密

- 当用户需要保存新网站账密时，若当前尚无凭据，先通过安全凭据输入工具（如 `request_secret`）向用户获取，不进入对话明文与命令行参数。没有安全输入工具时，请用户在本机完成登录或保存，再复用会话。
- 使用 `--password-stdin` 写入 `agent-browser` 加密库（首次保存会自动生成 `~/.agent-browser/.encryption-key` 并以 AES-GCM 加密落盘）：
  ```bash
  printf '%s' "$PASS" | agent-browser auth save <profile-name> \
    --url '<login-url>' \
    --username '<username>' \
    --password-stdin
  ```
- 对控件较多或自定义表单，补充 `--username-selector`、`--password-selector`、`--submit-selector` 以确保精确匹配。
- 完成后可用 `agent-browser auth list` 与 `agent-browser auth show <profile-name>` 核对元信息。

## 3. 安全红线

- **禁止**把网站账密或独立的浏览器 Cookie / Storage 文件另存进 `.env`、`state.json` 或脚本源码。
- **禁止**读取、打印或复制 `~/.agent-browser/.encryption-key` 与 `~/.agent-browser/auth/*.json` 原文。
- 若网站存在图形验证码、短信验证或二次认证，不尝试绕过，交由用户确认或通过独立提示传递验证码。
- 个人身份资料（如姓名、学号、联系方式）不放进 `agent-browser`；网页自动化默认不读取个人资料配置文件。
