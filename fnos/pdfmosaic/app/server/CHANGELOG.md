# 更新记录

## v1.6.0（2026-12-13）

- 桌面版新增语言切换：中文、English、Français、한국어、日本語，头部下拉即可切换，选择会记住；界面、状态提示、错误、确认/输入/文件对话框与「关于」页同步翻译。
- 切换语言不会打断当前工作：已打开的 PDF、页码、马赛克选框、水印/打码/压缩/加密设置和预设全部保留，画布不重建、不闪烁。
- 桌面头部适配多语言与窄窗口：语言下拉加入头部；窗口较窄时自动收起副标语与作者署名，避免控件互相挤压。
- 赞助二维码支持单张放大：桌面版与 Web 端点击任意一张收款码即可单独放大查看，桌面端按 Esc 关闭，Web 端支持 Esc 或点击空白处关闭；Web 端新增「点击二维码可放大」五语提示。
- 修复多语言下的文字裁切：法语图片行按钮、加密密码标签、页面页码标签、关于页版本/许可等元信息标签按译文动态取宽。
- 主题切换按钮改为像素太阳/月亮图标，完整显示不再裁切；桌面版关闭 Windows ClearType 彩色边缘，浅色主题文字不再发绿；关于页三张赞助码放大到 200px，许可/技术信息改用正文色。
- 修复启动后空白页提示文字被画在左上角的问题；Windows 便携版 exe 重新打包并排除未使用的科学计算库，体积约 75 MB。
- Docker 新增直接拉取与离线镜像两种部署方式：提供 `docker-compose.pull.yml`、GHCR / 阿里云 ACR 发布脚本与 `dist/pdfmosaic-1.6.0-docker.tar.gz`（约 141 MB）；本地构建支持基础镜像与 PyPI 国内加速，宿主机端口可用 `PDFMOSAIC_PORT` 修改。
- 正式发布容器镜像：`ghcr.io/mengmax99/pdf-mosaic-tool:1.6.0` 与 `crpi-5sck4bz4mp304mpj.cn-hangzhou.personal.cr.aliyuncs.com/mengmax99/pdf-mosaic-tool:1.6.0`，含 `latest`，支持 linux/amd64 与 linux/arm64，公开可匿名拉取；新增 Docker Hub `docker.io/mengmax99/pdf-mosaic-tool:1.6.0` 与 `latest`，三个仓库同 digest。
- README 新增 macOS Docker Desktop 安装与运行说明；维护者发布、ACR/Gitee/Docker Hub 凭据与同步流程移至 `docs/RELEASING.md`；GitHub 首页改为英文 `README.md` 并保留「Project growth」热图，中文完整版为 `README.zh-CN.md`，Gitee 通过 `README.osc.md` 显示不含热图的中文版本。
- 英文 `README.md` 由概览扩充为完整文档：包含界面截图、Windows/Docker/macOS/fnOS 安装、环境变量与端口、构建、隐私、赞助与热图。
- 新增 `web/docker-compose.dockerhub.yml`，默认使用 Docker Hub 镜像 `docker.io/mengmax99/pdf-mosaic-tool:1.6.0`，可直接拉取启动；中英文 README 同步补充 Docker Hub 专用部署方式。
- 同步发布 Gitee 仓库 `max-zzz99/yeyin-pdf` 与 Release `v1.6.0`（exe + fpk + Linux deb）；Docker 离线包超过 Gitee 100 MB 附件上限，保留在 GitHub 与 ACR；Gitee Release 的附件（含 Linux deb）需从国内网络上传，`gitee-mirror` 工作流只同步代码、README 与 Release 说明。
- 新增 Linux 桌面版安装包 `yeyin-pdf_1.6.0_amd64.deb`（约 78 MB，2026-12-20 补充）：在 Debian 13 上由源码用 PyInstaller 构建，适用于 x86_64 的 Debian 13+ / Ubuntu 24.04+（glibc ≥ 2.38）桌面系统；安装后提供 `/opt/yeyin-pdf/yeyin-pdf`、`/usr/bin/yeyin-pdf`、应用菜单项（页隐 PDF / Yeyin PDF）与 hicolor 图标。桌面版本地运行、无登录口令，只有打开加密 PDF 或启用「输出加密」时才使用 PDF 密码。
- 新增 `scripts/build_linux_deb.sh`（`dpkg-deb --root-owner-group` 打包脚本）与 `页隐PDF-v1.6.0.spec`（PyInstaller 配置，Windows 与 Linux 共用）；spec 的 `hiddenimports` 加入 `PIL._tkinter_finder`、`PIL._imagingtk`，修复打包版打开 PDF 渲染预览时 `ImageTk` 报错的问题。README 五语言同步补充 Linux 桌面版安装与构建说明。
- Web、Docker 与飞牛 fnOS 安装包同步升级至 1.6.0，重新打包 `pdfmosaic.fpk`。
- 新增更新检查（桌面版与 Web 端）：启动后自动检查一次（24 小时内不重复，可在「关于」页关闭），「关于」页新增「检查更新」按钮；以 GitHub Releases 为主、Gitee Releases 为备用，仅读取公开版本信息，不上传任何文件或用户数据；发现新版本时显示版本号、发布日期与更新说明，可前往下载或跳过此版本。Web 端新增 `/api/update/check`（10 分钟内存缓存，手动检查加 `?force=1` 强制刷新），页面版本号改由服务端 `APP_VERSION` 注入；fnOS 服务端与 Docker 镜像文件清单同步更新。

## v1.5.0（2026-12-12）

- 软件正式命名为 **页隐 PDF**（取「隐于页」之意），桌面版、Web 头部/登录页、fnOS 显示名称与文档同步更新。
- 全新品牌标志：双层纸页——后页白纸 + 橙色打码条，前页橙色折角 + 深色负形像素 Z，替换桌面窗口、Web 头部/登录页、favicon 与 fnOS 图标。
- 桌面头部与 Web 端严格同基线：总高 54px（含 2px 深色底边），品牌标志 34px、标题 19px；上一页/下一页、主题、关于改为 32px 方形按钮并改用 ‹ ›，页码灰字；作者署名改为双色（BY Max-Zzz + v1.5.0），深浅主题一致。
- Web 端新增语言切换：中文、English、Français、한국어、日本語；界面、状态提示、服务端错误与登录页均随语言切换，并记住选择。
- Web 端新增「关于」页：版本、开源许可与三种赞助渠道（微信支付、支付宝、爱发电）；新增白天/夜间主题切换，登录页同步支持。
- Web 预览：PDF 导入后默认完整页面显示；底部缩放栏支持 − / +、整页适应、宽度适应，放大后可上下/左右滚动；窗口尺寸变化时自动重算。预览分辨率 3000px，缓存最近 6 页。
- 导出/压缩可选择保存位置：桌面端提供路径输入 +「浏览…」；Web 端在 Chrome/Edge 等支持 File System Access API 的安全上下文中调用系统「另存为」，其他浏览器回退为默认下载。保存成功后有像素风提示。
- 导入校验与提示：非 PDF、损坏或不支持的 PDF 会给出明确错误；Web 与桌面端的错误、确认、密码输入、导出路径和成功提示统一为像素风窗口/提示条。
- 图片水印的「清除」按钮在文字模式下也可用，随时移除已加载的图片。
- README 增加赞助渠道：微信支付、支付宝、爱发电，并附官方收款码与安全提示。

## v1.4.0（2026-12-12）

- 全新像素风界面：桌面版与 Web / fnOS 统一使用 Fusion Pixel 字体、像素边框和配色。
- 作者署名：**Max-Zzz**（区分大小写；窗口标题、桌面头部、Web 头部/页脚、登录页、fnOS 包）。
- 桌面版补齐白天/夜间主题与「关于」页（版本、AGPL-3.0、作者与微信支付/支付宝/爱发电二维码），头部布局、右侧卡片、舞台网格、提示窗口配色与 Web 版对齐；输入框改为高对比光标、橙色选中与焦点描边。
- 桌面端操作优化：`Ctrl+O` 打开、`Ctrl+S` 导出、`Ctrl+←/→` 翻页、`Ctrl+Home/End` 首末页；空白页双击即可打开文件；右侧分区编号（01–05）。
- Web 端操作优化：`Ctrl+O` / `Ctrl+S` / `←` `→` 翻页 / `Delete` 删除选框；点击空白页也可选择文件；窄屏改为上下布局。
- 新增 Docker 部署：`web/Dockerfile`、`docker-compose.yml`，可用 `PDFMOSAIC_PASSWORD` 设置访问口令。
- 开源准备：AGPL-3.0 `LICENSE`、`README.md`、`THIRD_PARTY_NOTICES.md`、`.gitignore`、根目录 `requirements.txt`。
- fpk 升级至 1.4.0，打包像素字体与许可文件。
- 文字水印默认留空（不再预填“内部资料”）；平铺间距下限改为 0%，更密；平铺改为锚定错行排列，边缘裁切更均匀。
- 自动打码改为按字符定位，只框住匹配到的号码/邮箱，不再连带前面的“手机号/身份证号”等标签；内置手机号、身份证号正则增加数字边界，避免互相误匹配。

## v1.3.1（2026-12-10）

- 水印字体可选：内置黑体、宋体、粗黑体，修复 NAS 缺少中文字体时水印显示方块。
- 移除页面内文字编辑功能。

## v1.3.0

- 压缩三档实时预估；纯文字 PDF 提示；无损档不再增大文件。
- 自动打码、加密 PDF 打开、AES-256 加密导出。
- 水印平铺密度可调。
