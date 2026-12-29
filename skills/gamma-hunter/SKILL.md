---
name: gamma-hunter
description: 用户明确要求为 Gamma 补充或导入论文、教材、专著、书章或讲义时，查缺、核实全文并去重入库。普通文献调研、列参考文献、查 ISBN、推荐书单或只查库内记录不触发。
---

# Gamma 文献猎手

把与任务相关、核实过身份的论文或书籍/讲义加入用户指定的 Gamma 工作区。论文默认最多新增 3 篇（用户指定数量时遵从），书籍与讲义只处理用户点名对象，不主动扩写书单。

## 连接与目标

仅在用户明确要求写入 Gamma 时执行。发现 Gamma MCP，先 `list_workspaces` 选定有写权限的目标，后续每次调用显式传 `workspace_id`。目标有歧义时再问，不能按浏览器当前页面猜测。用 `list_folders`、`list_pages` 核实目录：

- **论文默认目录**：`<研究根>/<主题>/paper/inbox`（若项目配置如 `docs/paper/library.json` 指定了布局，遵从项目约定）。
- **书籍/讲义默认目录**：`<研究根>/<主题>/book`。无研究根时从主题开始。

按[入库约定](references/mcp-ingest.md)核对实际工具和权限。缺少所需能力时报告缺口，不改 MCP 配置，不通过网页、HTTP 或直接操作数据库代写。

## 按类型执行查缺、判重与取全文

- **论文**：按[论文流程](references/paper-workflow.md)盘点查缺、查 arXiv/OpenAlex、按 DOI/arXiv/标题+作者判重并按 OA → 校园订阅 → 低量补充顺序获取全文。
- **教材、专著、书章、讲义**：按[书籍与讲义流程](references/book-workflow.md)核实版本与 ISBN、判重并区分整本/分章/预览。
- **校园直连、CARSI、WebVPN 与 APS 订阅**：无开放全文时按[校园访问与订阅指南](references/campus-access.md)先验证校园出口与访问横幅，再按需走 APS 下载器、CARSI 或 WebVPN。

网页交互按会话规则处理；使用 [agent-browser](../agent-browser/SKILL.md) 时先读指南，登录时再读[登录与凭据安全规范](../agent-browser/references/auth.md)，仅用本账号的独立命名会话。网络确有问题时按 [mihomo-proxy](../mihomo-proxy/SKILL.md) 诊断，保留用户后台代理设置。每个本地 PDF 必须校验真实文件类型并读前 3 页核对身份（扫描件看页图），不把 HTML 验证页当 PDF。

## 写入 Gamma

判重后按[经 MCP 入库与补属性](references/mcp-ingest.md#经-mcp-入库与补属性)执行。已有条目优先复用，保留人工确认内容和原标签。更新原生属性前重读 `read_page` 并传 `expected_meta`。写入超时先核实结果，避免重复创建。

## 核验与报告

最后用 `read_page`、`cite` 核对原生元数据、BibTeX、目录和标签；有 PDF 时核对正文身份及服务器文件状态，不把仅有 URL 当作有 PDF。若误导入错误 PDF，停止向该 Page 填目标元数据并报告具体 Page；清理仅处理本任务明确新建的错误条目，并使用 MCP 回收站删除。

报告目标工作区/目录及新增、已有、补全文、失败数量；逐条给标题/书名、作者、年份、DOI/arXiv 或版本/ISBN、Gamma 返回的绝对链接，以及全文状态（如“有 PDF（来源）/整本/章节/预览/仅条目/待补全文”），并列出未完成的具体原因。
