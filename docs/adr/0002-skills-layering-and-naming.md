# ADR-0002：Skills 三层作用域、工具化命名与精简准入

- **状态**：已实施（2026-12-30）
- **适用范围**：`/opt/workstation-config/skills/`、`scientific/` 与各用户 `~/.agents/skills/`

## 背景与问题

2026-12-30 前，`/opt/workstation-config/skills/` 扁平堆放了 13 个职责与频次差异极大的技能（含低频一次性脚本、单机外设排查、仅管理员用的运维文档规范），同时存在高度耦合的成对技能（如 `gamma-paper-hunter`/`gamma-book-hunter`、`agent-browser`/`workstation-web-auth`）和笼统的 `ws-` 泛前缀，导致每次会话加载的技能清单过长且触发边界模糊。

## 决策

1. **目录即作用域**：
   - 全局公共高频技能 → `/opt/workstation-config/skills/`（全员 7 个：`agent-browser`、`ctx`、`gamma-hunter`、`mihomo-proxy`、`skill-guide`、`slidev`、`t3-delegation`）。
   - 维护者/个人私有技能 → `~/.agents/skills/`（如 `dell` 私有的 `ops-app-docs`），不被 `ws-config-sync` 同步给其他用户。
   - 项目专用 / 科研套件技能 → `<project>/.agents/skills/` 与 `/opt/workstation-config/scientific/`。
2. **工具化/领域化命名**：以具体工具或明确领域命名（如 `ctx`、`gamma-hunter`、`ops-app-docs`），停用笼统的 `ws-` 前缀。
3. **合并高耦合技能并精简入口**：合并 `gamma-hunter` 与 `agent-browser`；入口 `SKILL.md` 保持精简（通常 ≤ 80 行），在 `description` 中明确触发与负触发边界，长文档下沉至 `references/`。
4. **准入红线**：单机外设排查、低频一次性批处理或仅管理员使用的规范不得进入全局 `skills/`。

## 权衡与回滚边界

- **优点**：大幅降低全员每次对话的技能列表噪声与误触发率，维护者私有规范与普通用户彻底隔离。
- **代价/约束**：增删或重命名全局 skill 后需统一核对跨 skill 链接、文档引用并执行 `sudo ws-config-sync sync`。历史移除目录均经 `mv` 备份至回收站，可随时按 Git 提交回滚。
