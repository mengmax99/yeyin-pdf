from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
BG = (26, 28, 44, 255)
PAPER = (244, 244, 244, 255)
ACC = (239, 125, 87, 255)
ACC_L = (255, 205, 117, 255)
DARK = (11, 12, 22, 255)


def render(with_bg=True):
    im = Image.new("RGBA", (32, 32), BG if with_bg else (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def R(x, y, w, h, c):
        if w > 0 and h > 0:
            d.rectangle([x, y, x + w - 1, y + h - 1], fill=c)

    R(9, 2, 18, 24, PAPER)
    R(13, 3, 12, 3, ACC)
    R(4, 5, 20, 25, DARK)
    for y in range(6, 30):
        if y < 11:
            R(5, y, 13 + (y - 6), 1, ACC)
            R(18 + (y - 6), y, 5 - (y - 6), 1, ACC_L)
        else:
            R(5, y, 18, 1, ACC)
    R(9, 11, 12, 3, DARK)
    for i in range(4):
        R(18 - 3 * i, 14 + 3 * i, 3, 3, DARK)
    R(8, 23, 12, 3, DARK)
    return im


def resized(im, n):
    return im.resize((n, n), Image.LANCZOS if n >= 64 else Image.NEAREST)


SVG_BODY = """  <rect x="9" y="2" width="18" height="24" fill="{paper}" stroke="{line}" stroke-width="1"/>
  <rect x="13" y="3" width="12" height="3" fill="{page}"/>
  <rect x="4" y="5" width="20" height="25" fill="{z}"/>
  <path d="M5 6H18V7H19V8H20V9H21V10H22V11H23V30H5Z" fill="{page}"/>
  <path d="M18 6H23V11L22 10L21 9L20 8L19 7Z" fill="{fold}"/>
  <g fill="{z}">
    <rect x="9" y="11" width="12" height="3"/>
    <rect x="18" y="14" width="3" height="3"/>
    <rect x="15" y="17" width="3" height="3"/>
    <rect x="12" y="20" width="3" height="3"/>
    <rect x="9" y="23" width="3" height="3"/>
    <rect x="8" y="23" width="12" height="3"/>
  </g>"""


def svg(bg=None, paper="#f4f4f4", page="#ef7d57", fold="#ffcd75",
        z="#0b0c16", line="#0b0c16"):
    head = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" '
            'width="64" height="64">')
    bgrect = f'\n  <rect width="32" height="32" fill="{bg}"/>' if bg else ""
    return (head + bgrect + "\n" +
            SVG_BODY.format(paper=paper, page=page, fold=fold, z=z,
                            line=line) + "\n</svg>\n")


base = render(True)
marks = {
    ROOT / "docs/logo.svg": svg(
        bg="#1a1c2c", paper="#f4f4f4", page="#ef7d57", fold="#ffcd75",
        z="#0b0c16", line="#0b0c16"),
    ROOT / "web/assets/brand/mark.svg": svg(
        paper="#f4f4f4", page="#ef7d57", fold="#ffcd75", z="#0b0c16",
        line="#0b0c16"),
    ROOT / "docs/logo-mark-dark.svg": svg(
        paper="#fffdf8", page="#d45d35", fold="#ffcd75", z="#0b0c16",
        line="#3b3328"),
}
for path, text in marks.items():
    path.write_text(text, encoding="utf-8")

png_targets = [
    (ROOT / "fnos/pdfmosaic/ICON.PNG", 64),
    (ROOT / "fnos/pdfmosaic/ICON_256.PNG", 256),
    (ROOT / "fnos/pdfmosaic/app/ui/images/icon_64.png", 64),
    (ROOT / "fnos/pdfmosaic/app/ui/images/icon_256.png", 256),
    (ROOT / "docs/logo-256.png", 256),
]
for path, n in png_targets:
    resized(base, n).save(path)

sizes = [16, 24, 32, 48, 64, 128]
resized(base, 256).save(
    ROOT / "icon.ico", format="ICO",
    append_images=[resized(base, s) for s in sizes])

preview = Image.new("RGBA", (16 + 24 + 32 + 48 + 64 + 40, 64), (26, 28, 44, 255))
x = 0
for n in (16, 24, 32, 48, 64):
    preview.paste(resized(base, n), (x, (64 - n) // 2), resized(base, n))
    x += n + 8
preview.save(ROOT / "_icon_preview.png")
print("generated")
