# Yeyin PDF

**Local-first, verifiable PDF privacy tool with a pixel-art interface.**

Author: [Max-Zzz](https://github.com/mengmax99)

**Languages:** [简体中文](README.zh-CN.md) · English · [Français](README.fr.md) · [한국어](README.ko.md) · [日本語](README.ja.md)

![Version](https://img.shields.io/badge/version-1.6.0-ef7d57)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20Docker%20%7C%20fnOS-3476e8)
[![License](https://img.shields.io/badge/license-AGPL--3.0-7764d9)](LICENSE)
[![Sponsor](https://img.shields.io/badge/sponsor-support%20development-e05d7b)](#sponsorship)
[![Gitee](https://gitee.com/max-zzz99/yeyin-pdf/badge/star.svg?theme=dark)](https://gitee.com/max-zzz99/yeyin-pdf)

**GitHub:** [mengmax99/yeyin-pdf](https://github.com/mengmax99/yeyin-pdf)<br>
**Gitee (China mirror):** [max-zzz99/yeyin-pdf](https://gitee.com/max-zzz99/yeyin-pdf) — code, release assets and release notes are mirrored for faster downloads in mainland China.

<p>
  <img src="docs/logo.svg" width="64" alt="Yeyin PDF logo: two stacked paper pages, the back page white with an orange redaction bar, the front page orange with a folded corner and a dark negative-space pixel Z">
</p>

**Yeyin** (页隐, “hidden in the page”) is a pixel-art PDF privacy tool: drag to mosaic an area, automatically redact phone numbers, national ID numbers, email addresses or custom regular expressions, add text or image watermarks, compress, and export with AES-256 encryption.
The same engine powers the **Windows desktop app**, the **Linux desktop app (`.deb`)**, the **Docker / Web service**, and the **fnOS package**.

Current version: **v1.6.0**

## Core capabilities

- **Mosaic selection:** drag on the page to select an area; the mosaic previews immediately and is applied on export. Move, delete, undo, clear the current page or all pages, or apply the current page's selections to every page.
- **Automatic redaction:** built-in presets for phone numbers, national ID numbers and email addresses, plus custom regular expressions. Searches across pages and redacts at character level, so only the number or address is boxed, not labels such as “Phone:”. Misplaced boxes can be clicked and deleted.
- **Text and image watermarks:** text is empty by default (no watermark is shown). Supports font size, angle, opacity, colour, tiling, tiling spacing 0–200% (0% is densest), position and presets. Three bundled Chinese fonts — Heiti (sans-serif), Songti (serif) and bold Heiti — avoid missing-glyph boxes on NAS devices. Image watermark width is adjustable.
- **Compression:** lossless, balanced and strong modes, with a live estimate for the whole file and a thumbnail of the current page. Only embedded images are recompressed; for text-only PDFs the three modes differ very little, and lossless mode never increases file size.
- **Encrypted export:** open password-protected PDFs (a dialog asks for the open password). When exporting or compressing, optionally enable AES-256 encryption. Before saving, the output is reopened and checked for page count and first-page rendering; on failure nothing is written to disk.
- **Rasterized export:** 150 / 200 / 300 DPI. Text inside mosaic areas is permanently burned into pixels and cannot be copied back.
- **Adaptive preview and zoom:** a PDF opens fitted to the page and recalculates when the window changes. The bottom bar provides − / + zoom, fit-page and fit-width; when zoomed in, scroll vertically and horizontally.
- **Import validation and save location:** non-PDF or damaged files produce a clear error. Desktop export/compression offers a path field and “Browse…”; the web version uses the browser's “Save as” in a secure context, or falls back to a normal download. Success is confirmed with a pixel-art dialog or toast.
- **Languages and themes:** desktop and web both support 简体中文, English, Français, 한국어 and 日本語; the UI, status messages, errors and dialogs switch together. On desktop, switching language keeps the open document, page number, selections and all settings, and the choice is remembered. Both versions offer light and dark themes; desktop also has an About dialog (version, AGPL, sponsor QR codes) aligned with the web layout.
- **About and sponsorship:** both desktop and web provide an About page with the version, open-source licence and WeChat Pay / Alipay / Afdian QR codes; click a single QR code to enlarge it.
- **Update check:** desktop and web both provide “Check for updates” and “Check for updates on startup” in the About page. The app checks once after startup, at most once every 24 hours, and stays silent if the check fails. When a newer version is found, it shows the version, release date and release notes, with buttons to open the GitHub / Gitee release for download or to skip that version. Release data comes from GitHub Releases, falling back to Gitee Releases.
- **Fully local:** no cloud API and no telemetry; passwords are used only in memory and are never written to logs or disk.

## Interface preview

<table>
  <tr>
    <td width="50%" align="center">
      <a href="docs/desktop.png"><img src="docs/desktop.png" alt="Desktop app, dark theme"></a><br>
      <sub>Desktop · dark theme</sub>
    </td>
    <td width="50%" align="center">
      <a href="docs/desktop-light.png"><img src="docs/desktop-light.png" alt="Desktop app, light theme"></a><br>
      <sub>Desktop · light theme</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="docs/web.png"><img src="docs/web.png" alt="Web / Docker app, dark theme"></a><br>
      <sub>Web / Docker · dark theme</sub>
    </td>
    <td width="50%" align="center">
      <a href="docs/web-light.png"><img src="docs/web-light.png" alt="Web app in English, light theme"></a><br>
      <sub>Web / English · light theme</sub>
    </td>
  </tr>
</table>

## Platforms

| Platform | Delivery | Notes |
| --- | --- | --- |
| Windows 10 / 11 | Portable single-file `.exe` | No installation; about 75 MB |
| Linux (x86_64) | Debian package `yeyin-pdf_1.6.0_amd64.deb` | Debian 13+ / Ubuntu 24.04+ (glibc ≥ 2.38), X11 desktop; about 78 MB |
| Docker / Web | Docker Compose; browser access on port 8760 | Windows, macOS and Linux; multi-arch image |
| fnOS | `.fpk` package | Installed from App Center |
| Source | Python 3.10+ for the desktop app; Python 3.13 for the web service | Development and debugging |

## Quick start

### Download

**GitHub Releases (international)**

- Release page: <https://github.com/mengmax99/yeyin-pdf/releases>
- `YeyinPDF-v1.6.0.exe` — Windows portable build, double-click to run.
- `yeyin-pdf_1.6.0_amd64.deb` — Linux desktop package (x86_64, Debian 13+ / Ubuntu 24.04+).
- `pdfmosaic-1.6.0-docker.tar.gz` — Docker offline image.
- `pdfmosaic.fpk` — fnOS package.

**Gitee Releases (China mirror)**

- Release page: <https://gitee.com/max-zzz99/yeyin-pdf/releases>
- Provides `YeyinPDF-v1.6.0.exe`, `yeyin-pdf_1.6.0_amd64.deb` and `pdfmosaic.fpk`; faster downloads in mainland China.
- `pdfmosaic-1.6.0-docker.tar.gz` exceeds Gitee's 100 MB attachment limit; download it from GitHub Releases.
- Code, release notes and GitHub stay in sync.

### Windows portable (recommended, no installation)

1. Download `YeyinPDF-v1.6.0.exe` from the release page or the `dist/` directory (single file, about 75 MB).
2. Double-click it. Python, the PDF engine, Chinese fonts and icons are bundled; **no Python installation** is required, and nothing is written to the registry or Start menu.
3. On first launch it extracts to a temporary directory; wait a few seconds. Later launches are faster.
4. Theme and language choices are stored in `%APPDATA%\YeYinPDF\`; delete that directory to restore defaults.

The portable build can run from any folder, USB drive or cloud-synced directory. If Windows SmartScreen appears on first run, choose “More info → Run anyway”. You can drag a PDF directly into the window.

Shortcuts: `Ctrl+O` open, `Ctrl+S` export, `Ctrl+←/→` previous/next page, `Ctrl+Home/End` first/last page, `Delete` delete the selected mosaic box.

#### Run from source (development / debugging)

Python 3.10+:

```powershell
pip install -r requirements.txt
python pdf_mosaic_tool.py
```

You can also double-click `启动.bat` (the Windows launcher). If `tkinterdnd2` is not installed, “Open PDF” still works.

### Linux desktop (.deb)

For x86_64 desktop systems on Debian 13 (trixie) or its derivatives, and Ubuntu 24.04 or newer (glibc 2.38+ and an X11 session are required). On older distributions such as Debian 12 or Ubuntu 22.04, use the Docker / Web version or run from source.

1. Download `yeyin-pdf_1.6.0_amd64.deb` from the release page (about 78 MB).
2. Install it:

```bash
sudo apt install ./yeyin-pdf_1.6.0_amd64.deb
```

3. Launch “Yeyin PDF” (shown as 页隐 PDF in Chinese locales) from the applications menu, or run `yeyin-pdf file.pdf` in a terminal. The first launch extracts to a temporary directory and takes a few seconds.
4. The desktop app needs no login or access password; PDF passwords are only used when opening an encrypted PDF or enabling “Encrypt output”.
5. Uninstall with `sudo apt remove yeyin-pdf`.

The package installs the program to `/opt/yeyin-pdf/` and registers `/usr/bin/yeyin-pdf`, an application menu entry, icons in several sizes, and documentation under `/usr/share/doc/yeyin-pdf/`. To display PDFs whose Chinese fonts are not embedded, install `fonts-noto-cjk` (optional). Only amd64 is provided for now; arm64 needs to be packaged in an arm64 environment (or under QEMU user-mode emulation) following the Build section below.

### Docker / Web

Suitable for LAN, NAS or multi-user access. Install Docker Desktop on Windows or macOS (WSL2 is required on Windows); install Docker Engine + Compose plugin on Linux. Installation instructions: <https://docs.docker.com/get-docker/>. On Windows with winget:

```powershell
winget install Docker.DockerDesktop
```

Restart the terminal and verify that Docker is running:

```powershell
docker --version
docker compose version
```

#### Published images

| Registry | Image | Tags | Architectures | Visibility |
| --- | --- | --- | --- | --- |
| GitHub Container Registry | `ghcr.io/mengmax99/pdf-mosaic-tool` | `1.6.0`, `latest` | linux/amd64, linux/arm64 | Public |
| Alibaba Cloud ACR (Hangzhou) | `crpi-5sck4bz4mp304mpj.cn-hangzhou.personal.cr.aliyuncs.com/mengmax99/pdf-mosaic-tool` | `1.6.0`, `latest` | linux/amd64, linux/arm64 | Public |
| Docker Hub | `docker.io/mengmax99/pdf-mosaic-tool` | `1.6.0`, `latest` | linux/amd64, linux/arm64 | Public |

`latest` and `1.6.0` point to the same image digest, and all three registries serve identical content. All are public and can be pulled anonymously; no `docker login` is required.

#### 1. Start the service

Choose a method that fits your network:

| Method | Use case | Command |
| --- | --- | --- |
| Local build | You have the source and want to modify it | `docker compose up -d --build` |
| Pull prebuilt | You can reach GHCR, Alibaba Cloud ACR or Docker Hub | `docker compose -f docker-compose.pull.yml up -d` |
| Pull from Docker Hub | The compose file should default to the Docker Hub image | `docker compose -f docker-compose.dockerhub.yml up -d` |
| Offline image | NAS, intranet, or an unstable network in mainland China | `docker load`, then use the pull command |

Run the commands from the project's `web` directory:

```powershell
cd web
```

**Option A: Local build (default)**

```powershell
docker compose up -d --build
```

The first build takes a few minutes. In mainland China, set a mirror for the base image and PyPI before building:

```powershell
$env:PDFMOSAIC_BASE_IMAGE="docker.m.daocloud.io/library/python:3.13-slim"
$env:PIP_INDEX_URL="https://pypi.tuna.tsinghua.edu.cn/simple"
docker compose up -d --build
```

**Option B: Pull a prebuilt image**

In mainland China, Alibaba Cloud ACR is recommended (public, `1.6.0` and `latest`):

```powershell
$env:PDFMOSAIC_IMAGE="crpi-5sck4bz4mp304mpj.cn-hangzhou.personal.cr.aliyuncs.com/mengmax99/pdf-mosaic-tool:1.6.0"
docker compose -f docker-compose.pull.yml up -d
```

International networks can pull from GHCR (public, `1.6.0` / `latest`):

```powershell
docker compose -f docker-compose.pull.yml up -d
```

Docker Hub works the same way:

```powershell
$env:PDFMOSAIC_IMAGE="docker.io/mengmax99/pdf-mosaic-tool:1.6.0"
docker compose -f docker-compose.pull.yml up -d
```

Or use the Docker Hub compose file directly; it already defaults to `docker.io/mengmax99/pdf-mosaic-tool:1.6.0`, so no environment variable is needed:

```powershell
docker compose -f docker-compose.dockerhub.yml up -d
```

All three registries are public; no `docker login` is needed. Log in only when using your own private registry.

**Option C: Offline image**

The release package contains `dist/pdfmosaic-1.6.0-docker.tar.gz` (about 141 MB):

```powershell
cd <project-root>
docker load -i dist/pdfmosaic-1.6.0-docker.tar.gz
cd web
$env:PDFMOSAIC_IMAGE="pdf-mosaic-tool:1.6.0"
$env:PDFMOSAIC_PULL_POLICY="never"
docker compose -f docker-compose.pull.yml up -d
```

Offline package SHA-256: `d19e5249de9a2fcb20b3e8244536ffc8cd4f6f50fb314e1f9b27d3cfd4c23d24`

Once the container is running, open:

```text
http://localhost:8760
```

If you changed the port, use that port instead.

#### 2. Access password (optional) and environment variables

Set a password (PowerShell):

```powershell
$env:PDFMOSAIC_PASSWORD="your-password"; docker compose up -d
```

Or write it to `web/.env` (Compose reads it automatically):

```text
PDFMOSAIC_PASSWORD=your-password
```

Variables and port mapping:

| Variable / mapping | Default | Description |
| --- | --- | --- |
| `PDFMOSAIC_PASSWORD` | empty | Web access password; empty disables login. Compose reads it from the host environment or `web/.env` and injects it into the container. |
| `PDFMOSAIC_PORT` | `8760` | Host port; Compose maps it to the container's fixed port 8760. |
| `PDFMOSAIC_CONTAINER` | `pdf-mosaic` | Container name. |
| `PDFMOSAIC_IMAGE` | `ghcr.io/mengmax99/pdf-mosaic-tool:1.6.0` | Used by the pull/offline compose files. `docker-compose.dockerhub.yml` already defaults to `docker.io/mengmax99/pdf-mosaic-tool:1.6.0` and can still be overridden with this variable. |
| `PDFMOSAIC_PULL_POLICY` | `missing` | Set to `never` in offline environments to avoid network pulls. |
| `PDFMOSAIC_BASE_IMAGE` | `python:3.13-slim` | Local builds only; can be a China mirror. |
| `PIP_INDEX_URL` | `https://pypi.org/simple` | Local builds only; can be a China PyPI mirror. |
| `PORT` | `8760` | Only for running `python app.py` directly; inside Docker, gunicorn always listens on 8760. |
| `TRIM_PKGVAR` | empty | fnOS only; points to the app data directory and reads `var/password.txt`. Not needed for Docker. |
| `8760:8760` | host 8760 → container 8760 | The left side is the host port, the right side is the container port. See the next section to change it. |

#### 3. Change the port

The default URL is `http://localhost:8760`. To change the port temporarily:

```powershell
$env:PDFMOSAIC_PORT="9000"
docker compose up -d
```

The pull method works the same way; replace `docker compose` with `docker compose -f docker-compose.pull.yml`. For a permanent change, write to `web/.env`:

```text
PDFMOSAIC_PORT=9000
```

Or edit `ports` in the compose file:

```yaml
ports:
  - "9000:8760"
```

The left side is the **host port** (used in the browser); the right side is the **container port** (fixed at 8760, do not change). Restart from the `web` directory:

```powershell
docker compose up -d
```

Then open `http://localhost:9000`; other devices on the LAN use `http://<host-ip>:9000`.

#### 4. Common commands

Run these from the `web` directory:

```powershell
docker compose ps                 # status
docker compose logs -f            # live logs
docker compose restart            # restart the container
docker compose stop               # stop the container
docker compose down               # stop and remove the container
docker compose up -d --build      # rebuild and start
```

When using the pull or offline image, add the matching `-f` file to each command, for example `docker compose -f docker-compose.pull.yml logs -f`; for the Docker Hub file use `-f docker-compose.dockerhub.yml`.

#### 5. Start on boot

Both compose files set `restart: unless-stopped`: Docker starts the container again after the Docker service starts, unless you manually ran `docker compose stop`.

- **Windows / macOS:** enable “Start Docker Desktop when you sign in” in Docker Desktop settings.
- **Linux:** run `sudo systemctl enable --now docker`, and make sure your user is in the `docker` group (`sudo usermod -aG docker $USER`, then log in again).
- To recover even after a manual stop, change `restart` to `always`.

`web/docker-compose.yml`:

```yaml
services:
  pdf-mosaic:
    build:
      context: .
      args:
        BASE_IMAGE: ${PDFMOSAIC_BASE_IMAGE:-python:3.13-slim}
        PIP_INDEX_URL: ${PIP_INDEX_URL:-https://pypi.org/simple}
    image: pdf-mosaic-tool:1.6.0
    container_name: ${PDFMOSAIC_CONTAINER:-pdf-mosaic}
    ports:
      - "${PDFMOSAIC_PORT:-8760}:8760"
    environment:
      PDFMOSAIC_PASSWORD: ${PDFMOSAIC_PASSWORD:-}
    restart: unless-stopped
    security_opt:
      - no-new-privileges:true
    cap_drop:
      - ALL
```

`web/docker-compose.pull.yml` (pull / offline image):

```yaml
services:
  pdf-mosaic:
    image: ${PDFMOSAIC_IMAGE:-ghcr.io/mengmax99/pdf-mosaic-tool:1.6.0}
    container_name: ${PDFMOSAIC_CONTAINER:-pdf-mosaic}
    pull_policy: ${PDFMOSAIC_PULL_POLICY:-missing}
    ports:
      - "${PDFMOSAIC_PORT:-8760}:8760"
    environment:
      PDFMOSAIC_PASSWORD: ${PDFMOSAIC_PASSWORD:-}
    restart: unless-stopped
    security_opt:
      - no-new-privileges:true
    cap_drop:
      - ALL
```

`web/docker-compose.dockerhub.yml` (Docker Hub default):

```yaml
services:
  pdf-mosaic:
    image: ${PDFMOSAIC_IMAGE:-docker.io/mengmax99/pdf-mosaic-tool:1.6.0}
    container_name: ${PDFMOSAIC_CONTAINER:-pdf-mosaic}
    pull_policy: ${PDFMOSAIC_PULL_POLICY:-missing}
    ports:
      - "${PDFMOSAIC_PORT:-8760}:8760"
    environment:
      PDFMOSAIC_PASSWORD: ${PDFMOSAIC_PASSWORD:-}
    restart: unless-stopped
    security_opt:
      - no-new-privileges:true
    cap_drop:
      - ALL
```

The default image tag matches the current version. Sessions and uploaded files live only in memory; after a container restart, upload again. Inactive sessions are cleaned up after 6 hours. Tested on Windows 11 + Docker Desktop 29.10.1 (WSL2); the container runs as non-root uid 10001.

#### 6. macOS installation and usage

macOS has no standalone `.app` / `.dmg` desktop package yet; Docker Desktop with the web version is recommended. The image includes `linux/arm64` (native Apple Silicon) and `linux/amd64` (Intel).

1. Install Docker Desktop from <https://docs.docker.com/desktop/setup/install/mac-install/>; choose Apple Silicon or Intel.
2. Open Docker Desktop and wait for “Engine running”.
3. Start the container in Terminal:

```bash
docker run -d --name pdf-mosaic \
  -p 8760:8760 \
  -e PDFMOSAIC_PASSWORD='your-password' \
  --restart unless-stopped \
  ghcr.io/mengmax99/pdf-mosaic-tool:1.6.0
```

In mainland China, use the ACR image instead:

```bash
docker run -d --name pdf-mosaic \
  -p 8760:8760 \
  -e PDFMOSAIC_PASSWORD='your-password' \
  --restart unless-stopped \
  crpi-5sck4bz4mp304mpj.cn-hangzhou.personal.cr.aliyuncs.com/mengmax99/pdf-mosaic-tool:1.6.0
```

4. Open <http://localhost:8760>. Change the port with `-p 8761:8760`; set the password with `-e PDFMOSAIC_PASSWORD=...`.
5. You can also use `docker compose -f docker-compose.pull.yml up -d` or the Docker Hub version `docker compose -f docker-compose.dockerhub.yml up -d`; the commands are the same as on Windows.

To run the native desktop window on macOS, run `python pdf_mosaic_tool.py` from source. Desktop packages are currently available for Windows and Linux (`.deb`, x86_64); macOS source runs are not officially packaged or verified.

### fnOS

Upload `pdfmosaic.fpk` to fnOS and choose “App Center → Manual Install”; or use SSH:

```bash
appcenter-cli install-fpk /path/to/pdfmosaic.fpk
```

After installation an icon appears on the desktop. The port is fixed at **8760** by the package manifest's `service_port` and cannot be changed in the app; to use another port, edit `fnos/pdfmosaic/manifest` and rebuild. Optional access password: write one line to `var/password.txt` in the app data directory and restart the app.

See [`fnos/README.md`](fnos/README.md) (in Chinese).

### Run the web service from source

```bash
cd web
python -m venv .venv
.venv/bin/pip install -r requirements.txt
PDFMOSAIC_PASSWORD= .venv/bin/python app.py
```

On Windows, use `.venv\Scripts\pip.exe` and `.venv\Scripts\python.exe`.

## Usage

1. Open or drag in a PDF; encrypted files prompt for the open password.
2. Drag on the page to select areas to redact; click a box to select it, `Delete` to remove it.
3. Set watermarks or automatic redaction rules; the side panel previews them live.
4. Choose export quality and click “Export PDF”; for encryption, enable “Encrypt output” and enter the password twice.
5. “Compress and save” re-renders the whole file with the current mosaics and watermarks and compresses it.

Note: export rasterizes every page, so text becomes an image. This is what makes redaction irreversible.

## Project structure

```text
pdf_mosaic_tool.py     Desktop application
desktop_i18n.py        Desktop translations and language switching (5 languages)
pixel_theme.py         Pixel-art theme (Fusion Pixel font + ttk styles)
update_check.py        Update checking (shared by desktop and web; reads GitHub / Gitee Releases)
页隐PDF-v1.6.0.spec    PyInstaller configuration (shared by the Windows and Linux desktop builds)
assets/                Chinese watermark fonts, pixel font, icons
web/                   Web / Docker server and frontend
fnos/                  fnOS packaging project
scripts/               Release scripts (Gitee README sync, Linux .deb packaging, …)
dist/                  Release artifacts (Windows portable build, Linux .deb, Docker offline image)
pdfmosaic.fpk          Built fnOS package
```

## Build

```powershell
# Desktop dependencies
pip install -r requirements.txt

# Build the Windows portable single-file executable
pip install pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed `
  --name "YeyinPDF-v1.6.0" --icon icon.ico `
  --add-data "assets;assets" --add-data "icon.ico;." `
  --collect-all tkinterdnd2 `
  --exclude-module numpy --exclude-module pandas --exclude-module scipy `
  --exclude-module matplotlib --exclude-module numba --exclude-module llvmlite `
  pdf_mosaic_tool.py

# Rebuild the fnOS package
cd fnos/pdfmosaic
../fnpack.exe build --nosign
copy pdfmosaic.fpk ..\..\pdfmosaic.fpk
```

The portable build is written to `dist\YeyinPDF-v1.6.0.exe`. The `--exclude-module` flags remove unused scientific libraries and reduce the size from about 176 MB to about 75 MB.

The Linux desktop package (`.deb`) has to be built on Linux, since PyInstaller does not cross-compile. On Debian 13 x86_64, for example:

```bash
sudo apt-get install -y python3-venv python3-tk libpython3-dev binutils   # on Debian 13: python3.13-venv, python3-tk, libpython3.13, binutils
python3 -m venv .build-venv
.build-venv/bin/pip install -r requirements.txt pyinstaller
.build-venv/bin/pyinstaller --clean --noconfirm 页隐PDF-v1.6.0.spec   # writes dist/页隐PDF-v1.6.0
bash scripts/build_linux_deb.sh                                      # writes dist/yeyin-pdf_1.6.0_amd64.deb
```

`页隐PDF-v1.6.0.spec` uses the same dependencies, data files and excludes as the Windows build, and adds `PIL._tkinter_finder` and `PIL._imagingtk` to `hiddenimports` — without them the packaged app starts, but rendering a PDF preview fails because `ImageTk` cannot import its helper module. `scripts/build_linux_deb.sh` creates `/opt/yeyin-pdf/yeyin-pdf`, `/usr/bin/yeyin-pdf`, the application menu entry, hicolor icons and documentation; its `Depends: libc6 (>= 2.38)` reflects Debian 13's glibc, so adjust it when building on an older distribution.

Maintainer instructions for Docker images, ACR/Gitee/Docker Hub credentials and repository sync are in [docs/RELEASING.md](docs/RELEASING.md) (in Chinese).

`fnpack` documentation: <https://developer.fnnas.com/docs/cli/fnpack/>

## Privacy and security

- All PDF processing happens on your machine or your own NAS; nothing is uploaded to a server.
- Update checks only read public release metadata from GitHub Releases (falling back to Gitee Releases). No files or user data are uploaded, and automatic checks can be turned off in the About page.
- Open and export passwords are kept only in memory. Encrypted exports use AES-256 and are reopened and verified before saving.
- Remember your PDF password: it cannot be recovered, and a lost password means the file cannot be opened.

## Contributing

Report bugs and suggestions through [GitHub Issues](https://github.com/mengmax99/yeyin-pdf/issues) or [Gitee Issues](https://gitee.com/max-zzz99/yeyin-pdf/issues). Please open an issue before starting a large change to avoid duplicate work.

## Sponsorship

Yeyin PDF is developed and maintained by **Max-Zzz** in their spare time. Sponsorship is entirely voluntary and supports future development, testing and long-term maintenance; it does not buy a commercial licence or priority support.

<p align="center">
  <img src="docs/sponsor/wechat-pay-qr.jpg" width="170" alt="WeChat Pay sponsorship QR code">
  &nbsp;&nbsp;&nbsp;
  <img src="docs/sponsor/alipay-qr.jpg" width="170" alt="Alipay sponsorship QR code">
  &nbsp;&nbsp;&nbsp;
  <img src="docs/sponsor/afdian-qr.jpg" width="170" alt="Afdian sponsorship QR code">
</p>

<p align="center"><sub>WeChat Pay · Alipay · Afdian</sub></p>

You can also support via [Afdian](https://afdian.com/u/06824dcc238011ef917852540025c377).

Please use only the QR codes shown in this repository and check the repository URL and author before paying. Forks or reposted pages may replace the QR codes.

## Project growth

[![Star History Chart](https://api.star-history.com/svg?repos=mengmax99/yeyin-pdf&type=Date)](https://star-history.com/#mengmax99/yeyin-pdf&Date)

![GitHub stars](https://img.shields.io/github/stars/mengmax99/yeyin-pdf)
![GitHub forks](https://img.shields.io/github/forks/mengmax99/yeyin-pdf)

## License and third-party components

Yeyin PDF is released under **GNU AGPL-3.0**; see [LICENSE](LICENSE). AGPL was chosen because the core PDF engine **PyMuPDF** is AGPL-3.0. If you need to use it in a closed-source commercial product, obtain a commercial PyMuPDF licence from Artifex.

Third-party components, font licences and sources are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

---

Author: **Max-Zzz**
