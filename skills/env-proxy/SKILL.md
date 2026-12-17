---
name: env-proxy
description: 本机下载任务的网络通道优先级、临时代理配置、测试与关闭。在执行大文件、模型权重、数据集、安装包、Git 大仓库或 apt 安装遇到国内镜像不可达、海外连接超时或需要指定代理通道（7896/7895/7890）时使用此 skill。
---

# 下载通道优先级与临时代理配置

本机已开启 Mihomo TUN（默认主线走流量有限的「樱花」，海外直连命令若不指定代理会默认走 TUN 消耗樱花流量）。执行大文件、模型权重、数据集、安装包、Git 大仓库、`apt`（`apt` / `apt-get`）等下载与安装任务时，严格按下列通道顺序执行：

## 1. 通道优先级

1. **优先直连**：优先使用国内镜像或直连源（如国内 PyPI / npm / apt 镜像、`hf-mirror` 等；本机规则会自动让国内站点走 `DIRECT`，无需加代理）。
2. **直连不可达时用 `7896`（一元机场）**：显式指定 `http://127.0.0.1:7896`。
3. **`7896` 不通或不稳定时改用 `7895`（魔戒）**：显式指定 `http://127.0.0.1:7895`。
4. **实在不行再用樱花**：前三种均不可用时，再走默认 TUN 主线（或 `http://127.0.0.1:7890`）。

## 2. 按工具指定单次代理

优先按命令显式传参，避免污染不相关命令；注意 `sudo` 默认不保留当前用户的代理环境变量：

- **通用 CLI / Python / uv / npm / curl**：
  ```bash
  HTTPS_PROXY=http://127.0.0.1:7896 HTTP_PROXY=http://127.0.0.1:7896 <command>
  ```
- **Git 大仓库**：
  ```bash
  git -c http.proxy=http://127.0.0.1:7896 -c https.proxy=http://127.0.0.1:7896 clone <url>
  ```
- **apt / apt-get**（不可用时把 `7896` 换成 `7895`）：
  ```bash
  sudo apt-get -o Acquire::http::Proxy="http://127.0.0.1:7896" -o Acquire::https::Proxy="http://127.0.0.1:7896" install -y <pkg>
  ```

## 3. 会话级设置、测试与关闭

若同一 shell 需连续执行多条海外请求，可临时导出并在结束后取消（注意保留内网 `no_proxy`）：

```bash
export http_proxy="http://127.0.0.1:7896"
export https_proxy="http://127.0.0.1:7896"
export HTTP_PROXY="$http_proxy"
export HTTPS_PROXY="$https_proxy"
export no_proxy="localhost,127.0.0.1,::1"
export NO_PROXY="$no_proxy"
```

测试出口可用性（失败则切换 `7895`）：

```bash
curl -I --max-time 10 https://www.google.com
```

关闭临时代理变量：

```bash
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY all_proxy ALL_PROXY no_proxy NO_PROXY
```

## 注意事项

- 访问校园订阅文献时，不要只按代理开/关判断出口；Mihomo TUN 会透明接管默认路由和 DNS，先用 `ip route get 1.1.1.1` 检查并用 `curl --interface <校园IP>` 复测（详见 `gamma-paper-hunter/references/campus-access.md`）。
- 本地/内网回环服务（`127.0.0.1`、`localhost`）应始终保持直连，确认 `no_proxy` 覆盖到位。
