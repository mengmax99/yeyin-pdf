#!/bin/bash
# Build a Debian/Ubuntu .deb for Yeyin PDF (页隐 PDF) desktop from source (run on Linux).
#
# Prerequisites on the build host (Debian 13 example):
#   sudo apt-get install -y python3-venv python3-tk python3.13-venv libpython3.13 binutils dpkg
#   python3 -m venv .build-venv
#   .build-venv/bin/pip install -r requirements.txt pyinstaller
#   .build-venv/bin/pyinstaller --clean --noconfirm 页隐PDF-v1.6.0.spec      # -> dist/页隐PDF-v1.6.0
#   bash scripts/build_linux_deb.sh                                            # -> dist/yeyin-pdf_<ver>_amd64.deb
#
# Note: the executable is built on the host's glibc, so the package's
# Depends: libc6 (>= X.Y) matches the build host (Debian 13 -> >= 2.38).
set -euo pipefail
export LC_ALL=C.UTF-8

SRC="$(cd "$(dirname "$0")/.." && pwd)"
VER="${VER:-1.6.0}"
ARCH="${ARCH:-amd64}"
BIN="$SRC/dist/页隐PDF-v${VER}"
[ -f "$BIN" ] || BIN="$SRC/dist/yeyin-pdf"
if [ ! -f "$BIN" ]; then
  echo "error: built executable not found (expected $SRC/dist/页隐PDF-v${VER})" >&2
  exit 1
fi
PY="${PY:-$SRC/.build-venv/bin/python}"
OUT="$SRC/dist/yeyin-pdf_${VER}_${ARCH}.deb"

ROOT=$(mktemp -d /tmp/yeyin-deb.XXXXXX)
trap 'rm -rf "$ROOT"' EXIT
PKG=$ROOT/pkg
mkdir -p "$PKG/DEBIAN" "$PKG/opt/yeyin-pdf" "$PKG/usr/bin" "$PKG/usr/share/applications" "$PKG/usr/share/doc/yeyin-pdf"

# main binary + CLI symlink
install -m 755 "$BIN" "$PKG/opt/yeyin-pdf/yeyin-pdf"
ln -sfn /opt/yeyin-pdf/yeyin-pdf "$PKG/usr/bin/yeyin-pdf"

# icons (hicolor, PNG) generated from icon.ico
for s in 16 24 32 48 64 128 256; do
  d="$PKG/usr/share/icons/hicolor/${s}x${s}/apps"; mkdir -p "$d"
  "$PY" - "$SRC/icon.ico" "$d/yeyin-pdf.png" "$s" <<'PY'
import sys
from PIL import Image
src, dst, sz = sys.argv[1], sys.argv[2], int(sys.argv[3])
im = Image.open(src)
try:
    sizes = im.ico.sizes()
    cap = max(sizes, key=lambda t: t[0] * t[1])
    if cap != im.size:
        im.size = cap
    im.load()
    im = im.convert("RGBA")
except Exception:
    im = im.convert("RGBA")
if im.size != (sz, sz):
    im = im.resize((sz, sz), Image.LANCZOS)
im.save(dst, "PNG")
PY
done

# desktop entry
cat > "$PKG/usr/share/applications/yeyin-pdf.desktop" <<'DESK'
[Desktop Entry]
Type=Application
Version=1.0
Name=Yeyin PDF
Name[zh_CN]=页隐 PDF
GenericName=PDF Mosaic & Watermark Tool
GenericName[zh_CN]=PDF 马赛克与去水印工具
Comment=Local-first PDF mosaic, redaction and watermark tool
Comment[zh_CN]=本地处理、不上传互联网的 PDF 打码 / 水印工具
Exec=/opt/yeyin-pdf/yeyin-pdf %f
TryExec=/opt/yeyin-pdf/yeyin-pdf
Icon=yeyin-pdf
Terminal=false
Categories=Graphics;Office;Utility;
Keywords=PDF;mosaic;redact;watermark;马赛克;打码;水印;
MimeType=application/pdf;
StartupNotify=true
StartupWMClass=Tk
DESK
chmod 644 "$PKG/usr/share/applications/yeyin-pdf.desktop"

# docs
install -m 644 "$SRC/LICENSE" "$SRC/THIRD_PARTY_NOTICES.md" "$SRC/README.zh-CN.md" "$PKG/usr/share/doc/yeyin-pdf/"
install -m 644 "$SRC/CHANGELOG.md" "$PKG/usr/share/doc/yeyin-pdf/CHANGELOG.md"
gzip -9n "$PKG/usr/share/doc/yeyin-pdf/CHANGELOG.md"
cat > "$PKG/usr/share/doc/yeyin-pdf/copyright" <<'CPR'
Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: yeyin-pdf
Upstream-Contact: Max-Zzz <mengmax99@users.noreply.github.com>
Source: https://github.com/mengmax99/yeyin-pdf
Comment: Standalone desktop build (PyInstaller) packaged from upstream source.

Files: *
Copyright: 2025-2026 Max-Zzz
License: AGPL-3.0-or-later
 On Debian systems the full text of the GNU Affero General Public License
 version 3 can be found in /usr/share/common-licenses/AGPL-3.
CPR
chmod 644 "$PKG/usr/share/doc/yeyin-pdf/copyright"

# maintainer scripts
cat > "$PKG/DEBIAN/postinst" <<'PI'
#!/bin/sh
set -e
if [ "$1" = "configure" ]; then
  if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor >/dev/null 2>&1 || true
  fi
  if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database -q /usr/share/applications >/dev/null 2>&1 || true
  fi
fi
exit 0
PI
cat > "$PKG/DEBIAN/postrm" <<'PR'
#!/bin/sh
set -e
if [ "$1" = "remove" ] || [ "$1" = "purge" ]; then
  if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor >/dev/null 2>&1 || true
  fi
  if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database -q /usr/share/applications >/dev/null 2>&1 || true
  fi
fi
exit 0
PR
chmod 755 "$PKG/DEBIAN/postinst" "$PKG/DEBIAN/postrm"

SIZE=$(du -sk "$PKG" | cut -f1)
cat > "$PKG/DEBIAN/control" <<CTL
Package: yeyin-pdf
Version: ${VER}
Section: graphics
Priority: optional
Architecture: ${ARCH}
Installed-Size: ${SIZE}
Depends: libc6 (>= 2.38)
Suggests: fonts-noto-cjk
Maintainer: Max-Zzz <mengmax99@users.noreply.github.com>
Homepage: https://github.com/mengmax99/yeyin-pdf
Description: Yeyin PDF - local-first PDF mosaic, redaction and watermark tool
 Yeyin PDF (页隐 PDF) is a desktop tool to pixelate or black out selected
 regions of a PDF and to add text or image watermarks. All processing is
 done locally; files are never uploaded.
 .
 This package installs the standalone desktop application (Tk / X11,
 amd64) built from the upstream source with PyInstaller.
CTL
chmod 644 "$PKG/DEBIAN/control"

# normalize permissions (remote umask is 002)
find "$PKG" -type d -exec chmod 755 {} +
find "$PKG" -type f -exec chmod 644 {} +
chmod 755 "$PKG/opt/yeyin-pdf/yeyin-pdf" "$PKG/DEBIAN/postinst" "$PKG/DEBIAN/postrm"

rm -f "$OUT"
dpkg-deb --build --root-owner-group "$PKG" "$OUT"
echo "BUILT: $OUT ($(stat -c %s "$OUT") bytes)"
