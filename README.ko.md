# Yeyin PDF

**로컬 우선, 검증 가능한 픽셀 아트 PDF 개인정보 보호 도구.**

작성자: [Max-Zzz](https://github.com/mengmax99)

**언어:** [简体中文](README.zh-CN.md) · [English](README.md) · [Français](README.fr.md) · 한국어 · [日本語](README.ja.md)

**GitHub:** [mengmax99/yeyin-pdf](https://github.com/mengmax99/yeyin-pdf)<br>
**Gitee(중국 미러):** [max-zzz99/yeyin-pdf](https://gitee.com/max-zzz99/yeyin-pdf) — 코드, 배포 파일, 릴리스 노트를 동기화하여 중국 본토에서 더 빠르게 내려받을 수 있습니다.

> 이 문서는 간단한 개요입니다. 전체 문서는 [중국어 README](README.zh-CN.md)에 있습니다.
>
> 현재 버전: **1.6.0**

## 개요

Yeyin PDF는 PDF를 공유하기 전에 민감한 정보를 제거하는 로컬 데스크톱·웹 도구입니다. 페이지에서 모자이크 영역을 선택하고, 전화번호·신분증번호·이메일을 자동으로 마스킹하며, 텍스트/이미지 워터마크를 추가하고, 파일을 압축하고, AES-256으로 암호화하여 내보낼 수 있습니다. 모든 처리는 사용자의 컴퓨터나 NAS에서 이루어지며 파일은 클라우드로 전송되지 않습니다.

데스크톱 앱, Docker / Web 서비스, fnOS 패키지는 동일한 렌더링·마스킹 엔진을 사용하므로 어느 플랫폼에서 처리해도 결과가 같습니다.

## 인터페이스 미리보기

데스크톱과 웹의 라이트/다크 테마 스크린샷은 [중국어 README](README.zh-CN.md#界面预览)에서 확인할 수 있습니다.

## 주요 기능

- **모자이크 선택:** 페이지에서 드래그하여 영역을 가립니다. 이동, 삭제, 실행 취소, 현재 페이지/전체 지우기, 한 선택을 모든 페이지에 적용할 수 있습니다.
- **자동 마스킹:** 전화번호, 신분증번호, 이메일 패턴이 내장되어 있고 사용자 정규식을 추가할 수 있습니다. 문자 단위로 위치를 찾으므로 “전화번호:” 같은 라벨은 포함되지 않습니다.
- **텍스트/이미지 워터마크:** 크기, 각도, 불투명도, 색상, 타일링, 간격, 위치, 프리셋을 지원하며 중국어 폰트 3종이 내장되어 NAS에서도 글자가 깨지지 않습니다.
- **압축:** 무손실·균형·강한 압축 3단계와 실시간 예상 크기; 내장 이미지만 다시 압축합니다.
- **암호화 내보내기:** 암호가 걸린 PDF를 열고, AES-256으로 내보내며, 저장 전에 다시 열어 검증합니다.
- **래스터 내보내기:** 150 / 200 / 300 DPI; 마스킹된 텍스트를 픽셀로 구워 복사로 복원할 수 없게 합니다.
- **5개 언어:** 简体中文, English, Français, 한국어, 日本語; 언어를 바꿔도 열린 문서, 페이지, 선택 영역, 설정이 유지됩니다.
- **라이트/다크 테마:** 데스크톱과 웹이 같은 픽셀 아트 팔레트와 레이아웃을 사용합니다.
- **업데이트 확인:** 정보 페이지의 「업데이트 확인」 버튼과 「시작 시 업데이트 확인」 옵션으로 새 버전을 확인합니다. GitHub / Gitee Releases의 공개 정보만 읽으며 파일은 전송하지 않고 자동 확인을 끌 수 있습니다.
- **완전 로컬:** 클라우드 API와 텔레메트리가 없으며, 비밀번호는 메모리에만 있고 디스크나 로그에 기록되지 않습니다.

## 플랫폼

| 플랫폼 | 배포 방식 |
| --- | --- |
| Windows 10 / 11 | 설치 없는 단일 `.exe` 포터블 |
| Linux (x86_64) | Debian 패키지 `yeyin-pdf_1.6.0_amd64.deb` (Debian 13+ / Ubuntu 24.04+, X11) |
| Docker / Web | Docker Compose; 브라우저에서 포트 8760 접속 |
| fnOS | 앱 센터에서 `.fpk` 설치 |
| 소스 실행 | 데스크톱 Python 3.10+, 웹 서비스 Python 3.13 |

## 다운로드

**GitHub Releases(국제)**
<https://github.com/mengmax99/yeyin-pdf/releases>

**Gitee Releases(중국 미러)**
<https://gitee.com/max-zzz99/yeyin-pdf/releases>

Gitee에서는 Windows 빌드, Linux 빌드, fnOS 패키지를 제공합니다. Docker 오프라인 이미지는 Gitee 첨부 파일 한도 100 MB를 초과하므로 GitHub Releases에서만 내려받을 수 있습니다.

- `YeyinPDF-v1.6.0.exe` — Windows 포터블, 더블클릭으로 실행.
- `yeyin-pdf_1.6.0_amd64.deb` — Linux 데스크톱 버전 (x86_64, Debian 13+ / Ubuntu 24.04+).
- `pdfmosaic.fpk` — fnOS 패키지.
- `pdfmosaic-1.6.0-docker.tar.gz` — GitHub Releases 전용.

## 빠른 시작

### Windows

1. `YeyinPDF-v1.6.0.exe`를 내려받습니다.
2. 더블클릭합니다. Python 설치가 필요 없습니다.
3. 첫 실행 시 SmartScreen이 나타나면 “추가 정보 → 실행”을 선택합니다.
4. 테마와 언어 설정은 `%APPDATA%\YeYinPDF\`에 저장됩니다.

### Linux(.deb)

Debian 13(trixie) 계열 또는 Ubuntu 24.04 이상의 x86_64 데스크톱 환경용입니다(glibc 2.38 이상, X11 세션 필요).

```bash
sudo apt install ./yeyin-pdf_1.6.0_amd64.deb
```

앱 메뉴의 “Yeyin PDF”로 실행하거나 터미널에서 `yeyin-pdf 파일.pdf`를 실행합니다. 로그인 암호는 필요 없으며, PDF 암호는 암호화된 PDF를 열거나 “출력 암호화”를 켤 때만 사용됩니다. 제거는 `sudo apt remove yeyin-pdf`입니다. Debian 12, Ubuntu 22.04 같은 이전 배포판에서는 Docker / Web 버전이나 소스 실행을 사용하세요. 현재 amd64만 제공하며, arm64는 arm64 환경(또는 QEMU 사용자 모드 에뮬레이션)에서 빌드해야 합니다([중국어 README](README.zh-CN.md#构建)의 “构建” 참고).

### Docker / Web

```powershell
cd web
docker compose up -d --build
```

미리 만든 이미지나 오프라인 이미지를 사용할 수도 있습니다:

```powershell
docker compose -f docker-compose.pull.yml up -d

# 오프라인 이미지
docker load -i pdfmosaic-1.6.0-docker.tar.gz
cd web
$env:PDFMOSAIC_IMAGE="pdf-mosaic-tool:1.6.0"
$env:PDFMOSAIC_PULL_POLICY="never"
docker compose -f docker-compose.pull.yml up -d
```

<http://localhost:8760>을 엽니다. `PDFMOSAIC_PORT`로 호스트 포트를 바꾸고 `PDFMOSAIC_PASSWORD`로 로그인 암호를 설정할 수 있습니다. 중국 본토에서는 `crpi-5sck4bz4mp304mpj.cn-hangzhou.personal.cr.aliyuncs.com/mengmax99/pdf-mosaic-tool:1.6.0` 또는 오프라인 패키지를 사용하십시오. 세 레지스트리 모두 공개되어 있으며 linux/amd64와 linux/arm64용 `1.6.0` / `latest`를 제공합니다: GHCR, Alibaba Cloud ACR, Docker Hub(`docker.io/mengmax99/pdf-mosaic-tool`). macOS에서는 Docker Desktop(Apple Silicon 또는 Intel)을 설치하고 같은 명령을 사용합니다. 멀티 아키텍처 이미지가 arm64/amd64를 자동 선택합니다.

### fnOS

`pdfmosaic.fpk`를 앱 센터 → 수동 설치에서 업로드합니다. 서비스 포트는 8760입니다.

### 소스에서 실행

```powershell
pip install -r requirements.txt
python pdf_mosaic_tool.py
```

## 보안 및 개인정보

- PDF 파싱, 렌더링, 내보내기는 로컬 또는 사용자의 NAS에서만 수행됩니다.
- 텔레메트리와 클라우드 업로드 지점이 없습니다.
- 열기/내보내기 비밀번호는 메모리에만 유지됩니다.
- AES-256 내보내기는 파일을 쓰기 전에 다시 열어 검증합니다.
- 마스킹된 텍스트는 래스터화되어 출력 PDF에서 텍스트를 복사해도 복원되지 않습니다.

## 빌드

전체 빌드 방법은 [중국어 README](README.zh-CN.md#构建)에 있습니다. 요약:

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

Linux `.deb`는 Linux에서만 빌드할 수 있습니다(PyInstaller는 크로스 컴파일 미지원). `pyinstaller --clean --noconfirm 页隐PDF-v1.6.0.spec` 실행 후 `bash scripts/build_linux_deb.sh`를 실행하며, 자세한 내용은 [중국어 README](README.zh-CN.md#构建)에 있습니다.

## 기여

버그와 제안은 [GitHub Issues](https://github.com/mengmax99/yeyin-pdf/issues) 또는 [Gitee Issues](https://gitee.com/max-zzz99/yeyin-pdf/issues)에 남겨 주세요. 큰 변경 전에는 먼저 이슈를 열어 주세요.

## 후원

자발적 후원은 개발과 테스트를 지원합니다. WeChat Pay, Alipay, Afdian QR 코드는 [중국어 README](README.zh-CN.md#赞助)에 있습니다. 후원은 상용 라이선스나 우선 지원을 의미하지 않습니다.

## 라이선스

AGPL-3.0. PDF 엔진 PyMuPDF는 AGPL-3.0이며, 폐쇄형 상용 제품에는 Artifex의 상용 라이선스가 필요합니다. [LICENSE](LICENSE)와 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)를 참고하세요.
