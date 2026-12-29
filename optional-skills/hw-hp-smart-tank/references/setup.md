# USB 安装与故障定位

适用 Linux Mint 21+/22 或 Ubuntu 22.04+。HPLIP 需 3.21.8 或以上版本及对应插件。按需求选择下列步骤，已有可用设备先诊断。

## 1. 安装（一次）

```bash
sudo apt update && sudo apt install hplip simple-scan sane-airscan ipp-usb python3-pil
# 可选：sudo apt install hplip-gui xsane
hp-plugin
hp-setup
```

说明：`hp-plugin` 必装（该系列 `Driver Plug-in: Yes`）。`hp-setup` 建 HPLIP 队列。

## 2. 诊断

```bash
lsusb | grep -i hp | ctx filter
lpstat -p -d
dpkg -l hplip sane-airscan ipp-usb | ctx filter
ctx read /var/lib/hp/hplip.state   # installed = 1 即插件就绪
timeout 5 ipp-usb status
timeout 10 airscan-discover
timeout 20 scanimage -L
timeout 20 hp-check -r 2>&1 | grep -E "error|MISSING|INCOMPAT" | head | ctx filter
```

以下名称和端口是本机示例，以实际枚举为准。用 `timeout 20 scanimage -d "$device" -A` 核实扫描源。

- `lpstat` 有 `Smart_Tank_750`（`hp:/usb/...`）且空闲即打印就绪。`hp-check` 报 `CUPS INCOMPAT` 在 Mint 上是误报，以 `lpstat` 为准。
- `ipp-usb status` 显示 `Bus 001 Device ... "HP Smart Tank 750 series" status: OK` 即 USB 已被接管。
- `airscan-discover` 应列出 `http://127.0.0.1:60000/eSCL/`。`hpaio:/usb/... -A` 报 `Error during device I/O` 时，若 ipp-usb 已接管且 airscan 正常，改走 airscan/eSCL。

## 3. 打印

用 HPLIP 队列 `Smart_Tank_750`（功能全），不要用 `implicitclass` 免驱队列。

```bash
lpstat -p -d
lp -d Smart_Tank_750 文件.pdf
# 若只要求试印，改用 lp -d Smart_Tank_750 /usr/share/cups/data/testprint
# 仅在明确要求更改默认队列时执行 sudo lpadmin -d Smart_Tank_750
```

## 4. simple-scan 46

该版本首选项没有扫描仪下拉框。先用 `scanimage -L` 核实 airscan 名称，赋给 `device`。若前端误选 hpaio，先保存未完成的扫描并正常关闭旧窗口，指定设备启动。

```bash
simple-scan "$device"
```

启动时给设备枚举留约 10 秒。需要持久修改当前用户的选择时，先读取 `gsettings get org.gnome.SimpleScan selected-device`，再用 `gsettings set org.gnome.SimpleScan selected-device "$device"`。仍失败时用 `simple-scan -d` 看 `sane_open` 错误，报告前脱敏。命令行扫描可单独验证后端。
