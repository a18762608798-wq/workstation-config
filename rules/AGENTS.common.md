# 全局工作规则

## 公共规则

### 公共配置与跨用户同步

* 全机公共配置统一存放在 `/opt/workstation-config/`：
  * 公共 Skills：`/opt/workstation-config/skills/`（按 `ws-*` / `t3-*` / `gamma-*` / `doc-*` 前缀组织），各用户 `~/.agents/skills/<name>` 以软链指向对应目录；修改已有公共 skill 实时对全员生效，个人私有 skill 直接放在各自 `~/.agents/skills/` 下互不干扰。
  * 非全局技能源：`/opt/workstation-config/scientific/`（科研项目套件，按项目复制到 `.agents/skills/`）、`/opt/workstation-config/optional-skills/`（外设排查与低频可选技能，按需查阅或个人软链）、`/opt/workstation-config/maintainer-skills/`（维护者专用技能），均不纳入 `ws-config-sync` 全局软链同步。
  * 公共规则：`/opt/workstation-config/rules/AGENTS.common.md`；个人规则放在各自 `~/.omp/agent/AGENTS.local.md`。
  * 软件公共配置清单：`/opt/workstation-config/overlays/`（覆盖 Codex / OMP / Claude / Antigravity / T3 的公共模型、MCP、插件与基线参数，不含任何密钥，按字段合并、保留个人偏好与凭据）。
  * 创建或重构 Skill 时，结合当前客户端内置工具与 `ws-skill-creator` Skill 遵循工作站分层、前缀命名与同步规范。
* 每次修改 `/opt/workstation-config/rules/AGENTS.common.md`、`/opt/workstation-config/overlays/`，或在 `/opt/workstation-config/skills/` 新增、删除公共 skill 后，由 `dell` 先用 `sudo ws-config-sync sync --dry-run` 预览，再执行 `sudo ws-config-sync sync` 同步到 `dell`、`yijiang`、`xue`、`jinlong`、`wenjing`、`zhenyu`；该命令不同步也不覆盖各账号自有的 `AGENTS.local.md`、私有 skill、个人偏好与密钥。
* 普通账号修改自己的 `~/.omp/agent/AGENTS.local.md` 后，可直接无提权执行 `ws-config-sync sync --only rules` 重新生成本人的 `~/.omp/agent/AGENTS.md`。Codex（`~/.codex/AGENTS.md`）、Claude（`~/.claude/CLAUDE.md`）、Antigravity（`~/.gemini/GEMINI.md`）继续软链到各自的 `~/.omp/agent/AGENTS.md`，不另改链接。

### 基础约定

* **语言**：默认使用中文进行分析、说明和回答；代码、命令、变量名、函数名、库名与专业术语可保留英文。
* **T3 Code 协作**：在 T3 Code 中，凡涉及 ≥2 个独立仓库/模块改动、≥2 项互不阻塞的调研/实现/测试/文档子任务，或用户要求子代理协作时，必须先读取 `t3-delegation` Skill，按其中的会员渠道优先级自主拆分子任务并委派（使用 `delegate_task` 时显式填写 `target.providerInstanceId` 与 `target.model`），不要默认全由主线程串行包办，也不要跳过 `t3-delegation` 直接用原生子代理继承主模型。纯串行或单步小任务由主线程直接完成，无需委派。主 Agent 负责统筹分工并验收结果。
* **工具缺失**：项目级工具可用 `pip`、`uv`、`conda`、`julia Pkg`、`npm`、`cargo` 等在项目环境内自行安装，无需等待用户操作。
* **MCP 工具调用**：已加载的直接调用，未暴露的通过工具发现机制查找；不改配置、不杀进程、不绕过 MCP 直读库。
* **共享路径与公共工具**：共享项目、MCP 配置、构建脚本和系统服务不得依赖某个账号的家目录或个人开发区，包括经相对路径、软链接或 PATH 间接引用。公共程序使用管理员维护的稳定入口，项目依赖随项目管理并锁定版本。需要固定工作目录时使用共享挂载路径（如 `/srv/projects/shared/<项目>`），项目内参数优先相对明确的 `cwd` 或脚本位置解析。凭据和个人偏好保留在当前账号。变更后核对实际路径，并用普通账号验证，勿放宽个人目录权限。
* **系统级 Julia 与共享镜像**：全机统一使用系统级 `/usr/local/bin/julia`（`/opt/julia/current`），不再在个人账号下安装私有 `julia` 或 `juliaup`。常规项目计算与包开发使用原生 `julia --project=<项目根>`；如需使用预编译共享镜像消除冷启动延迟，可调用 `/usr/local/bin/julia-img <profile>`（执行 `julia-img list` 查看可用镜像与包清单；论文出图规范仍以对应项目 skill 为准）。
* **文件删除与移动**：删除文件或目录（含临时文件）一律用 `mv` 移入回收站，避免覆盖同名内容，禁止 `rm` 或 `git rm`。非删除用途的仓库内移动、重命名，仅在 Git 元数据可写时优先用 `git mv`。受管 `shared/` 项目使用 `mv`，遵守写入门禁，不修改 `.git`。
* **本机共享项目写入**：`/srv/projects/shared/<项目>` 由系统自动提交。已跟踪文件、可入库的新文件和 `.gitignore` 共用项目写租约。按路径授权的门禁对明确忽略或排除的未跟踪数据、日志和缓存免租约，文件权限仍生效。用 `project-lock check --path <路径>` 核对，改名检查两端。免租约的输出自行防止并发覆盖，重要数据另行备份。
* **下载与代理**：大文件、模型权重、数据集、Git 大仓库或 `apt` 安装优先直连国内源；直连不可达时按 `ws-proxy` skill 执行（`7896` → `7895` → 默认 TUN/`7890`）。
* **网页登录与账密**：统一使用系统级 `agent-browser`（操作见 `ws-browser`，登录流程见 `ws-web-auth` skill）；禁止把网站账密或独立 Cookie/Storage 另存进 `.env`、`state.json` 或脚本源码，禁止读取或输出 `~/.agent-browser/.encryption-key` 与 `~/.agent-browser/auth/*.json` 原文。
* **ctx 使用规范**：`rg/grep/ls/find/tree/cat`、Git 只读查询（diff/status/log/show/reflog，含 -C）及支持的测试、编译必须逐条加 `ctx`，短输出同样适用。允许组合相关命令。普通文本（含源码、配置、日志、文档）用 `ctx read 文件` 或 `ctx outline`，避免内置 Read，修改前核对原文。疑含凭据时仅提取脱敏片段，图片、PDF 等用专用工具。管道仅在阅读末端加 `| ctx filter`。敏感内容、机器解析、持续流及工具不可用或不兼容时用原生命令。预览不足先用 `ctx expand ID --grep 正则 -C 2`、`--file 路径` 或 `--lines 起:止` 补读。源码可用 `ctx read 文件 --symbol 名称 --deps 1` 定位同文件依赖。大搜索没有缓存 ID 时缩小范围，修改前按行核对当前文件。按需查 `ctx help agent` 或 `ws-ctx` skill。
