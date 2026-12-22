# 页隐 PDF（Web / Docker / fnOS 服务端）

> 作者：**Max-Zzz** · 像素风界面 · 本地处理，不上传互联网

同一套服务端用于 Docker / Web 版和飞牛 `pdfmosaic.fpk`。桌面版见项目根目录。

## 功能

- 打开 PDF（256MB 以内，最多 300 页；支持加密 PDF，弹窗输入打开密码）
- 在页面上拖动框选 → 打马赛克（拖框即生效，强度可调，可撤销/清除/应用到所有页）
- 自动打码：手机号 / 身份证号 / 邮箱 / 自定义正则
- 文字水印：内容、字号、角度、不透明度、颜色、平铺、间距、位置、预设；
  内置黑体 / 宋体 / 粗黑体三款中文字体（`assets/`，OFL 授权）
- 图片水印：上传图片，调宽度和不透明度
- 整份文件压缩：无损 / 平衡 / 强力，实时显示预估大小与当前页效果
- 导出 150/200/300 DPI；整页栅格化，打码不可复制还原
- 可选 AES-256 加密导出（保存前回读校验，失败不落盘）
- 像素风界面使用 Fusion Pixel 字体（`assets/fonts/`，OFL 授权）
- 预览默认整页显示，底部缩放工具栏支持 − / +、整页适应、宽度适应；放大后可滚动查看
- 导入校验：非 PDF 或损坏文件会显示像素风错误提示
- 导出/压缩可选择保存位置：支持浏览器「另存为」（Chrome/Edge 等安全上下文）或回退为默认下载，成功后有像素风提示；确认、密码输入等提示同样为像素风
- 多语言界面（中文 / English / Français / 한국어 / 日本語）与白天/夜间主题
- 「关于」页展示版本、开源许可与赞助渠道；登录页同样支持主题与语言
- 更新检查：「关于」页提供「检查更新」按钮与「启动时自动检查更新」开关，启动后 24 小时内至多自动检查一次；`/api/update/check` 以 GitHub Releases 为主、Gitee Releases 为备用，只读取公开版本信息，不上传任何文件或用户数据

## Docker

```bash
docker compose up -d --build
# 可选访问口令
PDFMOSAIC_PASSWORD='你的口令' docker compose up -d
```

访问 `http://localhost:8760`。会话保存在内存中，容器重启后需重新上传。 已在 Windows 11 + Docker Desktop 29.10.1（WSL2）实测构建与运行，容器以 uid 10001 的非 root 用户运行。

## 开发运行

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
PDFMOSAIC_PASSWORD= .venv/bin/python app.py
```

改完代码后同步 `app.py`、`update_check.py`、`templates/`、`assets/` 到 `../fnos/pdfmosaic/app/server/`，
再按 `../fnos/README.md` 重新打包 fpk。
