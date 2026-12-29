---
name: t3-delegation
description: 在 T3 Code 中处理可明显并行的复杂任务、用户要求子代理协作或跨 Provider 委派时使用。帮助主 Agent 选择会员渠道，并在额度耗尽或模型不可用时按授权顺序接续子任务。普通单步任务无需加载。
---

# T3 子任务委派

保留用户当前选择的主模型。根据依赖关系和并行收益自主拆分任务，确定由谁执行、并行多少项。主 Agent 整合结果并验收。

## 选择执行模型

用户在当前任务中指定的模型、渠道、预算和限制优先。未指定时，按下表选择可用的子任务目标。两种会员渠道都可用时首选 Helium。需要分担并发时可用会员 Sol。

| 优先级 | 渠道 | `target.providerInstanceId` | `target.model` |
| --- | --- | --- | --- |
| 1 | Google 会员 | `antigravity` | `gemini-helium` |
| 2 | OpenAI Plus 经原生 Codex | `codex` | `gpt-6.2-sol` |
| 3 | AgnxAI API | `codex-agnxai` | `gpt-6.2-sol` |
| 4 | AgnxAI API，确需更强推理时 | `codex-agnxai` | `gpt-6.3-astra` |

先按上表选目标，再按 T3 内置规则选择委派工具。即便主模型使用付费 API，自动选模也从会员渠道开始。每次调用 `delegate_task`（包括首次和重试）都显式填写选中行的 `target.providerInstanceId` 和 `target.model`，省略目标会继承主线程的渠道或模型。

## 派发前查会员额度

自动选模时，每批子任务派发前执行一次下列命令。同批共用结果，可与按 T3 内置规则所需的首次 `orchestrator_capabilities` 查询并行。后者只核对模型目录和委派权限，短名单有省略时先核对完整目录。

```bash
/usr/local/bin/bun --no-env-file --cwd=/opt/workstation-config/skills/t3-delegation quota.mjs
```

- 按 `firstCandidate` 和上表选首个可委派的目标。仅跳过 `exhausted` 的会员，直到 `resetsAt`（UTC）。两家会员都耗尽时直接派给 `codex-agnxai`，始终跳过 AgnxAI 余额查询。禁止发测试任务探余额。
- `unknown`、命令失败或快照过期时保留对应会员的原优先级。仅凭查询失败不得转付费。此命令只适用于当前工作站的当前账号。
- 实际派发返回明确额度错误时，以该错误为准。同一对话内记住该渠道的重置时间，到期前后续批次也跳过；未给重置时间时至少本批跳过。用户指定目标时遵循下方限制。

## 交接与降级

- 子任务只收到任务说明。给出必要背景、工作范围与验收条件，避开重复写入，不传密钥。
- 本机为自动选模的子任务预授权上表顺序。仅在明确额度耗尽、模型或渠道不可用时才顺延。两个会员渠道均不可用后才可转入按量计费的 AgnxAI。告知切换原因和目标，无需逐次确认。
- 用户点名的目标不可用时报告，不自行换用其他目标。普通执行错误、测试失败、审批等待或状态不明均不触发降级。
- 切换前确认原任务已结束或按 T3 指引取消，检查已完成的工作，只通过 `delegate_task` 接续剩余部分。每个候选目标最多尝试一次，候选用尽时说明阻塞原因。
