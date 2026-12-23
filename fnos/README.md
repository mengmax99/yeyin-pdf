# 页隐 PDF（飞牛 fnOS 原生应用包）

> 作者：**Max-Zzz** · 当前版本 **1.6.0**

`pdfmosaic.fpk` 是飞牛 fnOS 的原生应用安装包：安装后会在应用中心和桌面出现
「页隐 PDF」图标，点击即可用浏览器打开，局域网内所有设备都能访问。界面为像素风。
同一套服务端也提供 Docker 部署，见项目根 [README](../README.md)。

功能与桌面版一致：上传 PDF、拖动框选打马赛克、按手机号/身份证号/邮箱或自定义正则
自动打码、文字/图片水印（内置黑体、宋体、粗黑体三种字体，可平铺、平铺密度可调、
选位置、存预设）、整份文件压缩（无损/平衡/强力，实时显示预估大小与当前页压缩效果）、
按 150/200/300 DPI 导出（导出为纯图像，打码不可还原）。压缩三档主要针对内嵌图片：
纯文字 PDF 三档结果接近；无损档不会让文件变大。支持打开加密 PDF，打开时会弹窗输入
密码，错误可重试；导出和压缩结果可选用 AES-256 密码加密，保存前自动回读校验，避免
产生损坏文件。

Web 界面支持中文、English、Français、한국어、日本語切换，提供白天/夜间主题；头部「关于」
页展示版本、开源许可与赞助渠道，点击任意一张收款码可单独放大，登录页同样适用。「关于」页
还提供「检查更新」按钮与「启动时自动检查更新」开关：启动后自动检查一次（24 小时内不重复，
可在「关于」页关闭），以 GitHub Releases 为主、Gitee Releases 为备用，只读取公开版本信息，
发现新版本时可查看更新说明并前往下载或跳过此版本。PDF 导入后默认整页显示，底部缩放
工具栏支持 − / +、整页适应和宽度适应。导入非 PDF 或损坏文件会显示像素风错误提示；
导出/压缩时浏览器支持「另存为」可选择保存位置（否则回退为默认下载），成功后有像素风提示。

## 安装

1. 把 `pdfmosaic.fpk` 上传到飞牛（可直接用「文件管理」传）。
2. 打开飞牛「应用中心」→ 手动安装，选择 `pdfmosaic.fpk`；
   或 SSH 执行：

   ```bash
   appcenter-cli install-fpk /path/to/pdfmosaic.fpk
   ```

3. 安装过程会自动：
   - 安装/启用官方 `python312` 运行时（系统依赖）
   - 在应用数据目录创建 Python 虚拟环境，并联网安装依赖
     （pymupdf / flask / pillow；默认源失败时自动改用清华镜像）
4. 安装完成后桌面出现「页隐 PDF」图标，默认端口 **8760**，
   也可直接访问 `http://NAS的IP:8760`。

> 安装依赖需要 NAS 能访问互联网。应用没有内置账号体系，默认建议仅在局域网使用。

## 访问口令（可选）

如需防止局域网内其他人随手打开，可在应用数据目录的 `var` 下新建 `password.txt`，
写入一行访问口令，然后重启应用：

```bash
echo '你的口令' > /var/apps/pdfmosaic/var/password.txt
```

设置后打开应用会先要求输入口令；删除该文件并重启即可关闭。口令文件请自行妥善保管。

## 加密 PDF 与加密导出

- 打开加密 PDF 时会弹窗要求输入打开密码；密码只在本次会话内存中使用，不写入磁盘。
- 打开加密 PDF 后，导出/压缩默认沿用同一密码加密输出（可在「输出加密」里修改或取消）。
- 输出加密使用 AES-256；保存前会回读校验页数与首页渲染，校验失败不会覆盖或留下文件。
- 请牢记密码：PDF 密码无法找回，丢失后文件无法打开。

## 运行与排错

- 启停：应用中心的启动/停止按钮（`cmd/main start|stop|status`）。
- 日志：
  - 运行日志：应用数据目录下 `var/info.log`
  - 安装日志：应用数据目录下 `var/install.log`
- 虚拟环境位于应用数据目录 `var/venv`，卸载时保留。
- 端口 8760 被占用时应用无法启动，应用中心会提示。

## 重新打包

```bash
cd fnos/pdfmosaic
fnpack build --nosign          # 本地调试包（未签名）
```

`fnpack` 官方下载与说明：https://developer.fnnas.com/docs/cli/fnpack/

说明：`--nosign` 生成的包仅用于本地安装，不能上架应用中心；正式发布需要开发者证书签名：

```bash
# 1. 生成私钥与 CSR（在独立目录中执行，只上传 developer.csr，勿泄露 developer.key）
openssl req -new -newkey rsa:2048 -nodes -keyout developer.key -out developer.csr \
  -subj "/CN=fnOS Development/O=fnOS/OU=P1"
# 2. 在开发者中心（https://developer.fnnas.com/console）「开发者证书管理」上传 CSR，
#    审核签发后下载证书 developer.crt
# 3. 导入证书并签名打包
fnpack cert import -key ./developer.key -crt ./developer.crt
fnpack cert status
fnpack build
```

签名包生成后不再修改包内文件；上架流程（开发者中心创建应用 → 上传 `.fpk` → 等待解析 → 提交审核 → 发布上线）见
<https://developer.fnnas.com/docs/quick-started/publish-application/>。
