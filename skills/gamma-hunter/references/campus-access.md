# 海南大学校园访问、CARSI、WebVPN 与 APS 订阅下载

先判断请求是否真的从校园出口发出，再判断学校或出版社有没有授权。代理或 Mihomo TUN 开启时，默认路由和 DNS 可能都指向 `198.18.x`；出版商返回付费页、登录页或只给元数据，不能直接解释为“学校无权限”。

只有需要登录时才按[登录规范](../../agent-browser/references/auth.md)使用系统级 `agent-browser` 和当前账号的托管会话，不要把凭据写入 shell 启动文件、命令行或报告。

## 1. 判断当前出口

```bash
compgen -e | grep -iE '^(http|https|all|no)_proxy$' || true
ip route get 1.1.1.1
resolvectl status
ip -4 -brief addr show
```

本机 2026-11-10 实测：无线接口 `wlxfc221c1000c2` 有校园 IPv4 `10.17.149.255/21`，校园 DNS 为 `210.37.40.4/5`；默认请求可能经 `Mihomo` 和 `198.18.x`。网卡名与地址会随网络或 DHCP 变化，不硬编码，按上一步重新读取。

发现默认路由是 Mihomo 时，用校园源地址测试到校园 DNS 的连通性；不要直接按域名访问出版商，因为 DNS 可能仍返回 `198.18.x`：

```bash
CAMPUS_IP=$(ip -4 -brief addr show <校园网卡> | awk '{print $3}' | cut -d/ -f1)
ip route get 1.1.1.1 from "$CAMPUS_IP"
curl --noproxy '*' --interface "$CAMPUS_IP" -sSIL --max-time 10 'http://210.37.40.4/'
```

返回校园服务器响应（例如 404）即可确认源地址路由可用；超时则报告网络路径未验证，不猜订阅状态。访问出版商仍需下一步的真实地址和 `--resolve`。

## 2. 解析真实地址与校园直连验证

Mihomo 可能劫持 DNS，查询校园 DNS 也会得到 `198.18.x` 假地址。使用代理侧 DoH 取真实 A 记录，再把地址传给校园直连的 `--resolve`：

```bash
SPRINGER_IP=$(curl -sS --max-time 20 -H 'accept: application/dns-json' \
  'https://cloudflare-dns.com/dns-query?name=link.springer.com&type=A' \
  | jq -r '.Answer[] | select(.type==1) | .data' | head -1)
IDP_IP=$(curl -sS --max-time 20 -H 'accept: application/dns-json' \
  'https://cloudflare-dns.com/dns-query?name=idp.springer.com&type=A' \
  | jq -r '.Answer[] | select(.type==1) | .data' | head -1)
```

不要用 `198.18.x` 地址做校园直连。下例只检查无登录态的校园访问（`work` 为本次任务独占临时目录）：

```bash
work=$(mktemp -d) || exit 1
curl --noproxy '*' --interface "$CAMPUS_IP" \
  --resolve link.springer.com:443:"$SPRINGER_IP" \
  --resolve idp.springer.com:443:"$IDP_IP" \
  -sSL --max-time 30 -A 'Mozilla/5.0' \
  -o "$work/article.html" \
  'https://link.springer.com/article/<DOI>'

grep -oiE 'Download PDF|Open Access|Access this article|Buy article' "$work/article.html" | sort -u | ctx filter
```

页面确认可访问后，再下载 PDF 并用 `file`、`pdfinfo` 和正文前 3 页核对标题、作者、DOI/ISBN：

```bash
curl --noproxy '*' --interface "$CAMPUS_IP" \
  --resolve link.springer.com:443:"$SPRINGER_IP" \
  -sSL --max-time 60 -A 'Mozilla/5.0' \
  -o "$work/article.pdf" \
  'https://link.springer.com/content/pdf/<DOI>.pdf'

file "$work/article.pdf"
pdfinfo "$work/article.pdf"
```

只有页面明确出现机构访问横幅、可用 `Download PDF`/`Read Online` 或明确标为 Open Access 时，才记录为合法全文来源。`GET ACCESS`、登录提示或 `You do not have access` 都不能当作成功；需要验证码或购买时停止，不绕过访问控制。

## 3. CARSI / 机构登录

如果页面有 `Login with Institution`，先搜索学校名称。机构列表是出版商服务器返回的真实列表，不凭图书馆通知假定一定存在。若学校不在列表，停止 CARSI，不要反复刷新或猜机构 ID。

## 4. WebVPN（最后手段）

入口：`https://webvpn.hainanu.edu.cn/`

统一认证按[登录规范](../../agent-browser/references/auth.md)进行。登录后通常会进入二次认证页，要求短信或企业微信动态码；必须由用户现场提供，不能自动破解、复用旧码或绕过。验证码有时效，过期后重新发送并再次询问。

WebVPN 只在直连和 CARSI 都不成功时使用，并记录实际原因。不要把“登录成功”当成“已有全文”，最终仍以出版社页面权限、真实 PDF 字节和文件身份为准。

### 2026-11-10 书籍访问实测记录

- 校园无线接口绑定后公网出口为 `202.100.214.101`（海口电信），不是 TUN 的海外节点。
- T&F `An Introduction to the Bootstrap`（DOI `10.1201/9780429246593`）在该出口仍显示 `You do not have access to this content currently`；另一本 CRC 书也相同。
- CARSI 门户有海南大学，且能完成学校 IdP 登录；但 T&F eBooks 跳转最终返回 `ENTITY_ID_NOT_AVAILABLE`，说明 T&F 未登记该 IdP 实体。T&F 机构接口返回 1671 个机构，搜索 `Hainan`/`海南` 均无结果。
- 结论：并非忘了绕 TUN，而是校园直连 IP 未被 T&F 授权且 CARSI 未配置；WebVPN 是仍需二次认证的后备路径。

## 5. 海南大学 APS 订阅下载

使用本 skill 自带的校园订阅下载器，只处理全文下载，不涉及文献库入库。先检查目录存在，读取其中 `README.md`：

`~/.agents/skills/gamma-hunter/licensed-access/`

当前支持 APS DOI（`10.1103`）；目录缺失或环境检查失败时报告，不假装已尝试校园订阅。

```bash
bash ~/.agents/skills/gamma-hunter/licensed-access/gate.sh
node ~/.agents/skills/gamma-hunter/licensed-access/aps_download.mjs --check
node ~/.agents/skills/gamma-hunter/licensed-access/aps_download.mjs '<DOI>' '<本任务临时目录>/article.pdf'
```

- 门禁每会话一次，非 0 则本会话跳过订阅分支。网络地址仅是辅助信号；成功的目标 PDF 与海南大学访问横幅才是订阅证据。
- 后台代理继续运行。下载器只让自己的请求直连；TUN 代理还须确认 APS 实际规则是 DIRECT，不能仅靠清除环境变量推断。
- 串行，每次 APS 下载调用间隔至少 15 秒。脚本优先系统 Chrome，其次当前用户缓存，不共享其他 Linux 用户的浏览器资料。
- 退出码 `0` 成功，`2/5` 仅本篇跳过，`3/4` 本会话余下论文停用订阅。保留原因；普通验证框按当前用户授权最多尝试一次，不反复点击或刷新，不自动解图片/文字验证码。
- 脚本验证前 3 页 DOI/标题，记录字节数。仅 `via=subscription` 可写“海南大学订阅”；`via=oa` 写开放获取，`unverified` 不猜来源性质。
- T3 的长命令按全局规则用 `setsid nohup` 后台执行，落盘日志和退出码，再短轮询；不要让 10 秒的 shell 返回清理下载器。
- 下载成功后，经 Gamma `import_pdf_page` 导入真实字节并补原生属性；超过当前工具上传上限时按[入库约定](mcp-ingest.md#pdf-与网页来源)处理。临时文件用 `mv` 移入唯一命名回收站位置，不用 `rm`。
