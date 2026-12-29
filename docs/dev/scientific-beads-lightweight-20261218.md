# Beads 科研工作流精简（2026-12-18）

## 改动及原因

[操作说明](../../scientific/beads/README.md)记录日常入口，[验证记录](../../scientific/beads/VALIDATION.md)记录隔离测试。新规范用 schema 2 三节和稳定 DEF、VAL 编号。原生 lint 检查 Objective 与 Validation，check_spec.py 分版本检查所有必备标题和覆盖。旧格式和已绑定的 Dolt 快照保留。

scientific-experiment 用 task 组织独立交付，支持自然名称与大纲别名。figure-draft 复用已验收的输入，正式采用才发布。explore 和 conclude 记录选型及结论，探索目录和草稿隔离于正式证据。scientific-study 与 scientific-figure-style 同步入口约定。复杂实验仍可用原 Formula。

## 部署与生效

源目录为 /opt/workstation-config/scientific/。从 beads/skills/ 复制三个工作流技能，并同步 computing/skills/scientific-figure-style/SKILL.md 到 /srv/projects/shared 下 random_meas 和 variational_qc 的 .agents/skills/。同步项目 AGENTS.md、docs/README.md 和草稿忽略规则。通过 bd 合并 types.custom 的 explore 类型，更新 lint.sections.spec。无需安装服务、重启、全局软链或 ws-config-sync。后续会话重新加载技能，脚本直接生效。新增项目见上方操作说明。

## 权限及合规风险

公共源归 dell 维护，目录 0755，普通文件 0644。已有项目文件原位更新，保持各自属主与 research 组权限，新增测试文件 0660。项目配置仅经 bd 管理。无新增凭据、对外传输、网络监听或权限扩张。原有共享库和研究组可见性沿用工作站约定。项目成员能读取探索结果，草稿忽略规则只控制 Git 收录，禁止在这些位置保存凭据或未经授权的数据。操作记录与测试均不包含数据库凭据。

## 已知限制

原生 lint 无法表达多套章节，单独调用它无法证明结构完整。旧证据缺件或未列哈希等限制继续由 audit 报告。脚本检查登记路径，稿件中的直接引用、科学正确性和图义需另核。草稿入口只准备目录及输入清单，调用绘图脚本时需显式指定输出位置。多个 bd 调用不构成联合事务。工作键重试前先核对已写入的部分。

## 回滚

升级前的源文件来自 727af0f，两个项目的文件和配置值备份在 /var/tmp/beads-slim.GdHwuB0C/（dell，0700，临时保留）。以下命令供 dell 在确认无后续并发修改、无新版规范、自然名称产品、别名或探索记录时执行。若有新记录，需保留新版读取能力并先制定兼容方案，不回退数据库历史。回滚影响上述两个项目及后续复制的公共模板，不影响已发布产物。

```bash
set -eu -o pipefail
bk=/var/tmp/beads-slim.GdHwuB0C
trash=$(mktemp -d "$HOME/.local/share/Trash/files/beads-rollback.XXXXXXXX")
test -r "$bk/source.tar"
extra=scientific-experiment/evals/test_lightweight.py
cd /opt/workstation-config
tar -xf "$bk/source.tar"
mv "scientific/beads/skills/$extra" "$trash/source-test.py"
mv docs/dev/scientific-beads-lightweight-20261218.md "$trash/"
for name in random_meas variational_qc; do
  cd "/srv/projects/shared/$name"
  tar -tf "$bk/$name.tar" | while IFS= read -r file; do
    case "$file" in */|*/__pycache__/*) continue ;; esac
    tar -xOf "$bk/$name.tar" "$file" > "$file"
  done
  mv ".agents/skills/$extra" "$trash/$name-test.py"
  bd -C "$PWD" config set lint.sections.spec 'Scientific Description,Specification Contract,Objective,Computation Definition,Outputs,Boundary,Validation'
  bd -C "$PWD" config set types.custom spec,product
  python3 .agents/skills/scientific-experiment/scripts/experiment.py --project . map --json
done
```
