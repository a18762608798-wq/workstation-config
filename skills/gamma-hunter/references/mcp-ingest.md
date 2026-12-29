# Gamma MCP 原生入库约定

只调用当前会话实际发现的 Gamma MCP 工具；下列为未加连接前缀的工具名。后端支持不等于会话已加载；缺失时先发现，必要时报告需要刷新连接。读取连接不授予写入，`/mcp-write` 的授权工作区才可写。不要自行修改 MCP 配置或复制令牌。

## 多工作区

- 先 `list_workspaces()`，仅返回此连接明确授权且仍可访问的工作区，含 `id`、`name`、`role`、`can_write`。
- 其余工具均支持顶层 `workspace_id`。本 skill 每次都显式传用户选定的目标 ID；一个连接授权多个工作区时，缺少它会被拒绝，不存在跨请求保存的“当前工作区”。本文下方的简写调用也要带上这个参数。
- `read_gamma_link` 可从 URL 中的 `ws` 或共享令牌前缀确定已授权目标；与显式 `workspace_id` 冲突时拒绝。不能通过 URL、Page ID 或公开共享设置增加授权范围。
- 后续工具的 `structuredContent.workspace_id` 和返回的绝对链接应与目标一致。不同工作区的数据分别检索、判重和入库；不能拿另一工作区的 `stored_doc_id` 直接复用文件。
- 老授权仍仅覆盖原工作区；用户需在新授权页勾选多个工作区一次，不能自行扩权。之后切换调用目标无需重新登录。

## 读、判重与属性

- `list_pages`：支持 `folder`、`title_contains`、`parent`、`label`、`limit`、`after`。不是全文语义检索。
- `search_library(query, limit)`：字面关键词检索。只搜 DOI/ISBN 可能漏报，结合标题查询。
- `read_page(page_id)`：正文、笔记和属性摘要；`structuredContent.metadata` 返回原生 `meta`、`bibtex`、`cite_key`。无元数据时 `meta={}`。`cite(page_ids=[...])` 最多 50 个 Page，返回原生引用。
- `update_page_metadata(page_id, meta, expected_meta?, cite_key?)`：增量修改原生 `properties.meta`，保留省略字段与其他属性，重建 BibTeX，清除旧缓存引用；不联网检索元数据、不重命名 Page。`expected_meta` 必须是最近 `read_page` 返回的完整 `metadata.meta`；并发变更拒绝后重读。
- `meta` 仅允许 `title`、`authors`（字符串数组）、`year`（字符串）、`venue`、`volume`、`pages`、`doi`、`arxiv_id`、`publisher`、`isbn`、`kind`。空字符串/空数组清相应字段；不要发送不打算清除的空字段。`cite_key` 省略保留原 pin，空字符串取消 pin。空 `meta={}` 不是“清空全部”。
- `kind`：`journalArticle`、`conferencePaper`、`preprint`、`bookSection`、`book`、`thesis`、`report`、`presentation`、`document`。无独立 edition 字段。MCP 实际修改会标记 `source=mcp, unverified=true`，不能传 `user_verified` 冒充人工确认。

```json
{"workspace_id":"<目标工作区ID>","page_id":"<page_id>","expected_meta":{"title":"..."},"meta":{"doi":"10.xxxx/..."}}
```

## PDF 与网页来源

- `save_paper(source, title?, folder?)`：原生 DOI/arXiv/HTTP(S) URL 导入，服务器取可达 PDF，保存失败时可能仅有网页条目。返回 `page_id`、`existed`、`pdf`，必须保留 `false` 的含义。此 MCP 调用不会异步查元数据，随后显式写入原生属性。
- 它按附件 DOI/arXiv/URL 去重，纯网页条目按来源 URL 去重；人工创建的无附件元数据 Page 不保证被自动识别，先做标题/标识符判重。新旧版本和来源改变也要核对。
- `import_pdf_page(title, filename, pdf_base64或pdf_path或stored_doc_id, page_id?或parent_page_id?)`：上传上限以当前工具说明为准。仅在服务端已配置只读导入目录且有权限时，才能将该目录内的文件以相对路径传给 `pdf_path`。不假定宿主机路径。若当前工具支持 `stored_doc_id`，仅可复用同一工作区已存在的文件。`filename` 只是显示名称，不是文件路径。
- `page_id`：补附件到现有无 PDF 的 Page；已有不同 PDF 时拒绝，不替换。相同 PDF 重试复用原 Page。`title` 仍必填，但不会更改目标已有标题。`parent_page_id`：创建 PDF 子页，与 `page_id` 互斥。
- 新 PDF Page 按标题、父页、文件身份去重；这不能代替 DOI/ISBN 判重。嵌入批注转换为原生 Gamma 块，原 PDF 批注保留。`inspect_pdf_pages(page_ids=[...])` 检查哈希、字节数、页数及文件是否真正在服务器。
- 超过当前工具单次上传上限的公开 PDF，优先 `save_paper` 从真实来源 URL 导入再验证。仅有本地/校园浏览器下载的大 PDF 且工作区尚无该文件时，若当前 MCP 没有合适的上传方式，报告具体能力缺口。不能改走网页上传、伪造公网地址、直写上传目录，或把截取的部分当全文。

## 归档、笔记和重试

- `create_page(title, folders=[已有目录ID])` 创建文本 Page；`create_subpage(title, parent_page_id)` 创建文本子页。需要多个既有目录时可在创建阶段明确传入。
- `save_paper(folder=路径或ID)` 会创建缺失目录，并保留原有其他分支的归档；祖先目录可能被更具体的子目录取代。相同已有 PDF 可用它补一处归档。
- 同一 Page 可归入多个目录，目录归属无主次；复用已有 Page 与 PDF，不因目录增加而复制实体。
- `move_page(page_ids=[...], folder=路径或ID)` 按当前目录上下文归档，保留当前目录之外的归属；路径相对当前目录解析，`folder=""` 归入当前目录，在库根则移出所有目录。需归入多个目录时按工具说明逐目录调用，写后复核目标及应保留的归属。子页继承最外层 Page 的目录。
- `label_page(page_ids=[...], add=[...])` 按名称增量添加标签，可自动建立缺少的标签；省略 `remove` 保留原标签。
- `create_block(parent_id=PageID, content=...)` 只添加必要的来源/用途说明。属性不能用这类笔记替代。不要传本机路径冒充上传。
- 先解析 MCP 的 `structuredContent`，缺失时读文本，不猜 Page ID。每次写入都需确认返回结果；超时先读取实际状态再重试。测试用隔离工作区，不往生产库制造测试文献。

## 经 MCP 入库与补属性

### 论文入库与属性

- 已有且有正确 PDF：返回原 Page；不重复导入、不覆盖人工核实记录。用户要求补全时仅补缺失字段。
- 新论文、服务器可取的公开 DOI/arXiv/URL：用 `save_paper(source, title, folder)`。检查返回的 `pdf`，并用 `read_page` / `inspect_pdf_pages` 核实服务器实际保存的 PDF；`pdf=false` 只代表保存了网页条目。
- 已下载的正确 PDF：用 `import_pdf_page` 传真实字节的 base64，或按上文约定使用 `pdf_path`；若已有无 PDF 的条目，传它的 `page_id`，保留原条目。新 Page 再用 `move_page` 归入目标目录。大文件与现有 PDF 边界见上文“PDF 与网页来源”。
- 所有全文来源失败：用 `save_paper` 保留来源 URL；若已有元数据条目则复用。只有没有可用来源 URL 时才 `create_page` 创建文献 Page。
- 用 `update_page_metadata` 写原生字段：`title`、`authors` 数组、`year` 字符串、`venue`、`volume`、`pages`、`doi`、`arxiv_id`、`kind`（按实际选 `journalArticle`、`conferencePaper`、`preprint` 等）。未知字段不猜，部分更新省略未改字段，传刚读到的 `expected_meta`。
- 结构化信息写进原生“论文元数据”属性，不另建普通笔记替代。可用 `create_block` 补充选文理由、来源链接及版本说明；先检查已有笔记，避免重试重复。
- 新 Page 或本次新补全文的 Page 用 `label_page(add=["agent-crawled","unreviewed"])` 增量标记，不移除原标签，不把自动写入伪装成人工核验。

### 书籍、书章与讲义入库与属性

- 已有完整的同版本书：复用原 Page；不另建重复条目，不覆盖人工确认信息。
- 有公开页面或 PDF URL：`save_paper(source=url, title=书名, folder=目标路径)` 同样适用于书籍（复用通用 URL 导入；不是 ISBN 查询工具，不能把 ISBN 当 DOI 传入）。检查实际 `pdf` 结果，用 `read_page` / `inspect_pdf_pages` 验证导入文件。
- 只有本地 PDF：`import_pdf_page` 上传真实字节，或按上文约定使用 `pdf_path`。已有且无 PDF 的 Page 传 `page_id` 直接补附件；新 Page 用 `move_page` 归档。大文件边界见上文“PDF 与网页来源”，不用 UI 绕过。
- 只有元数据：复用已有 Page，或用来源 URL `save_paper`；没有可用 URL 才用 `create_page`。有多个讲义章节时，可建立作品 Page，再用 `import_pdf_page(parent_page_id=作品Page)` 建 PDF 子页，并在报告中列明。
- `update_page_metadata` 写入核实后的原生字段：`title`、`authors` 数组、`year` 字符串、`publisher`、`isbn`，以及真实存在的 `doi`。正式书选 `kind="book"`，书章选 `bookSection`，非出版讲义通常选 `document`；不要用虚构的 `textbook` 类型。Gamma 当前无独立 edition 字段，版本在 Page 标题和简短来源笔记中注明。
- 每次编辑前 `read_page` 并传 `expected_meta` 防止覆盖并发修改；只补本次核实的字段。
- `label_page` 增量加标签：正式书 `textbook`，讲义 `textbook`、`lecture-notes`；保留原标签。自动写入记录由 MCP 标为未人工核验，不冒充人工确认。
- 超时或响应丢失时先检索核实，确定未写入才重试。
