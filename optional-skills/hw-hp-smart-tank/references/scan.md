# 单页或 ADF 扫描成 PDF

在同一个 Bash 会话中执行。`device` 取自 `scanimage -L` 的 airscan 或 eSCL 名称。用 `scanimage -d "$device" -A` 确认支持的源名和分辨率。文字稿可用 150 dpi，图片可用 300 dpi。每次任务创建新目录，以下两种扫描方式只选一种。

```bash
work=$(mktemp -d "$HOME/scan.XXXXXXXX") || exit 1
```

## 单页

```bash
timeout 60 scanimage -d "$device" --source Flatbed --mode Color \
  --resolution 300 --format=png > "$work/p-1.png" 2> "$work/scan.log"
```

单张进稿器改成 `--source ADF`。命令成功且图像完整后才合成。

## 多页

```bash
timeout 300 scanimage -d "$device" --source ADF --mode Color \
  --resolution 300 --format=png --batch="$work/p-%d.png" 2> "$work/scan.log"
```

固定页数时加 `--batch-count=N`。未指定页数时，纸张用完可能返回非零。核对退出码、日志和实际页数，排除超时、卡纸和损坏页后再合成。不要把中断的任务报告为已完成。

## 合成与交付

按页码数值排序，避免第 10 页排在第 2 页前。示例以 300 dpi 输出，按实际扫描分辨率调整。

```bash
python3 - "$work" <<'PYTHON'
from pathlib import Path
from PIL import Image
import sys

root = Path(sys.argv[1])
paths = sorted(root.glob("p-*.png"), key=lambda p: int(p.stem[2:]))
if not paths or any(p.name != f"p-{i}.png" for i, p in enumerate(paths, 1)):
    raise SystemExit("没有扫描页或页码不连续")
pages = [Image.open(p).convert("RGB") for p in paths]
with (root / "scan.pdf").open("xb") as output:
    pages[0].save(output, "PDF", save_all=True, append_images=pages[1:], resolution=300)
print(root / "scan.pdf", len(pages))
PYTHON
```

核验 PDF 页数、方向和空白页，交付实际路径。另存时避免覆盖已有文件。需要清理中间文件时仅把本次中间文件移到个人回收站的唯一目录，保留交付物。
