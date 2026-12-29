---
name: hw-hp-smart-tank
disable-model-invocation: true
description: 在 Linux Mint 或 Ubuntu 上安装、诊断或使用 USB 连接的 HP Smart Tank 750/755 打印和扫描。其他型号、普通 PDF 合并和代码扫描不适用。
---

# HP Smart Tank 750/755

按用户需要选择操作。仅诊断时不安装驱动、不修改默认队列、不打印测试页。

- **安装、队列、连接或图形界面异常**。看[安装与故障定位](references/setup.md)。打印优先选 `lpstat -p -d` 列出的 HPLIP 队列。
- **扫描**。用 `timeout 20 scanimage -L` 读取本机设备名。`ipp-usb` 接管 USB 时，优先 airscan/eSCL。若 hpaio 报 I/O 错误，先验证 airscan。
- **纸张与输出**。平板原稿朝下贴左上角，进稿器原稿朝上。白页先检查进纸源。按[单页或多页扫描](references/scan.md)保存到当前用户独占的新目录，核验页数和顺序后交付。
