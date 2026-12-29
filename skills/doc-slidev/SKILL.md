---
name: doc-slidev
disable-model-invocation: true
description: 仅在用户明确调用 doc-slidev（或 slidev）技能或要求遵循其规范时，用 Slidev 编写、预览或导出演示文稿。普通演示、Markdown 和图表任务不触发。
---

# Slidev 演示文稿

## 确认目标

1. 确认目标入口（通常为 `slides.md`）。有多份演示时核对项目说明和可用的 `slidev-get-info`，避免改错文件。
2. 从目标目录用 `ctx git rev-parse --show-toplevel` 找仓库根，读取沿途适用的 `AGENTS.md`、README 和脚本。非 Git 项目从工作区根开始。
3. 多份演示可能共用工具链。核对 `packageManager`、锁文件、脚本实际选择的入口和发布行为，从所属包运行项目命令。沿用本地 CLI 和现有布局，只有独立项目才另建包。检查产物时避开线上目录。

## 编辑与预览

- 幻灯片以空行包围的 `---` 分隔。首块配置控制整份演示，HTML 注释是讲者备注。按需看[语法](references/core-syntax.md)、[布局](references/core-layouts.md)或[动画](references/core-animations.md)。
- 简体中文在首块顶层设 `lang: zh-CN`，字体栈包含 `Noto Sans CJK SC`，用 `fc-match "Noto Sans CJK SC"` 核实。数学公式、3D 与标注看[本地排版约定](references/local-layout-latex-3d.md)。
- 编辑期间使用实时预览，给出完整可点击地址，后续保存复用同一链接。共享工作区用 [8101 目录](https://dell-precision-7875-tower.taila2e529.ts.net:8101/) 的 `/preview/<deck>/`，必要时在项目根运行 `bash scripts/preview.sh <deck>` 核对。服务已托管。
- 其他项目先复用已知地址。确需启动时按项目要求操作，远程环境绑定回环且不自动打开浏览器。详见[远程预览](references/presenter-remote.md#live-preview-over-ssh)。
- 代码高亮、Monaco、图表、主题、录制、MCP、构建等细节见[功能索引](references/feature-index.md)，只读当前功能对应的参考页。

## 导出与发布

- 仅导出时跳过预览。用户表示已定稿或要求导出时，运行项目导出脚本。中间修改只预览，定稿意图不清时先确认。
- 验证并链接最新的 `exports/<deck>.html`。Windows 交付须能在 Edge 或 Chrome 直接离线打开并交互，按[离线播放检查](references/core-exporting.md#windows-playback-guide)隔离验证。缓存、临时资源和锁留在交付目录外。不要附加 PPTX、压缩包、启动器或重复副本。
- 只有明确要求 PDF 时才给便携导出器加 `--pdf`，检查逐步显示、`pdffonts` 和渲染后的中文标题与正文。详见[中文字体检查](references/core-exporting.md#simplified-chinese-pdf-checks)。
- 独立项目缺少导出器时参考[单文件模板与字体嵌入](references/core-exporting.md#standalone-template)。共享导出器留在工作区层。仅按明确要求[发布站点](references/core-hosting.md)。
