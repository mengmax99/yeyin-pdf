# 第三方组件与许可

本项目以 GNU AGPL-3.0 发布。以下组件随项目或发布包分发，分别遵循其自身许可。

## 运行依赖

| 组件 | 用途 | 许可 | 项目 |
| --- | --- | --- | --- |
| PyMuPDF | PDF 渲染、文字提取、图像重写 | AGPL-3.0（或商业许可） | <https://github.com/pymupdf/PyMuPDF> |
| pypdf | PDF 加密 / 解密 | BSD-3-Clause | <https://github.com/py-pdf/pypdf> |
| cryptography | pypdf 的 AES 支持 | Apache-2.0 / BSD-3-Clause | <https://github.com/pyca/cryptography> |
| Pillow | 水印绘制、马赛克、缩略图 | MIT-CMU | <https://github.com/python-pillow/Pillow> |
| Flask | Web / fnOS 服务端 | BSD-3-Clause | <https://github.com/pallets/flask> |
| tkinterdnd2 | 桌面版拖放（可选） | MIT | <https://github.com/Eliav2/tkinterdnd2> |

> **PyMuPDF 许可说明**：PyMuPDF 以 AGPL-3.0 或商业许可双重授权。本项目按 AGPL-3.0 分发；闭源商用需向 Artifex Software 获取商业许可。

## 字体

| 字体 | 用途 | 许可 | 文件 |
| --- | --- | --- | --- |
| Noto Sans SC Regular / Bold、Noto Serif SC Regular | 文字水印内置字体 | SIL Open Font License 1.1 | `assets/NotoSansSC-*.otf`、`assets/NotoSerifSC-Regular.otf` |
| Fusion Pixel 12px Prop | 像素风界面字体 | SIL Open Font License 1.1 | `assets/fonts/FusionPixel12.ttf` |

字体许可全文：

- `assets/OFL.txt`（Noto 字体）
- `assets/fonts/OFL.txt`（Fusion Pixel 字体）

Fusion Pixel Font 项目：<https://github.com/TakWolf/fusion-pixel-font>
