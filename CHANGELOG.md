# Changelog

本文件按日期倒序记录 `/opt/workstation-config/` 的全机公共配置变更（覆盖 `dell`、`yijiang`、`xue`、`jinlong`、`wenjing`、`zhenyu`）。架构设计决策见 [docs/adr/](docs/adr/)，当前状态与通用回滚方法见 [RUNBOOK.md](RUNBOOK.md)。

## 2026-12-31

### 工作站科研项目优先使用有收益的 GPU
- 项目入口可根据本机经验、任务规模和精度优先选择 GPU，收益难以判断时再做代表性端到端对比。共享库默认使用 CPU。
- 更新科研总览和两项计算技能，三个共享项目的现有副本已同步，模板和副本均通过格式校验。
- 回滚时恢复本次变更前的科研总览和两项技能，并同步对应项目副本。

### 科研项目与共享库分开选择计算设备
- Julia 共享库省略设备或显式选择 `:auto` 时均使用 CPU，保留显式 GPU 接口。实测有加速时由科研项目入口检测 CUDA 并指定 GPU。
- 三项计算技能模板和三个共享项目已有的八份技能副本通过格式校验。更新不涉及账号配置和全局软链。
- 回滚时恢复本次提交前的计算技能和科研说明，并将对应文件复制回项目。

### T3 普通并行子任务统一使用首选模型
- 公共 `t3-delegation` 技能取消按并发量分流，重试次数按单个子任务计算。跨模型对比和独立审核可另选会员模型。
- 技能格式校验通过，五组模拟额度验证了候选顺序。已核对 `dell` 的技能软链和公共路径权限。
- 如需回滚，恢复该技能中允许会员 Sol 分担并发的原规则，并同步还原运维手册对应条目。

### 科研项目技能套件（`scientific/`）全面规范化整改与共享项目同步
- **改动**：按 `skill-guide` 规范统一整改 `/opt/workstation-config/scientific/` 下 3 组 14 个技能：清理 `scientific-experiment/scripts/__pycache__` 并统一目录 `0755`（移除 `paper/skills/` 既有 setgid 位）、普通文件 `0644`、可执行脚本 `0755`；6 个超长 `SKILL.md` 无损下沉至 `references/` 并全部收口至 18–77 行（≤ 80 行）；补齐 `paper-figure-layout` / `paper-revision` 孤立参考引导与 `paper-latex-formatting` / `paper-gamma-hunter` / `scientific-project-environment` 的负触发边界；清理 `paper-figure-layout` 残留 frontmatter 字段，统一 `commsphys-writing-style.md` 跨技能相对路径，将 `paper-latex-formatting/templates/` 迁至 `assets/templates/`，将 `computing` 两份根级 `evals.json` 统一迁至 `evals/evals.json`。
- **演进原则与 GPU 调度更新**：在 `scientific/README.md`、`computing`（`scientific-package-development`、`scientific-research-computing`、`scientific-project-environment`）及 `beads`（`scientific-experiment`、`scientific-spec`、`scientific-study`）中明确「当前版本与先进架构优先」，功能演进、重构与依赖库升级直接采用最新库版本与干净新设计，移除旧的“向后兼容契约 / deprecation wrapper”要求，不必兼容旧版库、旧脚本或 Beads 历史记录（历史记录仅作只读溯源）；同时在 `computing` 三个技能中新增「CUDA 弱检测 + 正收益任务 GPU 优先（默认 `device=:auto`，无 GPU 或无正收益小任务平滑回退 CPU，保留显式 `:cpu`/`:gpu` 开关）」规范，避免出于通用性默认锁死 CPU。
- **同步与验证**：14 个源技能全量格式、链接/锚点、权限与脚本语法审计零问题；在 `project-lock` 租约保护下同步至 `/srv/projects/shared/` 全部 4 个科研项目（`master-yijiang` 7 个、`Pak-script` 10 个、`random_meas` 14 个、`variational_qc` 14 个），`diff -rq` 校验零差异且可执行位完整。
- **回滚**：源目录可按 `/opt/workstation-config` Git 历史回退；清理的旧目录、脚本与缓存均经 `mv` 备份至 `~dell/.local/share/Trash/files/`（`workstation-config-cleanup-*` / `shared-skills-sync-*`），共享项目同步改动由系统自动提交管理。

## 2026-12-30

### 退役 OMP 并迁移个人规则
- 六个账号的个人规则和生成文件改存于 `~/.agents/`，三个客户端沿用各自的入口。详见 [ADR-0003](docs/adr/0003-user-rules.md)。
- 移除 OMP 安装、浏览器桥接、公共配置及 T3 提供方，Gamma 授权入口独立运行。保留本机嵌入服务使用的 KaLM。
- 已核对 18 条规则链接、个人规则、T3 其他设置和备份权限。普通账号可自行刷新，六账号同步预览无待处理变更。
- 系统和个人数据分别进入对应账号回收站，恢复步骤见 [RUNBOOK.md](RUNBOOK.md)。

### 下载代理降级链移除魔戒（`7895`）
- **改动**：更新 `rules/AGENTS.common.md` 与 `skills/mihomo-proxy/SKILL.md`，将大文件/安装包下载降级顺序调整为「直连国内源 → `7896`（一元机场）→ 默认 TUN / `7890`（樱花）」；魔戒（`7895`，不限时）保留作应急备用，不再纳入常规自动下载降级链路。
- **同步与验证**：经 `sudo ws-config-sync sync` 同步全机 6 账号 `AGENTS.md`（公共 skill 通过软链实时生效）。

### 运维文档三层结构重构
- **改动**：停用按日期散落的 `docs/dev/` 变更文件（已 `mv` 移入 `dell` 回收站备份，完整历史仍保留在 Git 中）；建立活文档 [RUNBOOK.md](RUNBOOK.md)、单文件 [CHANGELOG.md](CHANGELOG.md) 及两篇核心架构决策 [docs/adr/0001-shared-config-and-overlays.md](docs/adr/0001-shared-config-and-overlays.md)、[docs/adr/0002-skills-layering-and-naming.md](docs/adr/0002-skills-layering-and-naming.md)。
- **同步与验证**：更新 `README.md` 与 `skills/skill-guide/references/structure-and-templates.md` 索引；配套更新维护者私有技能 `ops-app-docs` 与 `AGENTS.local.md`。

### Skills 分层重构、工具化命名与精简（commits `2f3f25c` / `8fdc3a0` / `4c402d9`）
- **改动**：公共 `skills/` 从 13 个精简收口至 7 个高频工具/领域技能（`agent-browser`、`ctx`、`gamma-hunter`、`mihomo-proxy`、`skill-guide`、`slidev`、`t3-delegation`）；合并 `gamma-paper-hunter` + `gamma-book-hunter` → `gamma-hunter`、`agent-browser` + `workstation-web-auth` → `agent-browser`；停用低频技能；将仅维护者使用的 `ops-app-docs` 迁至 `dell` 私有目录 `~/.agents/skills/ops-app-docs/`。详见 [ADR-0002](docs/adr/0002-skills-layering-and-naming.md)。
- **同步与回滚**：执行 `sudo ws-config-sync sync` 并确认 6 账号软链一致；已停用旧目录均通过 `mv` 备份至回收站，可按 Git 提交回退后重新 `ws-config-sync sync`。

## 2026-12-27

### T3 子任务派发前接入会员额度预检
- **改动**：在公共技能 `skills/t3-delegation/SKILL.md` 中要求自动选模派发前运行同目录 `quota.mjs`，实时检查会员窗口额度与重置时间，避免额度耗尽时先创建失败任务。
- **生效与回滚**：通过公共软链即时生效，无需重启服务；回滚直接 `git checkout` 对应文件即可。

### 原生 Codex 与 T3 Code 恢复 GPT-6.2 Sol
- **改动**：全机 6 账号在原生 Codex 与 T3 Code 公共配置中恢复 `GPT-6.2 Sol` 可见性与默认配置。
- **生效与回滚**：经 `sudo ws-config-sync sync --only configs` 同步生效；可从各用户 `Trash/files/ws-config-sync-*` 备份恢复。

## 2026-12-23

### 停用 T3 独立 Claude 实例并恢复 Claude Code 默认选模
- **改动**：取代同日 AgnxAI 调整中涉及 Claude Code 与 T3 独立 Claude 实例的部分；停用 T3 独立 Claude 实例并恢复 Claude Code 默认选模，保留 OMP 的 Haiku 及官方 Antigravity / Codex 配置。
- **生效与回滚**：经 `overlays/` 与 `ws-config-sync` 同步至 6 账号；回滚可恢复同日备份或回退 `overlays/` 对应提交。

### AgnxAI 模型清单调整与旧 Antigravity 网关退役
- **改动**：移除 `overlays/t3-settings.json` 中的 `antigravity-agnxai` 实例与旧网关配置，退役两个系统网关入口（已移入回收站）；AgnxAI 仅展示实测可用的 `GPT-6.2 Sol`、`GPT-6.3 Astra` 与 `Claude Haiku 5.5`；同步更新 `overlays/omp-{models,config}.json` 与各账号 `~/.codex/model-catalog-agnxai-sol.json`。
- **注意**：`ws-config-sync` 仅做并集/递归合并，旧实例字段已单独从 6 账号配置文件清理。

## 2026-12-19

### Antigravity 与 T3 Code 默认模型由 Hydrogen 切换至 Helium
- **改动**：在 `overlays/t3-settings.json` 与 `overlays/agy-cli-settings.json` 中隐藏 `gemini-4-hydrogen`，将默认模型与排序切换为 `gemini-helium`。
- **生效与回滚**：经 `sudo ws-config-sync sync --only configs` 同步 6 账号；回滚直接还原两份 overlay 并重新同步。

## 2026-12-18

### Beads 科研工作流精简
- **改动**：精简 `scientific/beads/` 规范至 schema 2 三节与稳定 `DEF`/`VAL` 编号，`scientific-experiment` 改用 `task` + `explore` / `conclude` 并以草稿目录隔离正式证据；同步更新 `/srv/projects/shared/{random_meas,variational_qc}` 的科研技能副本与 `bd` 配置。
- **兼容性**：保留旧格式与已绑定 Dolt 快照兼容，无需重启服务。

### 科研项目技能源迁入 `/opt/workstation-config/scientific/`（commit `727af0f`）
- **改动**：将 14 个科研项目技能（`beads`、`computing`、`paper`）与字体脚本从受限的 `/home/dell/.agents/scientific/` 迁入全员可读的 `/opt/workstation-config/scientific/`，更新全部内部路径引用与 `AGENTS.common.md`，原目录移入 `dell` 回收站备份。详见 [ADR-0001](docs/adr/0001-shared-config-and-overlays.md)。

## 2026-12-17

### 多软件公共配置合并引擎（`overlays/`）（commit `f9a0f00`）
- **改动**：新增 9 份声明式配置清单（覆盖 T3 Code、Codex、Claude Code、OMP、Gemini CLI、Antigravity CLI），扩展 `/usr/local/bin/ws-config-sync` 支持 `--only configs` 字段级合并与自动回收站备份，保留个人凭据与偏好。详见 [ADR-0001](docs/adr/0001-shared-config-and-overlays.md)。

### 工作站公共 Agent 配置分离部署（commit `9fbb0fb`）
- **改动**：建立 `/opt/workstation-config/` 仓库与 `/usr/local/bin/ws-config-sync`；拆分 `rules/AGENTS.common.md`（公共）与 `~/.omp/agent/AGENTS.local.md`（个人）；将 6 账号公共 Skills 改为指向 `/opt/workstation-config/skills/` 的符号链接，统一 `~/.gemini/config/skills.json` 消除 `/home/dell` 硬编码。详见 [ADR-0001](docs/adr/0001-shared-config-and-overlays.md)。
