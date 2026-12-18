# 科研项目技能源迁入 `/opt/workstation-config/scientific/` 说明（2026-12-18）

## 1. 改动内容与原因

### 背景与问题
此前 14 个科研项目技能（`beads`、`computing`、`paper`）及字体安装脚本 `install-fonts.sh` 存放在 `/home/dell/.agents/scientific/`。由于 `/home/dell` 目录权限为 `0750`，工作站其余普通账号（`yijiang`、`xue`、`jinlong`、`wenjing`、`zhenyu`）无法读取该目录、复制项目技能或运行字体脚本，违背「共享工具不得依赖单个账号家目录」的公共约定。

### 本次改动
1. 将 `/home/dell/.agents/scientific/` 完整迁入 `/opt/workstation-config/scientific/`（排除 `__pycache__/` 与 `*.pyc`），统一由 `/opt/workstation-config` 的 Git 仓库管理。
2. 将技能源内 6 个文档/技能文件（`README.md`、`beads/skills/scientific-study/references/workflow.md`、`computing/skills/scientific-figure-style/{SKILL.md,references/figure-style-spec.md}`、`paper/skills/paper-latex-formatting/{SKILL.md,references/venue-templates.md}`）中的 `~/.agents/scientific` / `$HOME/.agents/scientific` 引用更新为 `/opt/workstation-config/scientific`，并移除失效的 `../archive/sdd/` 相对链接。
3. 更新 `/opt/workstation-config/README.md` 与 `/opt/workstation-config/rules/AGENTS.common.md`，明确 `/opt/workstation-config/scientific/` 的定位与使用方式。
4. 将原目录 `/home/dell/.agents/scientific` 移入 `dell` 回收站备份（`/home/dell/.local/share/Trash/files/scientific.20261218-migrated`），不再保留两份并行源码。
5. 同步更新共享项目 `/srv/projects/shared/random_meas/.agents/skills/` 中对应 5 处路径引用。

## 2. 部署位置和生效方式

* **部署路径**：`/opt/workstation-config/scientific/`
  * `beads/skills/`：`scientific-spec`、`scientific-experiment`、`scientific-study`
  * `computing/skills/`：`scientific-project-environment`、`scientific-research-computing`、`scientific-package-development`、`scientific-figure-style`
  * `paper/skills/`：7 个 `paper-*` 技能
  * `install-fonts.sh`：项目字体复制脚本（支持 `plot` / `paper` / `all`）
* **与 `ws-config-sync` 的关系**：
  * `/usr/local/bin/ws-config-sync` 仅扫描 `/opt/workstation-config/{skills,rules,overlays}`，**不会**将 `scientific/` 软链到各用户的全局 `~/.agents/skills/`。
  * 科研项目按需将对应技能目录复制到项目根目录 `.agents/skills/` 中（保留项目级版本锁定与定制）。
  * 更新 `rules/AGENTS.common.md` 后，需执行 `sudo ws-config-sync sync --only rules` 使全机 6 名用户的 `~/.omp/agent/AGENTS.md`（及各客户端软链）生效，无需重启任何服务。

## 3. 权限边界

* 属主：`dell:dell`。
* 权限模式：目录 `0755`，普通文件 `0644`，`install-fonts.sh` 为 `0755`。
* 多用户可见性：本机所有登录用户对 `/opt/workstation-config/scientific/` 具备只读与脚本执行权限，仅管理员 `dell` 可修改，无需放宽 `/home/dell` 家目录权限。
* 凭据边界：目录内仅包含通用技能文档、校验脚本、Formula 模板与开源/授权字体资源，不含任何密钥、Token、私有数据或账号凭据。

## 4. 如何回滚

如遇异常需回滚，可执行以下命令：

```bash
# 1. 从回收站恢复原目录到 /home/dell/.agents/scientific
mv /home/dell/.local/share/Trash/files/scientific.20261218-migrated /home/dell/.agents/scientific

# 2. 在 /opt/workstation-config 中还原迁移提交（将 <COMMIT> 替换为本次提交哈希）
git -C /opt/workstation-config revert <COMMIT>

# 3. 同步还原全机 AGENTS.md 公共规则
sudo ws-config-sync sync --only rules --dry-run
sudo ws-config-sync sync --only rules
```

回滚后仅恢复旧的 `/home/dell/.agents/scientific` 路径及公共规则文本，不影响各项目 `.agents/skills/` 中已复制的本地副本。

## 5. 已知限制

1. **项目副本不自动更新**：已复制到各个科研项目 `.agents/skills/` 下的技能属于项目本地副本，`/opt/workstation-config/scientific/` 后续更新时需按项目 `diff` 并按需合并。
2. **已有历史项目中的旧路径文本**：除本次顺带更新的 `random_meas` 外，其他更早复制了技能的项目副本中仍可能残留 `~/.agents/scientific/install-fonts.sh` 示例文本，后续在对应项目同步技能时一并更新即可。

## 6. 合规与安全风险

1. **多用户只读与管理员写入**：`/opt/workstation-config/scientific/` 对全机用户可读，严禁写入私有研究数据、未公开手稿内容或任何服务凭据；仅 `dell` 具备写权限并通过 Git 留痕。
2. **脚本执行边界**：`install-fonts.sh` 及 `beads/skills/*/scripts/*.py` 均由调用者在自己账号权限下运行，不经由 `root` 或 `ws-config-sync` 自动执行，不存在提权执行风险。
3. **字体授权保留**：`computing/assets/fonts/times-new-roman/README.md` 与 `paper/assets/fonts/noto-serif-cjk/LICENSE` 随源完整保留，`install-fonts.sh` 复制字体时会同步携带原授权文件。
