# 页隐 PDF · Yeyin PDF

**本地优先、可验证的 PDF 隐私处理工具。**

作者 / Author：[Max-Zzz](https://github.com/mengmax99)

**语言 / Languages：** 简体中文 · [English](README.en.md) · [Français](README.fr.md) · [한국어](README.ko.md) · [日本語](README.ja.md)

![Version](https://img.shields.io/badge/version-1.6.0-ef7d57)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Docker%20%7C%20fnOS-3476e8)
[![License](https://img.shields.io/badge/license-AGPL--3.0-7764d9)](LICENSE)
[![Sponsor](https://img.shields.io/badge/sponsor-support%20development-e05d7b)](#赞助)
[![Gitee](https://gitee.com/max-zzz99/yeyin-pdf/badge/star.svg?theme=dark)](https://gitee.com/max-zzz99/yeyin-pdf)

**GitHub：** [mengmax99/yeyin-pdf](https://github.com/mengmax99/yeyin-pdf)<br>
**Gitee（国内镜像）：** [max-zzz99/yeyin-pdf](https://gitee.com/max-zzz99/yeyin-pdf)（代码、安装包与发布说明同步更新，国内下载更快）

<p>
  <img src="docs/logo.svg" width="64" alt="页隐 PDF 标志：双层纸页，后页白纸带橙色打码条，前页橙色折角与深色负形像素 Z">
</p>

**页隐**（取「隐于页」之意）是一款像素风界面的 PDF 隐私处理工具：在页面上框选打马赛克、按手机号/身份证号/邮箱/正则自动打码、添加文字或图片水印、压缩、AES-256 加密导出。
同一套服务端同时提供 **Windows 桌面版**、**Docker / Web 版** 和 **飞牛 fnOS 安装包**。

当前版本：**v1.6.0**

## 核心能力

- **框选马赛克**：在页面拖动框选，立即预览并写入导出；可移动、删除、撤销、清除本页/全部，或把本页框应用到所有页。
- **自动打码**：内置手机号、身份证号、邮箱预设，也支持自定义正则；跨页搜索并打码，按字符定位，只框住号码/邮箱本身，不会连带前面的“手机号：”等标签；误选框可点选删除。
- **文字 / 图片水印**：文字默认留空（不显示水印），支持字号、角度、不透明度、颜色、平铺、平铺间距 0–200%（0% 最密）、位置和预设；内置黑体、宋体、粗黑体三款中文字体，避免 NAS 缺字体显示方块。图片水印可调宽度。
- **压缩**：无损 / 平衡 / 强力三档，实时显示整份文件预估大小和当前页效果缩略图；只重压缩内嵌图片，纯文字 PDF 三档差异很小，无损档不会让文件变大。
- **加密导出**：可打开加密 PDF（弹窗输入打开密码），导出/压缩时可选 AES-256 加密；保存前回读校验页数与首页渲染，失败不落盘。
- **栅格化导出**：150 / 200 / 300 DPI，马赛克区域的文字被真正烧掉，无法复制还原。
- **自适应预览与缩放**：PDF 导入后默认整页显示，窗口变化时自动重算；底部提供 − / + 缩放、整页与宽度适应，放大后可上下/左右滚动。
- **导入校验与保存位置**：非 PDF 或损坏文件会给出明确错误；桌面端导出/压缩提供路径输入和「浏览…」，Web 端支持浏览器「另存为」（安全上下文）或回退为默认下载；成功后有提示。所有提示均为像素风窗口/提示条。
- **多语言与主题**：桌面版与 Web 端均支持中文、English、Français、한국어、日本語切换，界面、状态提示、错误与对话框同步翻译；桌面版切换语言时保留已打开的文档、页码、选框与全部设置，并记住选择。两端均提供白天/夜间主题，桌面版另有「关于」页（版本、AGPL、赞助二维码），配色与布局和 Web 对齐。
- **关于与赞助**：桌面版与 Web 端均提供「关于」页，展示版本、开源许可与微信支付/支付宝/爱发电收款码；点击单张收款码可单独放大查看。
- **全程本地**：没有云端接口、没有遥测；密码只在内存中使用，不写日志和磁盘。

## 界面预览

<table>
  <tr>
    <td width="50%" align="center">
      <a href="docs/desktop.png"><img src="docs/desktop.png" alt="桌面版深色主题"></a><br>
      <sub>桌面版 · 深色主题</sub>
    </td>
    <td width="50%" align="center">
      <a href="docs/desktop-light.png"><img src="docs/desktop-light.png" alt="桌面版白天主题"></a><br>
      <sub>桌面版 · 白天主题</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="docs/web.png"><img src="docs/web.png" alt="Web / Docker 版深色主题"></a><br>
      <sub>Web / Docker · 深色主题</sub>
    </td>
    <td width="50%" align="center">
      <a href="docs/web-light.png"><img src="docs/web-light.png" alt="Web 英文界面白天主题"></a><br>
      <sub>Web / English · 白天主题</sub>
    </td>
  </tr>
</table>

## 快速开始

### 下载

**GitHub Releases（国际）**

- 发布页：<https://github.com/mengmax99/yeyin-pdf/releases>
- `YeyinPDF-v1.6.0.exe`：Windows 便携版，双击运行
- `pdfmosaic-1.6.0-docker.tar.gz`：Docker 离线镜像
- `pdfmosaic.fpk`：飞牛 fnOS 安装包

**Gitee Releases（国内镜像）**

- 发布页：<https://gitee.com/max-zzz99/yeyin-pdf/releases>
- 提供 `YeyinPDF-v1.6.0.exe` 与 `pdfmosaic.fpk`，国内下载更快
- `pdfmosaic-1.6.0-docker.tar.gz` 超过 Gitee 100 MB 附件上限，请从 GitHub Releases 下载
- 代码、发布说明与 GitHub 保持同步

### Windows 便携版（推荐，免安装）

1. 下载发布页或 `dist/` 目录中的 `YeyinPDF-v1.6.0.exe`（单文件，约 75 MB）。
2. 双击运行。程序已内置 Python、PDF 引擎、中文字体与图标，**不需要安装 Python**，也不会写入注册表或开始菜单。
3. 首次启动会先解压到临时目录，等待几秒即可；之后再启动会更快。
4. 主题与语言选择保存在 `%APPDATA%\YeYinPDF\`，删除该目录即可恢复默认设置。

便携版可以放在任意文件夹、U 盘或网盘目录中直接运行。若 Windows 首次运行弹出 SmartScreen 提示，选择「更多信息 → 仍要运行」即可。支持把 PDF 直接拖进窗口。

快捷键：`Ctrl+O` 打开、`Ctrl+S` 导出、`Ctrl+←/→` 翻页、`Ctrl+Home/End` 首/末页、`Delete` 删除选中的马赛克框。

#### 从源码运行（开发 / 调试）

需要 Python 3.10+：

```powershell
pip install -r requirements.txt
python pdf_mosaic_tool.py
```

也可以双击 `启动.bat`。`tkinterdnd2` 未安装时仍可通过「打开 PDF」使用。

### Docker / Web 版

适合在局域网、NAS 或多人访问的场景使用。Windows / macOS 安装 Docker Desktop（Windows 需启用 WSL2）；Linux 安装 Docker Engine + Compose 插件。安装方式见 <https://docs.docker.com/get-docker/>；Windows 若已安装 winget，也可执行：

```powershell
winget install Docker.DockerDesktop
```

安装后重启终端，先确认 Docker 已启动、版本可用：

```powershell
docker --version
docker compose version
```

#### 已发布镜像

| 仓库 | 镜像地址 | 标签 | 架构 | 可见性 |
| --- | --- | --- | --- | --- |
| GitHub Container Registry | `ghcr.io/mengmax99/pdf-mosaic-tool` | `1.6.0`、`latest` | linux/amd64、linux/arm64 | 公开 |
| 阿里云 ACR（杭州） | `crpi-5sck4bz4mp304mpj.cn-hangzhou.personal.cr.aliyuncs.com/mengmax99/pdf-mosaic-tool` | `1.6.0`、`latest` | linux/amd64、linux/arm64 | 公开 |

`latest` 与 `1.6.0` 指向同一镜像 digest，两个仓库内容一致；均可匿名拉取，无需 `docker login`。

#### 1. 启动服务

按网络环境选择一种方式：

| 方式 | 适用场景 | 命令 |
| --- | --- | --- |
| 本地构建 | 有源码、需要改代码 | `docker compose up -d --build` |
| 直接拉取 | 能访问 GHCR 或阿里云 ACR | `docker compose -f docker-compose.pull.yml up -d` |
| 离线镜像 | NAS、内网、国内网络不稳 | `docker load` 后使用拉取命令 |

以下操作默认在项目的 `web` 目录执行：

```powershell
cd web
```

**方式 A：本地构建（默认）**

```powershell
docker compose up -d --build
```

首次构建需要几分钟。国内网络可在构建前指定基础镜像与 PyPI 加速地址：

```powershell
$env:PDFMOSAIC_BASE_IMAGE="docker.m.daocloud.io/library/python:3.13-slim"
$env:PIP_INDEX_URL="https://pypi.tuna.tsinghua.edu.cn/simple"
docker compose up -d --build
```

**方式 B：直接拉取**

国内推荐阿里云 ACR（公开，已发布 `1.6.0` 与 `latest`）：

```powershell
$env:PDFMOSAIC_IMAGE="crpi-5sck4bz4mp304mpj.cn-hangzhou.personal.cr.aliyuncs.com/mengmax99/pdf-mosaic-tool:1.6.0"
docker compose -f docker-compose.pull.yml up -d
```

国际网络可直接从 GHCR 拉取（公开，`1.6.0` / `latest`）：

```powershell
docker compose -f docker-compose.pull.yml up -d
```

两个仓库均为公开镜像，无需 `docker login`；使用自有私有仓库时再登录。

**方式 C：离线镜像包**

发布包中的 `dist/pdfmosaic-1.6.0-docker.tar.gz` 已包含完整镜像（约 141 MB）：

```powershell
cd <项目根目录>
docker load -i dist/pdfmosaic-1.6.0-docker.tar.gz
cd web
$env:PDFMOSAIC_IMAGE="pdf-mosaic-tool:1.6.0"
$env:PDFMOSAIC_PULL_POLICY="never"
docker compose -f docker-compose.pull.yml up -d
```

离线包 SHA-256：`d19e5249de9a2fcb20b3e8244536ffc8cd4f6f50fb314e1f9b27d3cfd4c23d24`

容器启动后，浏览器打开：

```text
http://localhost:8760
```

改过端口则使用对应端口。

#### 2. 设置访问口令（可选）与环境变量

设置访问口令（PowerShell）：

```powershell
$env:PDFMOSAIC_PASSWORD="你的口令"; docker compose up -d
```

或在 `web/.env` 中写入（Compose 会自动读取）：

```text
PDFMOSAIC_PASSWORD=你的口令
```

变量与端口映射：

| 变量 / 映射 | 默认值 | 说明 |
| --- | --- | --- |
| `PDFMOSAIC_PASSWORD` | 空 | Web 访问口令；为空则不启用登录。Compose 从宿主环境或 `web/.env` 读取并注入容器。 |
| `PDFMOSAIC_PORT` | `8760` | 宿主机端口，Compose 自动映射到容器固定端口 8760。 |
| `PDFMOSAIC_IMAGE` | `ghcr.io/mengmax99/pdf-mosaic-tool:1.6.0` | 仅 `docker-compose.pull.yml` 使用；可改成 `crpi-5sck4bz4mp304mpj.cn-hangzhou.personal.cr.aliyuncs.com/mengmax99/pdf-mosaic-tool:1.6.0` 或离线镜像标签。 |
| `PDFMOSAIC_PULL_POLICY` | `missing` | 离线环境设为 `never`，避免尝试联网拉取。 |
| `PDFMOSAIC_BASE_IMAGE` | `python:3.13-slim` | 仅本地构建使用；可换国内同步地址。 |
| `PIP_INDEX_URL` | `https://pypi.org/simple` | 仅本地构建使用；可换国内 PyPI 镜像。 |
| `PORT` | `8760` | 仅直接运行 `python app.py` 时生效；Docker 内由 gunicorn 固定监听 8760。 |
| `TRIM_PKGVAR` | 空 | 飞牛 fnOS 专用，指向应用数据目录并读取 `var/password.txt`；Docker 不需要。 |
| `8760:8760` | 宿主机 8760 → 容器 8760 | 冒号左边是宿主机端口，右边是容器内端口。修改方法见下一节。 |

#### 3. 修改端口

默认通过 `http://localhost:8760` 访问。临时改端口只需设置环境变量：

```powershell
$env:PDFMOSAIC_PORT="9000"
docker compose up -d
```

拉取方式同样适用，把 `docker compose` 换成 `docker compose -f docker-compose.pull.yml`。若希望长期生效，在 `web/.env` 中写入：

```text
PDFMOSAIC_PORT=9000
```

也可以直接修改 compose 中的 `ports`：

```yaml
ports:
  - "9000:8760"
```

冒号左边是**宿主机端口**（浏览器访问用），右边是**容器内端口**（固定 8760，不要改）。保存后在 `web` 目录重新启动：

```powershell
docker compose up -d
```

然后访问 `http://localhost:9000`；局域网内其他设备用 `http://本机IP:9000` 访问。

#### 4. 常用命令

在 `web` 目录执行：

```powershell
docker compose ps                 # 查看运行状态
docker compose logs -f            # 实时查看日志
docker compose restart            # 重启容器
docker compose stop               # 停止容器
docker compose down               # 停止并删除容器
docker compose up -d --build      # 重新构建并启动
```

使用拉取或离线镜像时，在每条命令中加上 `-f docker-compose.pull.yml`，例如 `docker compose -f docker-compose.pull.yml logs -f`。

#### 5. 开机自启

`docker-compose.yml` 已设置 `restart: unless-stopped`：Docker 服务启动后会自动拉起容器，除非你手动执行过 `docker compose stop`。

- **Windows / macOS**：在 Docker Desktop 设置中勾选 “Start Docker Desktop when you sign in”。
- **Linux**：执行 `sudo systemctl enable --now docker`，并确保当前用户在 `docker` 组（`sudo usermod -aG docker $USER`，重新登录生效）。
- 如果希望手动停止后也在重启时自动恢复，可把 `restart` 改为 `always`。

`web/docker-compose.yml` 内容：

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

`web/docker-compose.pull.yml` 内容（拉取 / 离线镜像使用）：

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

默认镜像标签与当前版本一致。会话与上传文件只存在内存中，容器重启后需重新上传，6 小时无操作自动清理。 已在 Windows 11 + Docker Desktop 29.10.1（WSL2）实测构建与运行，容器以 uid 10001 的非 root 用户运行。

### 飞牛 fnOS

把 `pdfmosaic.fpk` 上传到飞牛，在「应用中心 → 手动安装」选择该文件；或 SSH：

```bash
appcenter-cli install-fpk /path/to/pdfmosaic.fpk
```

安装后桌面出现图标，访问端口固定为 **8760**（由安装包 `manifest` 的 `service_port` 决定，应用内不可修改；需要其他端口请修改 `fnos/pdfmosaic/manifest` 后重新打包）。可选访问口令：在应用数据目录 `var/password.txt` 写入一行口令并重启应用。

详见 [`fnos/README.md`](fnos/README.md)。

### 从源码运行 Web

```bash
cd web
python -m venv .venv
.venv/bin/pip install -r requirements.txt
PDFMOSAIC_PASSWORD= .venv/bin/python app.py
```

## 使用说明

1. 打开或拖入 PDF；加密文件会弹窗要求打开密码。
2. 在页面上拖动框选要打码的区域；点选框可选中，`Delete` 删除。
3. 设置水印或自动打码规则，右侧/左侧面板会实时预览。
4. 选择导出质量，点「导出 PDF」；需要加密时先勾选「输出加密」并输入两次密码。
5. 「压缩并保存」会按当前马赛克和水印重新渲染并压缩整份文件。

注意：导出会整页栅格化，PDF 中的文字将变成图片；这是为了确保马赛克不可还原。

## 项目结构

```text
pdf_mosaic_tool.py     桌面版主程序
desktop_i18n.py        桌面版五语言文案与切换
pixel_theme.py         像素风主题（Fusion Pixel 字体 + ttk 样式）
assets/                水印中文字体、像素字体、图标
web/                   Web / Docker 服务端与前端
fnos/                  飞牛 fnOS 打包工程
dist/                  发布产物（Windows 便携版、Docker 离线镜像）
pdfmosaic.fpk          构建好的 fnOS 安装包
```

## 构建

```powershell
# 桌面依赖
pip install -r requirements.txt

# 打包 Windows 便携版（单文件 exe）
pip install pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed `
  --name "YeyinPDF-v1.6.0" --icon icon.ico `
  --add-data "assets;assets" --add-data "icon.ico;." `
  --collect-all tkinterdnd2 `
  --exclude-module numpy --exclude-module pandas --exclude-module scipy `
  --exclude-module matplotlib --exclude-module numba --exclude-module llvmlite `
  pdf_mosaic_tool.py

# 重新打包 fnOS
cd fnos/pdfmosaic
../fnpack.exe build --nosign
copy pdfmosaic.fpk ..\..\pdfmosaic.fpk
```

便携版输出为 `dist\YeyinPDF-v1.6.0.exe`。上面的 `--exclude-module` 排除了未使用的科学计算库，可把体积从约 176 MB 降到约 75 MB。

### 发布 Docker 镜像

`web/publish.ps1` 负责构建并推送镜像，凭据只从环境变量读取，不写入脚本：

```powershell
# GHCR：PAT 需要 write:packages 权限
$env:REGISTRY_USER="mengmax99"
$env:REGISTRY_TOKEN="<GitHub PAT>"
powershell -ExecutionPolicy Bypass -File .\web\publish.ps1 `
  -Registry ghcr.io -Repository mengmax99/pdf-mosaic-tool
```

```powershell
# 阿里云 ACR：先在控制台创建命名空间
$env:REGISTRY_USER="<阿里云账号>"
$env:REGISTRY_TOKEN="<容器镜像服务固定密码>"
powershell -ExecutionPolicy Bypass -File .\web\publish.ps1 `
  -Registry crpi-5sck4bz4mp304mpj.cn-hangzhou.personal.cr.aliyuncs.com `
  -Repository "mengmax99/pdf-mosaic-tool"
```

发布后，用户即可用 `web/docker-compose.pull.yml` 从对应仓库拉取。令牌只通过 `docker login --password-stdin` 使用，不会落盘。

推送 `v*` 标签或手动运行 `Publish Docker image` 工作流时，GitHub Actions 会自动构建 `linux/amd64` 与 `linux/arm64` 镜像，推送到 `ghcr.io/mengmax99/pdf-mosaic-tool`，并在配置 ACR 凭据后镜像到阿里云 ACR。为保证 ACR 个人版兼容，构建关闭了 provenance/SBOM 证明清单。

要在同一次工作流中同时发布到阿里云 ACR，在仓库 **Settings → Secrets and variables → Actions** 添加：

- Secret `ACR_REGISTRY`：例如 `crpi-5sck4bz4mp304mpj.cn-hangzhou.personal.cr.aliyuncs.com`
- Secret `ACR_USERNAME`：阿里云账号
- Secret `ACR_PASSWORD`：容器镜像服务固定密码
- Variable `ACR_NAMESPACE`：容器镜像服务命名空间

未配置这些值时，工作流只发布 GHCR，不会报错。

也可以在本机执行（`ACR_PASSWORD` 会提示输入，不回显）：

```powershell
gh secret set ACR_REGISTRY -R mengmax99/yeyin-pdf --body "crpi-5sck4bz4mp304mpj.cn-hangzhou.personal.cr.aliyuncs.com"
gh secret set ACR_USERNAME -R mengmax99/yeyin-pdf --body "<阿里云账号>"
gh secret set ACR_PASSWORD -R mengmax99/yeyin-pdf
gh variable set ACR_NAMESPACE -R mengmax99/yeyin-pdf --body "mengmax99"
```

先在阿里云容器镜像服务创建命名空间，并在「访问凭证」中设置固定密码。

### 同步 GitHub / Gitee

两个远程仓库使用同一提交历史，分支均为 `main`。首次发布时：

```powershell
git remote add github https://github.com/mengmax99/yeyin-pdf.git
git remote add gitee https://gitee.com/max-zzz99/yeyin-pdf.git
git push -u github main
git push -u gitee main
```

之后同步只需 `git push github main` 和 `git push gitee main`。Gitee 推送需要账号令牌；也可以在 Gitee 使用「从 GitHub 导入仓库」后手动同步。

Gitee 首次创建仓库可运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\publish_gitee.ps1
```

按提示输入 Gitee 私人令牌（个人设置 → 私人令牌，勾选 `projects` 权限）。令牌只在内存中使用，推送阶段按 Git 提示登录 Gitee。

GitHub Actions 也可以自动镜像：在仓库 Secrets 添加 `GITEE_TOKEN`（同一类 Gitee 私人令牌），之后推送 `main` 或 `v*` 标签会自动创建/同步 Gitee 仓库；未配置时该工作流直接跳过。

两边的 Release 上传同一组产物：`YeyinPDF-v1.6.0.exe`、`pdfmosaic-1.6.0-docker.tar.gz`、`pdfmosaic.fpk`。

`fnpack` 官方文档：<https://developer.fnnas.com/docs/cli/fnpack/>

## 隐私与安全

- 所有 PDF 处理都在本机 / 本机 NAS 完成，不会上传到任何服务器。
- 打开密码与导出密码只保存在内存中；导出加密使用 AES-256，并在保存前重新打开校验。
- 请牢记 PDF 密码：密码无法找回，丢失后文件无法打开。

## 参与贡献

欢迎在 [GitHub Issues](https://github.com/mengmax99/yeyin-pdf/issues) 或 [Gitee Issues](https://gitee.com/max-zzz99/yeyin-pdf/issues) 提交问题、复现步骤和建议。提交代码前请先开 Issue 说明改动范围，避免重复工作。

## 赞助

页隐 PDF 由 **Max-Zzz** 利用业余时间开发和维护。赞助完全自愿，用于支持后续功能开发、测试和长期维护；赞助不等于购买商业授权或优先技术支持。

<p align="center">
  <img src="docs/sponsor/wechat-pay-qr.jpg" width="170" alt="微信支付赞助收款码">
  &nbsp;&nbsp;&nbsp;
  <img src="docs/sponsor/alipay-qr.jpg" width="170" alt="支付宝赞助收款码">
  &nbsp;&nbsp;&nbsp;
  <img src="docs/sponsor/afdian-qr.jpg" width="170" alt="爱发电赞助二维码">
</p>

<p align="center"><sub>微信支付 · 支付宝 · 爱发电</sub></p>

也可以通过[爱发电](https://afdian.com/u/06824dcc238011ef917852540025c377)赞助。

请只使用本仓库中展示的收款码；付款前核对仓库地址和作者。Fork 或转载页面可能替换二维码，请注意分辨。

## 项目成长

[![Star History Chart](https://api.star-history.com/svg?repos=mengmax99/yeyin-pdf&type=Date)](https://star-history.com/#mengmax99/yeyin-pdf&Date)

![GitHub stars](https://img.shields.io/github/stars/mengmax99/yeyin-pdf)
![GitHub forks](https://img.shields.io/github/forks/mengmax99/yeyin-pdf)

## 许可证与第三方组件

本项目以 **GNU AGPL-3.0** 发布，详见 [LICENSE](LICENSE)。选择 AGPL 是因为核心 PDF 引擎 **PyMuPDF** 采用 AGPL-3.0；如果你需要在闭源商业产品中使用，请自行向 Artifex 获取 PyMuPDF 商业许可。

第三方组件、字体授权与出处见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## English summary

Yeyin PDF is a local-first PDF privacy tool with a pixel-art interface: mosaic selection, automatic redaction, text/image watermarks, compression, and AES-256 encrypted export. It runs on Windows as a portable `.exe`, as a Docker / Web service, and as a fnOS package. No cloud, no telemetry; passwords stay in memory. See [README.en.md](README.en.md) for the English overview.

---

作者：**Max-Zzz**
