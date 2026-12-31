# Times New Roman 绘图字体

公开仓库使用本地提供的四个 Times New Roman 字体文件。将获授权的文件放在独立目录，设置 `WORKSTATION_TIMES_FONT_DIR` 指向该目录，再运行 `scientific/install-fonts.sh <project-root> plot`。

| 文件 | 字形 |
| --- | --- |
| `times.ttf` | Regular |
| `timesbd.ttf` | Bold |
| `timesi.ttf` | Italic |
| `timesbi.ttf` | Bold Italic |

`FigureStyle.jl` 从项目的 `assets/fonts/times-new-roman/` 读取这四种字形。安装脚本同时复制 STIX 数学字体和相应授权说明。

## 授权说明

这些字体由 Microsoft/Monotype 授权，使用、复制和再分发遵循字体原授权。STIX 和 Noto 字体各自使用随附的 SIL OFL。

`times.ttf` 内嵌说明包括：

> Microsoft supplied font. You may use this font to create, display, and print content as permitted by the license terms or terms of use, of the Microsoft product, service, or content in which this font was included. You may only (i) embed this font in content as permitted by the embedding restrictions included in this font; and (ii) temporarily download this font to a printer or other output device to help print content. Any other use is prohibited.

原字体中的版权、商标及嵌入限制继续适用。字体内部分 Hebrew layout logic 的 MIT 声明适用于该部分。安装脚本将本说明与用户提供的字体复制到项目的同名目录。
