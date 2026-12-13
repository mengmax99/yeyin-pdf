# Yeyin PDF

**Local-first, verifiable PDF privacy tool with a pixel-art interface.**

Author: [Max-Zzz](https://github.com/mengmax99)

**Languages:** [简体中文](README.zh-CN.md) · English · [Français](README.fr.md) · [한국어](README.ko.md) · [日本語](README.ja.md)

**GitHub:** [mengmax99/yeyin-pdf](https://github.com/mengmax99/yeyin-pdf)<br>
**Gitee (China mirror):** [max-zzz99/yeyin-pdf](https://gitee.com/max-zzz99/yeyin-pdf) — code, release assets and release notes are mirrored for faster downloads in mainland China.

> This page is the English overview. The [Chinese README](README.zh-CN.md) contains the full documentation.
>
> Current version: **1.6.0**

## Overview

Yeyin PDF is a local desktop and web tool for removing sensitive information from PDFs before sharing them. It focuses on mosaic redaction, automatic redaction of phone numbers, ID numbers and email addresses, text or image watermarks, compression, and AES-256 encrypted export. All processing runs on your computer or NAS; files are never uploaded to a cloud service.

The desktop application, the Docker / Web service, and the fnOS package share the same rendering and redaction engine, so a PDF processed on one platform looks the same on the others.

## Interface preview

See the [Chinese README](README.zh-CN.md#界面预览) for desktop and web screenshots in both light and dark themes.

## Highlights

- **Mosaic selection:** drag on the page to redact an area; move, delete, undo, clear the page or all pages, or apply one selection to every page.
- **Automatic redaction:** built-in phone, national ID and email patterns, plus custom regular expressions. Matches are located by character, so labels such as “Phone:” are not included.
- **Text and image watermarks:** font size, angle, opacity, colour, tiling, spacing, position and presets; three bundled Chinese fonts avoid missing-glyph boxes on NAS devices.
- **Compression:** lossless, balanced and strong modes with a live estimate; only embedded images are recompressed.
- **Encrypted export:** open password-protected PDFs, export with AES-256 encryption, and verify the output by reopening it before saving.
- **Rasterized export:** 150 / 200 / 300 DPI output burns redacted text into pixels so it cannot be copied back.
- **Five UI languages:** 简体中文, English, Français, 한국어, 日本語; switching language keeps the open document, page, selections and settings.
- **Light and dark themes:** the desktop and web interfaces share the same pixel-art palette and layout.
- **Local only:** no cloud API, no telemetry; passwords stay in memory and are never written to disk or logs.

## Platforms

| Platform | Delivery |
| --- | --- |
| Windows 10 / 11 | Portable single-file `.exe`, no installation required |
| Docker / Web | Docker Compose; browser access on port 8760 |
| fnOS | `.fpk` package installed from App Center |
| Source | Python 3.10+ for the desktop app; Python 3.13 for the web service |

## Download

**GitHub Releases (international)**
<https://github.com/mengmax99/yeyin-pdf/releases>

**Gitee Releases (China mirror)**
<https://gitee.com/max-zzz99/yeyin-pdf/releases>

Gitee provides the Windows build and fnOS package; the Docker offline image exceeds Gitee's 100 MB attachment limit, so it is only available from GitHub Releases.

- `YeyinPDF-v1.6.0.exe` — Windows portable build, double-click to run.
- `pdfmosaic.fpk` — fnOS package.
- `pdfmosaic-1.6.0-docker.tar.gz` — GitHub Releases only.

## Quick start

### Windows

1. Download `YeyinPDF-v1.6.0.exe`.
2. Double-click it. No Python installation is required.
3. If SmartScreen appears on first launch, choose “More info → Run anyway”.
4. Theme and language preferences are stored in `%APPDATA%\YeYinPDF\`.

### Docker / Web

```powershell
cd web
docker compose up -d --build
```

Or pull a prebuilt image / load the offline image:

```powershell
docker compose -f docker-compose.pull.yml up -d

# Offline image
docker load -i pdfmosaic-1.6.0-docker.tar.gz
cd web
$env:PDFMOSAIC_IMAGE="pdf-mosaic-tool:1.6.0"
$env:PDFMOSAIC_PULL_POLICY="never"
docker compose -f docker-compose.pull.yml up -d
```

Open <http://localhost:8760>. Set `PDFMOSAIC_PORT` to change the host port, and `PDFMOSAIC_PASSWORD` to require a login. In mainland China, use `crpi-5sck4bz4mp304mpj.cn-hangzhou.personal.cr.aliyuncs.com/mengmax99/pdf-mosaic-tool:1.6.0` or the offline package. All three registries are public and provide `1.6.0` / `latest` for linux/amd64 and linux/arm64: GHCR, Alibaba Cloud ACR, and Docker Hub (`docker.io/mengmax99/pdf-mosaic-tool`). On macOS, install Docker Desktop (Apple Silicon or Intel) and use the same commands; the multi-arch image selects arm64 or amd64 automatically.

### fnOS

Upload `pdfmosaic.fpk` to App Center → Manual Install. The service listens on port 8760.

### From source

```powershell
pip install -r requirements.txt
python pdf_mosaic_tool.py
```

## Security and privacy

- PDF parsing, rendering and export happen locally or on your own NAS.
- No telemetry and no cloud upload endpoint.
- Open and export passwords are kept in memory only.
- AES-256 encrypted exports are reopened and verified before they are written.
- Redacted text is rasterized, so it cannot be recovered by copying text from the output PDF.

## Build

The full build instructions are in the [Chinese README](README.zh-CN.md#构建). In short:

```powershell
pip install pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed `
  --name "YeyinPDF-v1.6.0" --icon icon.ico `
  --add-data "assets;assets" --add-data "icon.ico;." `
  --collect-all tkinterdnd2 `
  --exclude-module numpy --exclude-module pandas --exclude-module scipy `
  --exclude-module matplotlib --exclude-module numba --exclude-module llvmlite `
  pdf_mosaic_tool.py
```

## Contributing

Report bugs and suggestions through [GitHub Issues](https://github.com/mengmax99/yeyin-pdf/issues) or [Gitee Issues](https://gitee.com/max-zzz99/yeyin-pdf/issues). Please open an issue before starting a large change.

## Sponsorship

Voluntary sponsorship supports development and testing. WeChat Pay, Alipay and Afdian QR codes are shown in the [Chinese README](README.zh-CN.md#赞助). Sponsorship does not grant a commercial licence or priority support.

## Project growth

[![Star History Chart](https://api.star-history.com/svg?repos=mengmax99/yeyin-pdf&type=Date)](https://star-history.com/#mengmax99/yeyin-pdf&Date)

![GitHub stars](https://img.shields.io/github/stars/mengmax99/yeyin-pdf)
![GitHub forks](https://img.shields.io/github/forks/mengmax99/yeyin-pdf)

## License

AGPL-3.0. The PDF engine PyMuPDF is AGPL-3.0; closed-source commercial use requires a commercial licence from Artifex. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
