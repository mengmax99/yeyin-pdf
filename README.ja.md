# Yeyin PDF

**ローカル優先・検証可能なピクセルアート PDF プライバシーツール。**

作者：[Max-Zzz](https://github.com/mengmax99)

**言語：** [简体中文](README.zh-CN.md) · [English](README.md) · [Français](README.fr.md) · [한국어](README.ko.md) · 日本語

**GitHub：** [mengmax99/yeyin-pdf](https://github.com/mengmax99/yeyin-pdf)<br>
**Gitee（中国ミラー）：** [max-zzz99/yeyin-pdf](https://gitee.com/max-zzz99/yeyin-pdf) — コード、配布ファイル、リリースノートを同期し、中国本土でのダウンロードを高速化しています。

> このページは簡易概要です。完全なドキュメントは[中国語 README](README.zh-CN.md)にあります。
>
> 現在のバージョン：**1.6.0**

## 概要

Yeyin PDF は、PDF を共有する前に機密情報を除去するためのローカルデスクトップ／Web ツールです。ページ上でのモザイク範囲選択、電話番号・身分証番号・メールアドレスの自動マスキング、テキスト／画像ウォーターマーク、圧縮、AES-256 暗号化エクスポートに対応します。処理はすべて自分の PC または NAS 上で行われ、ファイルがクラウドへ送信されることはありません。

デスクトップ版、Docker / Web 版、fnOS パッケージは同じレンダリング／マスキングエンジンを共有しており、どのプラットフォームで処理しても結果は同じです。

## インターフェース

デスクトップ版と Web 版のライト／ダークテーマのスクリーンショットは[中国語 README](README.zh-CN.md#界面预览)をご覧ください。

## 主な機能

- **モザイク選択：** ページ上をドラッグして範囲を隠します。移動、削除、元に戻す、現在ページ／全ページの消去、選択範囲を全ページへ適用が可能です。
- **自動マスキング：** 電話番号、身分証番号、メールのパターンを内蔵し、カスタム正規表現も利用できます。文字単位で位置を特定するため、「電話番号：」などのラベルは含まれません。
- **テキスト／画像ウォーターマーク：** サイズ、角度、不透明度、色、タイル、間隔、位置、プリセットに対応。中国語フォントを 3 種類内蔵し、NAS でも文字化けしません。
- **圧縮：** 可逆・バランス・強力の 3 段階とリアルタイム推定。埋め込み画像のみを再圧縮します。
- **暗号化エクスポート：** パスワード付き PDF を開き、AES-256 で書き出し、保存前に再度開いて検証します。
- **ラスタライズ書き出し：** 150 / 200 / 300 DPI。マスキングされた文字をピクセルに焼き込み、コピーで復元できないようにします。
- **5 言語：** 简体中文、English、Français、한국어、日本語。言語を切り替えても、開いている文書、ページ、選択範囲、設定は保持されます。
- **ライト／ダークテーマ：** デスクトップ版と Web 版が同じピクセルアートの配色とレイアウトを使用します。
- **更新確認：** 「このアプリについて」ページの「更新を確認」ボタンと「起動時に更新を確認」オプションで新バージョンを確認できます。GitHub / Gitee Releases の公開情報のみを読み取り、ファイルは送信しません。自動確認はオフにできます。
- **完全ローカル：** クラウド API もテレメトリもありません。パスワードはメモリ内だけに保持し、ディスクやログには書き込みません。

## 対応プラットフォーム

| プラットフォーム | 配布方法 |
| --- | --- |
| Windows 10 / 11 | インストール不要の単一 `.exe` ポータブル版 |
| Linux (x86_64) | Debian パッケージ `yeyin-pdf_1.6.0_amd64.deb`（Debian 13+ / Ubuntu 24.04+、X11） |
| Docker / Web | Docker Compose。ブラウザーでポート 8760 にアクセス |
| fnOS | アプリセンターから `.fpk` をインストール |
| ソース実行 | デスクトップ版 Python 3.10+、Web サービス Python 3.13 |

## ダウンロード

**GitHub Releases（国際）**
<https://github.com/mengmax99/yeyin-pdf/releases>

**Gitee Releases（中国ミラー）**
<https://gitee.com/max-zzz99/yeyin-pdf/releases>

Gitee では Windows 版、Linux 版、fnOS パッケージを提供します。Docker オフラインイメージは Gitee の添付ファイル上限 100 MB を超えるため、GitHub Releases からのみダウンロードできます。

- `YeyinPDF-v1.6.0.exe` — Windows ポータブル版。ダブルクリックで起動。
- `yeyin-pdf_1.6.0_amd64.deb` — Linux デスクトップ版（x86_64、Debian 13+ / Ubuntu 24.04+）。
- `pdfmosaic.fpk` — fnOS パッケージ。
- `pdfmosaic-1.6.0-docker.tar.gz` — GitHub Releases のみ。

## クイックスタート

### Windows

1. `YeyinPDF-v1.6.0.exe` をダウンロードします。
2. ダブルクリックで起動します。Python のインストールは不要です。
3. 初回起動時に SmartScreen が表示されたら、「詳細情報 → 実行」を選択します。
4. テーマと言語の設定は `%APPDATA%\YeYinPDF\` に保存されます。

### Linux（.deb）

Debian 13（trixie）系または Ubuntu 24.04 以降の x86_64 デスクトップ環境向けです（glibc 2.38 以上と X11 セッションが必要）。

```bash
sudo apt install ./yeyin-pdf_1.6.0_amd64.deb
```

アプリケーションメニューの「Yeyin PDF」から起動するか、ターミナルで `yeyin-pdf ファイル.pdf` を実行します。ログイン用のパスワードは不要で、PDF のパスワードは暗号化された PDF を開くときや「出力を暗号化」を有効にしたときだけ使用します。アンインストールは `sudo apt remove yeyin-pdf` です。Debian 12 や Ubuntu 22.04 などの古いディストリビューションでは Docker / Web 版またはソース実行を使用してください。現時点では amd64 のみ提供しています。arm64 は arm64 環境（または QEMU ユーザーモードエミュレーション）でビルドしてください（[中国語 README](README.zh-CN.md#构建)の「构建」を参照）。

### Docker / Web

```powershell
cd web
docker compose up -d --build
```

ビルド済みイメージやオフラインイメージも使用できます：

```powershell
docker compose -f docker-compose.pull.yml up -d

# オフラインイメージ
docker load -i pdfmosaic-1.6.0-docker.tar.gz
cd web
$env:PDFMOSAIC_IMAGE="pdf-mosaic-tool:1.6.0"
$env:PDFMOSAIC_PULL_POLICY="never"
docker compose -f docker-compose.pull.yml up -d
```

<http://localhost:8760> を開きます。`PDFMOSAIC_PORT` でホスト側ポートを変更でき、`PDFMOSAIC_PASSWORD` でログインパスワードを設定できます。中国本土では `crpi-5sck4bz4mp304mpj.cn-hangzhou.personal.cr.aliyuncs.com/mengmax99/pdf-mosaic-tool:1.6.0` またはオフラインパッケージを使用してください。3 つのレジストリはいずれも公開されており、linux/amd64 と linux/arm64 向けに `1.6.0` / `latest` を提供しています：GHCR、Alibaba Cloud ACR、Docker Hub（`docker.io/mengmax99/pdf-mosaic-tool`）。macOS では Docker Desktop（Apple Silicon / Intel）をインストールし、同じコマンドを使用します。マルチアーキテクチャイメージが arm64 / amd64 を自動選択します。

### fnOS

`pdfmosaic.fpk` をアプリセンター → 手動インストールでアップロードします。サービスポートは 8760 です。

### ソースから実行

```powershell
pip install -r requirements.txt
python pdf_mosaic_tool.py
```

## セキュリティとプライバシー

- PDF の解析、レンダリング、書き出しはローカルまたは自分の NAS 上でのみ行われます。
- テレメトリやクラウドへのアップロード先はありません。
- 開くとき／書き出すときのパスワードはメモリ内だけに保持されます。
- AES-256 の書き出しは、ファイルを保存する前に再度開いて検証します。
- マスキングされた文字はラスタライズされるため、出力 PDF からテキストをコピーしても復元できません。

## ビルド

詳しいビルド手順は[中国語 README](README.zh-CN.md#构建)にあります。概要：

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

Linux の `.deb` は Linux 上でのみビルドできます（PyInstaller はクロスコンパイル非対応）。`pyinstaller --clean --noconfirm 页隐PDF-v1.6.0.spec` の後、`bash scripts/build_linux_deb.sh` を実行します。詳しくは[中国語 README](README.zh-CN.md#构建)をご覧ください。

## コントリビューション

バグや提案は [GitHub Issues](https://github.com/mengmax99/yeyin-pdf/issues) または [Gitee Issues](https://gitee.com/max-zzz99/yeyin-pdf/issues) へお寄せください。大きな変更の前には Issue を作成してください。

## スポンサー

任意のスポンサーは開発とテストを支えます。WeChat Pay、Alipay、Afdian の QR コードは[中国語 README](README.zh-CN.md#赞助)にあります。スポンサーは商用ライセンスや優先サポートを意味しません。

## ライセンス

AGPL-3.0。PDF エンジンの PyMuPDF は AGPL-3.0 であり、クローズドソースの商用利用には Artifex の商用ライセンスが必要です。[LICENSE](LICENSE) と [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) を参照してください。
