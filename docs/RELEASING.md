# 维护者发布流程

> 本文档面向仓库维护者。所有 `<...>` 均为占位符；真实 PAT、固定密码、Gitee / Docker Hub token 只放在 GitHub Secrets、本地环境变量或密码管理器中，**不要提交到仓库**。
>
> 注意：本文件位于公开仓库，移动到 `docs/` 并不会让内容变成私密；需要保密的内容请放在私有仓库或内部文档。

## 1. 构建产物

Windows 便携版、fnOS 包的构建命令见 [中文 README 的「构建」章节](../README.zh-CN.md#构建)。

Linux 桌面版 `.deb` 需要在 Linux 上构建（PyInstaller 不支持交叉编译）：先在 Linux 上执行 `pyinstaller --clean --noconfirm 页隐PDF-v1.6.0.spec`，再执行 `bash scripts/build_linux_deb.sh`，输出 `dist/yeyin-pdf_<版本>_amd64.deb`；依赖与细节见同一章节。

## 2. 发布 Docker 镜像

`web/publish.ps1` 负责构建并推送镜像，凭据只从环境变量读取，不写入脚本。

### GHCR

GitHub PAT 需要 `write:packages` 权限：

```powershell
$env:REGISTRY_USER="<GitHub 用户名>"
$env:REGISTRY_TOKEN="<GitHub PAT>"
powershell -ExecutionPolicy Bypass -File .\web\publish.ps1 `
  -Registry ghcr.io -Repository <GitHub 用户名>/pdf-mosaic-tool
```

### 阿里云 ACR

先在容器镜像服务控制台创建命名空间，并在「访问凭证」中设置固定密码：

```powershell
$env:REGISTRY_USER="<阿里云账号>"
$env:REGISTRY_TOKEN="<容器镜像服务固定密码>"
powershell -ExecutionPolicy Bypass -File .\web\publish.ps1 `
  -Registry <ACR_REGISTRY> `
  -Repository "<ACR_NAMESPACE>/pdf-mosaic-tool"
```

当前 ACR 实例域名与命名空间见 `README.zh-CN.md` 的「已发布镜像」表。

### GitHub Actions 自动发布

推送 `v*` 标签或手动运行 `Publish Docker image` 工作流时，GitHub Actions 会：

- 构建 `linux/amd64` 与 `linux/arm64` 镜像；
- 推送到 `ghcr.io/<GitHub 用户名>/pdf-mosaic-tool`；
- 在配置 ACR 凭据后镜像到阿里云 ACR；
- 在配置 Docker Hub 凭据后镜像到 Docker Hub。

为保证 ACR 个人版兼容，构建关闭了 provenance/SBOM 证明清单。

在仓库 **Settings → Secrets and variables → Actions** 添加：

- Secret `ACR_REGISTRY`：ACR 实例域名
- Secret `ACR_USERNAME`：阿里云账号
- Secret `ACR_PASSWORD`：容器镜像服务固定密码
- Variable `ACR_NAMESPACE`：容器镜像服务命名空间
- Secret `DOCKERHUB_USERNAME`：Docker Hub 用户名（可选）
- Secret `DOCKERHUB_TOKEN`：Docker Hub Access Token（可选，Read & Write）

未配置 ACR 或 Docker Hub 凭据时，对应步骤会自动跳过，不会报错。

也可以在本机执行（`ACR_PASSWORD` 会提示输入，不回显）：

```powershell
gh secret set ACR_REGISTRY -R <owner>/yeyin-pdf --body "<ACR_REGISTRY>"
gh secret set ACR_USERNAME -R <owner>/yeyin-pdf --body "<阿里云账号>"
gh secret set ACR_PASSWORD -R <owner>/yeyin-pdf
gh variable set ACR_NAMESPACE -R <owner>/yeyin-pdf --body "<ACR_NAMESPACE>"
```

### 只镜像、不重新构建

工作流支持 `mirror_only` 输入，用于把已有的 GHCR 镜像复制到 ACR / Docker Hub：

```powershell
gh workflow run docker-publish.yml -R <owner>/yeyin-pdf `
  -f tag=1.6.0 -f mirror_only=true
```

### Docker Hub

已发布：`docker.io/mengmax99/pdf-mosaic-tool`，与 GHCR/ACR 指向同一 digest，包含 `1.6.0` 与 `latest`。

仓库提供 `web/docker-compose.dockerhub.yml`，默认镜像写为 `docker.io/mengmax99/pdf-mosaic-tool:1.6.0`，可直接 `docker compose -f docker-compose.dockerhub.yml up -d`。

1. 在 Docker Hub 创建公开仓库 `pdf-mosaic-tool`。
2. 创建 Access Token（Read & Write），保存到 GitHub Secret `DOCKERHUB_TOKEN`。
3. 把 Docker Hub 用户名保存到 `DOCKERHUB_USERNAME`，注意是短用户名，不是邮箱、显示名或 token。
4. 运行上面的 `mirror_only` 工作流，或在发布新版本时自动镜像。

## 3. 同步 GitHub / Gitee

两个远程仓库使用同一提交历史，分支均为 `main`。首次配置：

```powershell
git remote add github https://github.com/<GitHub 用户名>/yeyin-pdf.git
git remote add gitee https://gitee.com/<Gitee 用户名>/yeyin-pdf.git
git push -u github main
git push -u gitee main
```

之后同步：

```powershell
git push github main
git push gitee main
```

Gitee 推送需要账号令牌；也可以在 Gitee 使用「从 GitHub 导入仓库」后手动同步。

Gitee 首次创建仓库可运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\publish_gitee.ps1
```

按提示输入仅维护者持有的 Gitee 私人令牌，按 Gitee API 要求勾选最小权限；不要使用个人主账号的长期令牌交给他人。令牌只在内存中使用，推送阶段按 Git 提示登录 Gitee。

GitHub Actions 也可以自动镜像：在仓库 Secrets 添加 `GITEE_TOKEN`，之后推送 `main` 或 `v*` 标签会自动创建/同步 Gitee 仓库；未配置时该工作流直接跳过。

## 4. Release 产物

两边的 Release 上传同一组产物：

- `YeyinPDF-v1.6.0.exe`
- `yeyin-pdf_1.6.0_amd64.deb`（Linux 桌面版，x86_64，Debian 13+ / Ubuntu 24.04+）
- `pdfmosaic-1.6.0-docker.tar.gz`（GitHub 专用，Gitee 附件上限 100 MB）
- `pdfmosaic.fpk`

GitHub Release 附件用 `gh release upload v1.6.0 <文件> -R mengmax99/yeyin-pdf` 上传。Gitee Release 附件需从国内网络上传：在 Gitee 发布页网页上传，或在本地运行 `scripts/publish_gitee.ps1`。不要在 GitHub Actions 里上传大附件到 Gitee：海外构建机到 Gitee 的上传会卡住（实测 82 MB 的 deb 超过 1 小时仍未完成）；`gitee-mirror` 工作流只负责同步代码、检查 README 与同步 Release 说明。

`fnpack` 官方文档：<https://developer.fnnas.com/docs/cli/fnpack/>

## 5. README 与 Gitee 显示

- GitHub 首页使用英文 `README.md`，其中包含「Project growth」Star History 热图。
- 英文 `README.md` 与中文 `README.zh-CN.md` 内容对应；修改功能、安装或构建说明时请同步更新两边。
- 中文完整版为 `README.zh-CN.md`，同样保留「项目成长」热图。
- Gitee 优先显示 `README.osc.md`，该文件由 `README.zh-CN.md` 生成，内容为中文并移除热图。
- 修改中文 README 后运行：

```bash
python scripts/sync_gitee_readme.py
```

然后提交 `README.osc.md`。`gitee-mirror` 工作流会运行 `--check`，不一致时会失败。修改英文首页时直接编辑 `README.md`。

## 6. 凭据安全

- 真实凭据只放在 GitHub Secrets、本地环境变量或密码管理器中。
- 不要在 README、Issue、PR、聊天记录或提交历史中粘贴 token。
- 如果 token 曾经出现在公开位置，立即在对应平台撤销并重新生成。
- 建议为发布流程使用专用账号 / 专用 token，并按最小权限授权。
