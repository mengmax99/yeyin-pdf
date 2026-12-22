#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""页隐 PDF — 马赛克、水印、压缩与加密工具

导入 PDF → 在页面上拖动框选区域打马赛克 → 设置文字/图片水印 → 导出 PDF。
导出时整页栅格化，马赛克区域内的文字被真正烧掉，无法复制还原。
"""

import io
import json
import os
import queue
import re
import sys
import threading
import time
import traceback
from dataclasses import dataclass

import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox, simpledialog, ttk

import pymupdf
from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageTk

import pixel_theme
import desktop_i18n as i18n
import update_check

try:
    from pypdf import PdfReader, PdfWriter
except Exception:
    PdfReader = None
    PdfWriter = None

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
except Exception:
    DND_FILES = None
    TkinterDnD = None

APP_TITLE = "页隐 PDF"
APP_VERSION = "1.6.0"
APP_AUTHOR = "Max-Zzz"
PREVIEW_LONG_EDGE = 1400
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FONT_ASSETS = {
    "sans": "NotoSansSC-Regular.otf",
    "serif": "NotoSerifSC-Regular.otf",
    "bold": "NotoSansSC-Bold.otf",
}
FONT_CHOICES = [("黑体", "sans"), ("宋体", "serif"), ("粗黑体", "bold")]
POSITION_CHOICES = [("center", "居中"), ("tl", "左上"), ("tr", "右上"),
                    ("bl", "左下"), ("br", "右下")]
POSITION_KEYS = {key for key, _label in POSITION_CHOICES}
POSITION_LABELS = {key: label for key, label in POSITION_CHOICES}
POSITION_ALIASES = {label: key for key, label in POSITION_CHOICES}

FONT_CANDIDATES = [
    os.path.join(BASE_DIR, "assets", "NotoSansSC-Regular.otf"),
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
    r"C:\Windows\Fonts\arial.ttf",
]


@dataclass
class Watermark:
    mode: str = "text"          # text / image
    text: str = ""
    size_pct: float = 12.0      # 字号，页高的百分比
    angle: float = 30.0
    color: str = "#808080"
    opacity: float = 0.30
    tile: bool = False
    tile_spacing: float = 50.0   # 平铺间距，瓦片高度的百分比
    font: str = "sans"           # sans / serif / bold
    position: str = "center"     # center / tl / tr / bl / br
    image_path: str = ""
    img_scale: float = 40.0     # 图片水印宽度，页宽的百分比


PRESET_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "presets.json")


def load_presets():
    try:
        with open(PRESET_PATH, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_presets(presets):
    try:
        with open(PRESET_PATH, "w", encoding="utf-8") as f:
            json.dump(presets, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def load_font(size, key="sans"):
    name = FONT_ASSETS.get(key, FONT_ASSETS["sans"])
    paths = [os.path.join(BASE_DIR, "assets", name)] + FONT_CANDIDATES
    for path in paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def parse_color(value):
    try:
        return ImageColor.getrgb(value.strip())
    except Exception:
        return (128, 128, 128)


def pixelate_region(img, rect_norm, strength):
    """对归一化矩形区域打马赛克。块大小按图像宽度取比例，预览和导出结果一致。"""
    w, h = img.size
    x0, x1 = sorted((rect_norm[0], rect_norm[2]))
    y0, y1 = sorted((rect_norm[1], rect_norm[3]))
    x0 = max(0, min(w - 1, int(x0 * w)))
    x1 = max(x0 + 1, min(w, int(x1 * w)))
    y0 = max(0, min(h - 1, int(y0 * h)))
    y1 = max(y0 + 1, min(h, int(y1 * h)))
    block = max(3, int(w * strength / 1000.0))
    crop = img.crop((x0, y0, x1, y1))
    cw, ch = crop.size
    small = crop.resize((max(1, cw // block), max(1, ch // block)), Image.BILINEAR)
    img.paste(small.resize((cw, ch), Image.NEAREST), (x0, y0))


def _text_tile(wm, page_h):
    size_px = max(8, int(page_h * wm.size_pct / 100.0))
    font = load_font(size_px, wm.font)
    bbox = font.getbbox(wm.text)
    tw, th = max(1, bbox[2] - bbox[0]), max(1, bbox[3] - bbox[1])
    pad = max(4, int(size_px * 0.2))
    tile = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(tile)
    r, g, b = parse_color(wm.color)
    draw.text((pad - bbox[0], pad - bbox[1]), wm.text, font=font, fill=(r, g, b, 255))
    if abs(wm.angle) > 0.1:
        tile = tile.rotate(wm.angle, expand=True, resample=Image.BICUBIC)
    alpha = tile.getchannel("A").point(lambda v: int(v * max(0.0, min(1.0, wm.opacity))))
    tile.putalpha(alpha)
    return tile


def _position_key(value):
    if value in POSITION_KEYS:
        return value
    return POSITION_ALIASES.get(value, "center")


def _wm_xy(img_w, img_h, wm_w, wm_h, position):
    margin = max(12, img_w // 80)
    key = _position_key(position)
    if key == "tl":
        return margin, margin
    if key == "tr":
        return img_w - wm_w - margin, margin
    if key == "bl":
        return margin, img_h - wm_h - margin
    if key == "br":
        return img_w - wm_w - margin, img_h - wm_h - margin
    return (img_w - wm_w) // 2, (img_h - wm_h) // 2


def _tile_positions(total, tile_len, step, stagger=False):
    """从左上角起铺瓦片，奇数行错开半格；边缘瓦片允许被页面裁切。"""
    step = max(1, int(step))
    positions = []
    x = -(step // 2) if stagger else 0
    while x < total:
        if x + tile_len > 0:
            positions.append(x)
        x += step
    return positions


def apply_watermark(img, wm):
    if wm.mode == "text":
        if not wm.text.strip():
            return img
        w, h = img.size
        tile = _text_tile(wm, h)
        if wm.tile:
            spacing = max(0.0, min(200.0, float(wm.tile_spacing)))
            gap = max(0, int(tile.height * spacing / 100.0))
            sx, sy = tile.width + gap, tile.height + gap
            ys = _tile_positions(h, tile.height, sy)
            for row, y in enumerate(ys):
                for x in _tile_positions(w, tile.width, sx, stagger=bool(row % 2)):
                    img.paste(tile, (x, y), tile)
        else:
            img.paste(tile, _wm_xy(w, h, tile.width, tile.height, wm.position), tile)
    elif wm.mode == "image":
        if not wm.image_path or not os.path.exists(wm.image_path):
            return img
        try:
            wm_img = Image.open(wm.image_path).convert("RGBA")
        except Exception:
            return img
        w, h = img.size
        target_w = max(16, int(w * wm.img_scale / 100.0))
        ratio = target_w / wm_img.width
        wm_img = wm_img.resize((target_w, max(1, int(wm_img.height * ratio))), Image.LANCZOS)
        alpha = wm_img.getchannel("A").point(lambda v: int(v * max(0.0, min(1.0, wm.opacity))))
        wm_img.putalpha(alpha)
        img.paste(wm_img, _wm_xy(w, h, wm_img.width, wm_img.height, wm.position), wm_img)
    return img


def render_preview(page):
    rect = page.rect
    zoom = PREVIEW_LONG_EDGE / max(rect.width, rect.height)
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


COMPRESS_LEVELS = {
    "lossless": None,
    "balanced": dict(dpi_threshold=144, dpi_target=96, quality=80),
    "strong": dict(dpi_threshold=96, dpi_target=72, quality=65),
}

COMPRESS_CHOICES = [("lossless", "无损压缩"), ("balanced", "平衡压缩"),
                    ("strong", "强力压缩")]
COMPRESS_LABELS = {key: label for key, label in COMPRESS_CHOICES}
COMPRESS_ALIASES = {label: key for key, label in COMPRESS_CHOICES}

REDACT_PRESETS = [
    ("phone", "手机号", r"(?<!\d)1[3-9]\d{9}(?!\d)"),
    ("id", "身份证号", r"(?<!\d)\d{17}[\dXx](?!\d)"),
    ("email", "邮箱", r"[\w.+-]+@[\w-]+\.[\w.]+"),
]
REDACT_BY_KEY = {key: (label, pattern) for key, label, pattern in REDACT_PRESETS}


def compress_bytes(pdf_bytes, level):
    """返回压缩后的 PDF bytes。文字保持矢量，只重压缩内嵌图片。"""
    doc = pymupdf.open("pdf", pdf_bytes)
    if doc.needs_pass:
        doc.close()
        raise ValueError(i18n.t("该 PDF 已加密，请先用密码打开后再压缩。"))
    try:
        params = COMPRESS_LEVELS.get(level)
        if params:
            try:
                doc.rewrite_images(**params)
            except Exception:
                pass
        try:
            doc.subset_fonts()
        except Exception:
            pass
        out = io.BytesIO()
        doc.save(out, garbage=4, deflate=True, clean=True)
        result = out.getvalue()
        return result if len(result) < len(pdf_bytes) else pdf_bytes
    finally:
        doc.close()


def compress_document(src_doc, level):
    return compress_bytes(src_doc.tobytes(), level)


def doc_has_images(doc):
    try:
        return any(page.get_images(full=True) for page in doc)
    except Exception:
        return False


def find_pattern_rects(doc, pattern):
    """按正则搜索所有页面，返回 {页码: [归一化显示坐标矩形]}。"""
    try:
        rx = re.compile(pattern)
    except re.error as exc:
        raise ValueError(i18n.t("正则表达式无效：{exc}").format(exc=exc)) from exc
    hits = {}
    for pno in range(doc.page_count):
        page = doc[pno]
        try:
            raw = page.get_text("rawdict")
        except Exception:
            continue
        pr = page.rect
        items = []
        for block in raw.get("blocks", []):
            if block.get("type") != 0:
                continue
            for line in block.get("lines", []):
                chars, boxes = [], []
                for span in line.get("spans", []):
                    for ch in span.get("chars", []):
                        c = ch.get("c", "")
                        bbox = ch.get("bbox")
                        if not c or bbox is None:
                            continue
                        chars.append(c)
                        boxes.append(pymupdf.Rect(bbox))
                if not chars:
                    continue
                text = "".join(chars)
                for match in rx.finditer(text):
                    if match.start() == match.end():
                        continue
                    rect = boxes[match.start()]
                    for i in range(match.start() + 1, match.end()):
                        rect |= boxes[i]
                    rr = rect * page.rotation_matrix
                    x0 = max(0.0, min(1.0, (rr.x0 - pr.x0) / pr.width))
                    y0 = max(0.0, min(1.0, (rr.y0 - pr.y0) / pr.height))
                    x1 = max(0.0, min(1.0, (rr.x1 - pr.x0) / pr.width))
                    y1 = max(0.0, min(1.0, (rr.y1 - pr.y0) / pr.height))
                    if x1 - x0 > 0.001 and y1 - y0 > 0.001:
                        items.append((x0, y0, x1, y1))
        if items:
            hits[pno] = items
    return hits


def render_thumb(pdf_bytes, page_idx=0, box=(220, 170)):
    try:
        doc = pymupdf.open("pdf", pdf_bytes)
    except Exception:
        return None
    try:
        page = doc[max(0, min(doc.page_count - 1, page_idx))]
        rect = page.rect
        zoom = 360.0 / max(rect.width, rect.height)
        pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    except Exception:
        return None
    finally:
        doc.close()
    img.thumbnail(box, Image.LANCZOS)
    return img


class PdfPasswordRequired(Exception):
    pass


class PdfWrongPassword(Exception):
    pass


def decrypt_pdf_bytes(data, password=None):
    """用 pypdf 解密，返回解密后的 PDF bytes；未加密则原样返回。"""
    if PdfReader is None:
        return data
    try:
        reader = PdfReader(io.BytesIO(data))
    except Exception:
        return data
    if not getattr(reader, "is_encrypted", False):
        return data
    if password is None:
        if not reader.decrypt(""):
            raise PdfPasswordRequired()
    else:
        if not reader.decrypt(password):
            raise PdfWrongPassword()
    out = io.BytesIO()
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    writer.write(out)
    return out.getvalue()


def encrypt_pdf_bytes(data, password):
    """用 pypdf 以 AES-256 加密 PDF bytes。"""
    if PdfReader is None or PdfWriter is None:
        raise ValueError(i18n.t("缺少 pypdf 库，无法加密输出"))
    reader = PdfReader(io.BytesIO(data))
    if reader.is_encrypted:
        raise ValueError(i18n.t("内部错误：输出文件不应已加密"))
    writer = PdfWriter(clone_from=reader)
    writer.encrypt(user_password=password, owner_password=password,
                   algorithm="AES-256")
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def validate_pdf_data(data, password=None):
    """回读校验：可解密、有页面、首页可渲染，防止写出损坏文件。"""
    if PdfReader is None:
        return
    reader = PdfReader(io.BytesIO(data))
    if reader.is_encrypted:
        if not password or not reader.decrypt(password):
            raise ValueError(i18n.t("校验失败：生成的加密 PDF 无法用设定密码打开"))
    try:
        total = len(reader.pages)
    except Exception as exc:
        raise ValueError(
            i18n.t("校验失败：生成的 PDF 无法读取（{exc}）").format(exc=exc)) from exc
    if total == 0:
        raise ValueError(i18n.t("校验失败：生成的 PDF 没有页面"))
    plain = data
    if reader.is_encrypted:
        out = io.BytesIO()
        writer = PdfWriter()
        writer.add_page(reader.pages[0])
        writer.write(out)
        plain = out.getvalue()
    doc = pymupdf.open("pdf", plain)
    try:
        if doc.page_count < 1:
            raise ValueError(i18n.t("校验失败：生成的 PDF 没有页面"))
        doc[0].get_pixmap(matrix=pymupdf.Matrix(0.5, 0.5))
    finally:
        doc.close()


def finalize_pdf_output(tmp_path, final_path, password=None):
    """校验（并按需加密）临时输出，通过后才替换为正式文件。"""
    with open(tmp_path, "rb") as f:
        data = f.read()
    if password:
        data = encrypt_pdf_bytes(data, password)
    validate_pdf_data(data, password)
    if password:
        with open(tmp_path, "wb") as f:
            f.write(data)
    os.replace(tmp_path, final_path)


def fmt_size(n):
    if not n:
        return "0 KB"
    if n < 1024 * 1024:
        return f"{n / 1024:.0f} KB"
    return f"{n / 1024 / 1024:.1f} MB"


def export_pdf(doc, page_rects, wm, strength, dpi, out_path, progress=None):
    out = pymupdf.open()
    try:
        total = doc.page_count
        for i in range(total):
            page = doc[i]
            zoom = dpi / 72.0
            pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
            img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            for rect in page_rects.get(i, []):
                pixelate_region(img, rect, strength)
            apply_watermark(img, wm)
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            new_page = out.new_page(width=pix.width * 72.0 / dpi, height=pix.height * 72.0 / dpi)
            new_page.insert_image(new_page.rect, stream=buf.getvalue())
            if progress:
                progress(i + 1, total)
        out.save(out_path, deflate=True)
    finally:
        out.close()


class App:
    def __init__(self, root):
        self.root = root
        self._canvas_bg = pixel_theme.STAGE
        self._shadow_a = pixel_theme.BORDER_DARK
        self._shadow_b = pixel_theme.PANEL
        self._hint_color = pixel_theme.MUTED
        root.title("%s · v%s · by %s" % (APP_TITLE, APP_VERSION, APP_AUTHOR))
        root.geometry("1280x870")
        root.minsize(980, 660)
        root.report_callback_exception = self._on_error

        self.doc = None
        self.source_path = None
        self._source_password = None
        self.page_idx = 0
        self.rects = {}
        self._preview_cache = {}
        self._photo = None
        self._disp = (0, 0, 0, 0)
        self._rubber = None
        self._drag_start = None
        self._refresh_after = None
        self.selected_rect = None
        self._moving = None
        self._rect_items = []
        self._doc_version = 0
        self._compress_after = None
        self._estimate_token = None
        self._estimate_queue = queue.Queue()
        self._estimate_polling = False
        self._compress_cache = None
        self._has_images = None
        self._has_images_version = -1
        self._compress_thumb = None
        self._font_key = "sans"
        self._position_key = "center"
        self._redact_key = "phone"
        self._compress_key = "balanced"
        self._compress_state = None
        self._i18n_updating = False
        self._status = ("就绪", {})
        self._author_shown = True
        self._tagline_shown = True
        self._update_queue = queue.Queue()
        self._update_checking = False
        self._update_polling = False

        self._build_ui()
        self._bind_traces()
        self.root.bind("<Delete>", self._on_delete_key)
        self.root.bind("<Control-o>", lambda e: self.open_pdf())
        self.root.bind("<Control-s>", lambda e: self.export_pdf())
        self.root.bind("<Control-Left>", lambda e: self.goto(self.page_idx - 1))
        self.root.bind("<Control-Right>", lambda e: self.goto(self.page_idx + 1))
        self.root.bind("<Control-Home>", lambda e: self.goto(0))
        self.root.bind("<Control-End>", lambda e: self.goto(10 ** 9))
        self._sync_mode()
        self._update_color_chip()

        i18n.capture(self.root)
        for widget in (self.lbl_page, self.lbl_image, self.compress_info):
            if hasattr(widget, "_i18n_key"):
                del widget._i18n_key
        self.apply_language()
        self.root.after(3000, self._auto_check_update)

    # ---------- UI ----------

    def _build_ui(self):
        header_bg = tk.Frame(self.root, bg=pixel_theme.PANEL)
        header_bg.pack(side="top", fill="x")
        header = tk.Frame(header_bg, bg=pixel_theme.PANEL)
        header.pack(fill="x", padx=14, pady=6)

        self.logo_canvas = pixel_theme.pixel_mark(header, 34)
        self.logo_canvas.configure(bg=pixel_theme.PANEL)
        self.logo_canvas.pack(side="left", padx=(0, 10))

        title_box = tk.Frame(header, bg=pixel_theme.PANEL)
        title_box.pack(side="left")
        title_row = tk.Frame(title_box, bg=pixel_theme.PANEL)
        title_row.pack(anchor="w")
        tk.Label(title_row, text="页隐", bg=pixel_theme.PANEL,
                 fg=pixel_theme.ACCENT_LIGHT, bd=0, padx=0, pady=0,
                 font=pixel_theme.font("brand")).pack(side="left")
        tk.Label(title_row, text=" PDF", bg=pixel_theme.PANEL,
                 fg=pixel_theme.ACCENT, bd=0, padx=0, pady=0,
                 font=pixel_theme.font("brand")).pack(side="left")
        self.tagline_label = tk.Label(
            title_box,
            text="LOCAL FIRST  //  本地处理 · 不上传互联网",
            bg=pixel_theme.PANEL, fg=pixel_theme.MUTED, bd=0, padx=0, pady=0,
            font=pixel_theme.font("tiny"))
        self.tagline_label.pack(anchor="w", pady=(1, 0))

        bar = tk.Frame(header, bg=pixel_theme.PANEL)
        bar.pack(side="left", padx=(14, 0))
        ttk.Button(bar, text="打开 PDF", style="Accent.TButton",
                   command=self.open_pdf).pack(side="left")
        ttk.Button(bar, text="导出 PDF",
                   command=self.export_pdf).pack(side="left", padx=(8, 0))
        ttk.Button(bar, text="‹", width=1,
                   command=lambda: self.goto(self.page_idx - 1)).pack(
                       side="left", padx=(10, 0))
        self.lbl_page = tk.Label(
            bar, text="未打开文件", width=14, anchor="center",
            bg=pixel_theme.PANEL, fg=pixel_theme.MUTED,
            font=pixel_theme.font("small"), bd=0, padx=0, pady=0)
        self.lbl_page.pack(side="left", padx=4)
        ttk.Button(bar, text="›", width=1,
                   command=lambda: self.goto(self.page_idx + 1)).pack(side="left")

        right = tk.Frame(header, bg=pixel_theme.PANEL)
        right.pack(side="right")
        tk.Label(right, text="导出质量", bg=pixel_theme.PANEL,
                 fg=pixel_theme.MUTED, bd=0, padx=0, pady=0,
                 font=pixel_theme.font("small")).pack(side="left", padx=(0, 8))
        self.quality_var = tk.StringVar(value="200 DPI")
        ttk.Combobox(right, textvariable=self.quality_var,
                     values=["150 DPI", "200 DPI", "300 DPI"],
                     width=8, state="readonly").pack(side="left", padx=(0, 8))
        self.lang_name_var = tk.StringVar(value=i18n.current_name())
        self.lang_combo = ttk.Combobox(
            right, textvariable=self.lang_name_var,
            values=[name for _code, name in i18n.LANGS],
            width=9, state="readonly")
        self.lang_combo.pack(side="left", padx=(0, 8))
        self.lang_combo.bind("<<ComboboxSelected>>", self._pick_language)
        self._theme_img = pixel_theme.theme_icon(
            right, "sun" if pixel_theme.current_theme() == "dark" else "moon",
            pixel_theme.TEXT)
        self.btn_theme = ttk.Button(
            right, image=self._theme_img, style="Icon.TButton",
            command=self.toggle_theme)
        self.btn_theme.pack(side="left", padx=(0, 8))
        ttk.Button(right, text="i", width=1,
                   command=self.show_about).pack(side="left", padx=(0, 8))
        author = tk.Frame(right, bg=pixel_theme.PANEL)
        author.pack(side="left", padx=(10, 0))
        self.author_frame = author
        tk.Label(author, text="BY %s" % APP_AUTHOR, bg=pixel_theme.PANEL,
                 fg=pixel_theme.ACCENT_LIGHT, bd=0, padx=0, pady=0,
                 font=pixel_theme.font("tiny")).pack(side="left")
        tk.Label(author, text="v%s" % APP_VERSION, bg=pixel_theme.PANEL,
                 fg=pixel_theme.MUTED, bd=0, padx=0, pady=0,
                 font=pixel_theme.font("tiny")).pack(side="left", padx=(8, 0))
        header.bind("<Configure>", self._on_header_configure)

        tk.Frame(self.root, height=2, bg=pixel_theme.BORDER_DARK).pack(
            side="top", fill="x")

        status = tk.Frame(self.root, bg=pixel_theme.BG)
        status.pack(side="bottom", fill="x", padx=14, pady=7)
        tk.Label(status, text="■", bg=pixel_theme.BG, fg=pixel_theme.ACCENT,
                 font=pixel_theme.font("small")).pack(side="left", padx=(0, 6))
        self.status_var = tk.StringVar(value="就绪")
        tk.Label(status, textvariable=self.status_var, bg=pixel_theme.BG,
                 fg=pixel_theme.TEXT,
                 font=pixel_theme.font("small")).pack(side="left")
        self.footer_label = tk.Label(status, text="", bg=pixel_theme.BG,
                                     fg=pixel_theme.MUTED,
                                     font=pixel_theme.font("tiny"))
        self.footer_label.pack(side="right")
        tk.Frame(self.root, height=2, bg=pixel_theme.BORDER_DARK).pack(
            side="bottom", fill="x")

        main = ttk.Frame(self.root)
        main.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(main, bg=self._canvas_bg, highlightthickness=0,
                                cursor="crosshair")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.bind("<ButtonPress-1>", self._on_press)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)
        self.canvas.bind("<Configure>", lambda e: self.schedule_refresh(60))
        self.canvas.bind("<Map>", lambda e: self.schedule_refresh(60))
        self.canvas.bind("<Double-Button-1>",
                         lambda e: self.open_pdf() if not self.doc else None)

        if DND_FILES is not None:
            for widget in (self.root, self.canvas):
                try:
                    widget.drop_target_register(DND_FILES)
                    widget.dnd_bind("<<Drop>>", self._on_drop)
                except Exception:
                    pass

        panel_wrap = ttk.Frame(main, width=336)
        panel_wrap.pack(side="right", fill="y")
        panel_wrap.pack_propagate(False)
        try:
            panel_bg = ttk.Style().lookup("TFrame", "background") or self._canvas_bg
        except Exception:
            panel_bg = self._canvas_bg
        self.panel_canvas = tk.Canvas(panel_wrap, highlightthickness=0,
                                      width=336, bg=panel_bg)
        panel_scroll = ttk.Scrollbar(panel_wrap, orient="vertical",
                                     command=self.panel_canvas.yview)
        self.panel_canvas.configure(yscrollcommand=panel_scroll.set)
        panel_scroll.pack(side="right", fill="y")
        self.panel_canvas.pack(side="left", fill="both", expand=True)
        panel = ttk.Frame(self.panel_canvas, padding=(14, 14))
        panel_id = self.panel_canvas.create_window((0, 0), window=panel, anchor="nw")
        panel.bind("<Configure>", lambda e: self.panel_canvas.configure(
            scrollregion=self.panel_canvas.bbox("all")))
        self.panel_canvas.bind("<Configure>", lambda e: self.panel_canvas.itemconfigure(
            panel_id, width=e.width))

        wmf = pixel_theme.Card(panel, "01 // 水印")
        wmf.pack(fill="x")
        wmf = wmf.body

        self.mode_var = tk.StringVar(value="text")
        row = ttk.Frame(wmf)
        row.pack(fill="x")
        ttk.Radiobutton(row, text="文字", value="text",
                        variable=self.mode_var).pack(side="left")
        ttk.Radiobutton(row, text="图片", value="image",
                        variable=self.mode_var).pack(side="left", padx=(12, 0))

        row = ttk.Frame(wmf)
        row.pack(fill="x", pady=(6, 0))
        ttk.Label(row, text="文字").pack(side="left")
        self.text_var = tk.StringVar(value="")
        self.ent_text = pixel_theme.entry(row, textvariable=self.text_var)
        self.ent_text.pack(side="left", fill="x", expand=True, padx=(8, 0))

        row = ttk.Frame(wmf)
        row.pack(fill="x", pady=(6, 0))
        ttk.Label(row, text="字体").pack(side="left")
        self.wm_font_var = tk.StringVar(value=FONT_CHOICES[0][0])
        self.wm_font_combo = ttk.Combobox(
            row, textvariable=self.wm_font_var, state="readonly", width=10,
            values=[label for label, _ in FONT_CHOICES])
        self.wm_font_combo.pack(side="left", fill="x", expand=True, padx=(8, 0))
        self.wm_font_combo.bind("<<ComboboxSelected>>", self._pick_font)

        self.size_var = tk.DoubleVar(value=12)
        self.scale_size = self._add_slider(wmf, "大小", self.size_var, 2, 40,
                                           lambda v: f"{v:.0f}%")

        self.angle_var = tk.DoubleVar(value=30)
        self.scale_angle = self._add_slider(wmf, "角度", self.angle_var, -90, 90,
                                            lambda v: f"{v:.0f}°")

        self.opacity_var = tk.DoubleVar(value=30)
        self._add_slider(wmf, "不透明度", self.opacity_var, 2, 100,
                         lambda v: f"{v:.0f}%")

        row = ttk.Frame(wmf)
        row.pack(fill="x", pady=(6, 0))
        ttk.Label(row, text="颜色").pack(side="left")
        self.color_var = tk.StringVar(value="#808080")
        self.ent_color = pixel_theme.entry(row, textvariable=self.color_var, width=10)
        self.ent_color.pack(side="left", fill="x", expand=True, padx=(8, 4))
        self.color_chip = tk.Label(row, width=3, bg="#808080", relief="solid", bd=1)
        self.color_chip.pack(side="left")
        self.btn_color = ttk.Button(row, text="…", width=3, command=self.pick_color)
        self.btn_color.pack(side="left", padx=(4, 0))

        self.tile_var = tk.BooleanVar(value=False)
        self.chk_tile = ttk.Checkbutton(wmf, text="平铺水印", variable=self.tile_var)
        self.chk_tile.pack(anchor="w", pady=(6, 0))

        self.tile_space_var = tk.DoubleVar(value=50)
        self.scale_tile_space = self._add_slider(
            wmf, "平铺间距", self.tile_space_var, 0, 200, lambda v: f"{v:.0f}%")

        row = ttk.Frame(wmf)
        row.pack(fill="x", pady=(6, 0))
        ttk.Label(row, text="位置").pack(side="left")
        self.position_var = tk.StringVar(value=POSITION_LABELS[self._position_key])
        self.position_combo = ttk.Combobox(
            row, textvariable=self.position_var, state="readonly", width=8,
            values=[label for _key, label in POSITION_CHOICES])
        self.position_combo.pack(side="left", fill="x", expand=True, padx=(8, 0))
        self.position_combo.bind("<<ComboboxSelected>>", self._pick_position)

        row = ttk.Frame(wmf)
        row.pack(fill="x", pady=(8, 0))
        ttk.Label(row, text="图片").pack(side="left")
        self.image_path_var = tk.StringVar(value="")
        self.lbl_image = ttk.Label(row, text="未选择", foreground=pixel_theme.MUTED, anchor="w")
        self.btn_pick_image = ttk.Button(row, text="选择…", style="Small.TButton",
                                         command=self.pick_image)
        self.btn_clear_image = ttk.Button(row, text="清除", style="Small.TButton",
                                          command=self.clear_image)
        self.btn_clear_image.pack(side="right", padx=(4, 0))
        self.btn_pick_image.pack(side="right")
        self.lbl_image.pack(side="left", fill="x", expand=True, padx=(8, 4))

        self.img_scale_var = tk.DoubleVar(value=40)
        self.scale_img_scale = self._add_slider(wmf, "图片宽度", self.img_scale_var, 5, 100,
                                                lambda v: f"{v:.0f}%")

        row = ttk.Frame(wmf)
        row.pack(fill="x", pady=(8, 0))
        ttk.Label(row, text="预设").pack(side="left")
        self.presets = load_presets()
        self.preset_var = tk.StringVar()
        self.preset_combo = ttk.Combobox(
            row, textvariable=self.preset_var, state="readonly", width=8,
            values=list(self.presets))
        self.preset_combo.pack(side="left", fill="x", expand=True, padx=(8, 0))
        self.preset_combo.bind("<<ComboboxSelected>>", lambda e: self.apply_preset())
        row2 = ttk.Frame(wmf)
        row2.pack(fill="x", pady=(4, 0))
        ttk.Button(row2, text="保存预设…", command=self.save_preset).pack(
            side="left", expand=True, fill="x")
        ttk.Button(row2, text="删除预设", command=self.delete_preset).pack(
            side="left", expand=True, fill="x", padx=(4, 0))

        mmf = pixel_theme.Card(panel, "02 // 马赛克")
        mmf.pack(fill="x", pady=(12, 0))
        mmf = mmf.body
        self.strength_var = tk.DoubleVar(value=10)
        self._add_slider(mmf, "强度", self.strength_var, 2, 40, lambda v: f"{v:.0f}")

        hint = ttk.Label(mmf, text="在上方页面上按住左键拖动，框选要打码的区域。",
                         foreground=pixel_theme.MUTED, wraplength=252)
        hint.pack(fill="x", pady=(6, 6))

        row = ttk.Frame(mmf)
        row.pack(fill="x")
        ttk.Button(row, text="撤销框选", command=self.undo_rect).pack(
            side="left", expand=True, fill="x")
        ttk.Button(row, text="清除本页", command=self.clear_page_rects).pack(
            side="left", expand=True, fill="x", padx=(4, 0))

        row2 = ttk.Frame(mmf)
        row2.pack(fill="x", pady=(4, 0))
        ttk.Button(row2, text="清除全部", command=self.clear_all_rects).pack(
            side="left", expand=True, fill="x")
        ttk.Button(row2, text="删除选中框", command=self.delete_selected_rect).pack(
            side="left", expand=True, fill="x", padx=(4, 0))

        ttk.Button(mmf, text="应用到所有页",
                   command=self.apply_rects_to_all).pack(fill="x", pady=(4, 0))

        af = pixel_theme.Card(panel, "03 // 自动打码")
        af.pack(fill="x", pady=(12, 0))
        af = af.body
        row = ttk.Frame(af)
        row.pack(fill="x")
        ttk.Label(row, text="预设").pack(side="left")
        self.redact_preset_var = tk.StringVar(value=REDACT_BY_KEY["phone"][0])
        self.redact_preset_combo = ttk.Combobox(
            row, textvariable=self.redact_preset_var, state="readonly", width=10,
            values=[label for _key, label, _pattern in REDACT_PRESETS] + ["自定义"])
        self.redact_preset_combo.pack(side="left", fill="x", expand=True, padx=(8, 0))
        self.redact_preset_combo.bind("<<ComboboxSelected>>", self._pick_redact_preset)
        self.pattern_var = tk.StringVar(value=REDACT_BY_KEY["phone"][1])
        pixel_theme.entry(af, textvariable=self.pattern_var).pack(fill="x", pady=(6, 0))
        row = ttk.Frame(af)
        row.pack(fill="x", pady=(4, 0))
        self.pattern_regex_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(row, text="正则表达式",
                        variable=self.pattern_regex_var).pack(side="left")
        ttk.Button(af, text="查找并打码",
                   command=self.apply_pattern_redaction).pack(fill="x", pady=(6, 0))
        ttk.Label(af, text="在所有页面搜索匹配文字并打码，误选的框可点选后删除。",
                  foreground=pixel_theme.MUTED, wraplength=252).pack(fill="x", pady=(6, 0))

        cf = pixel_theme.Card(panel, "04 // 压缩")
        cf.pack(fill="x", pady=(12, 0))
        cf = cf.body
        self.compress_var = tk.StringVar(value=COMPRESS_LABELS["balanced"])
        self.compress_combo = ttk.Combobox(
            cf, textvariable=self.compress_var, state="readonly",
            values=[label for _key, label in COMPRESS_CHOICES])
        self.compress_combo.pack(fill="x")
        self.compress_combo.bind("<<ComboboxSelected>>", self._pick_compress)
        ttk.Label(cf, text="三档主要压缩内嵌图片；纯文字 PDF 差异很小。",
                  foreground=pixel_theme.MUTED, wraplength=252).pack(fill="x", pady=(4, 0))
        self.compress_info = ttk.Label(cf, text="打开 PDF 后显示整份文件的预估大小",
                                       foreground=pixel_theme.MUTED, wraplength=252)
        self.compress_info.pack(fill="x", pady=(6, 0))
        self.compress_thumb = ttk.Label(cf)
        self.compress_thumb.pack(pady=(6, 0))
        ttk.Button(cf, text="压缩并保存…",
                   command=self.compress_pdf).pack(fill="x", pady=(6, 0))

        xf = pixel_theme.Card(panel, "05 // 输出加密")
        xf.pack(fill="x", pady=(12, 0))
        xf = xf.body
        self.encrypt_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(xf, text="导出/压缩时加密（AES-256）",
                        variable=self.encrypt_var,
                        command=self._sync_encrypt_ui).pack(anchor="w")
        row = ttk.Frame(xf)
        row.pack(fill="x", pady=(6, 0))
        self.lbl_pw = ttk.Label(row, text="密码", width=5)
        self.lbl_pw.pack(side="left")
        self.encrypt_pw_var = tk.StringVar()
        self.encrypt_pw_entry = pixel_theme.entry(row, textvariable=self.encrypt_pw_var,
                                                       show="*")
        self.encrypt_pw_entry.pack(side="left", fill="x", expand=True)
        row = ttk.Frame(xf)
        row.pack(fill="x", pady=(4, 0))
        self.lbl_confirm = ttk.Label(row, text="确认", width=5)
        self.lbl_confirm.pack(side="left")
        self.encrypt_pw2_var = tk.StringVar()
        self.encrypt_pw2_entry = pixel_theme.entry(row, textvariable=self.encrypt_pw2_var,
                                                        show="*")
        self.encrypt_pw2_entry.pack(side="left", fill="x", expand=True)
        ttk.Label(xf, text="密码只保存在内存中，不写入磁盘；请牢记密码。",
                  foreground=pixel_theme.MUTED, wraplength=252).pack(fill="x", pady=(6, 0))

        self._bind_panel_wheel(panel)
        self._sync_encrypt_ui()

    def toggle_theme(self):
        name = "light" if pixel_theme.current_theme() == "dark" else "dark"
        pixel_theme.apply_theme(self.root, name)
        pixel_theme.save_theme(name)
        self._canvas_bg = pixel_theme.STAGE
        self._shadow_a = pixel_theme.BORDER_DARK
        self._shadow_b = pixel_theme.PANEL
        self._hint_color = pixel_theme.MUTED
        self._theme_img = pixel_theme.theme_icon(
            self.root, "sun" if name == "dark" else "moon",
            pixel_theme.TEXT)
        self.btn_theme.configure(image=self._theme_img)
        self.canvas.configure(bg=pixel_theme.STAGE)
        self.panel_canvas.configure(bg=pixel_theme.BG)
        self.refresh_view()

    def show_about(self):
        pixel_theme.AboutWindow(self.root, APP_VERSION, APP_AUTHOR)

    def _auto_check_update(self):
        state = update_check.load_state()
        if not state.get("auto", True):
            return
        if time.time() - float(state.get("last_check") or 0) < 24 * 3600:
            return
        self._start_update_check()

    def _start_update_check(self):
        if self._update_checking:
            return
        self._update_checking = True

        def work():
            try:
                result = update_check.check(APP_VERSION)
            except Exception:
                result = {"ok": False, "current": APP_VERSION}
            self._update_queue.put(result)

        threading.Thread(target=work, daemon=True).start()
        if not self._update_polling:
            self._update_polling = True
            self.root.after(100, self._poll_update)

    def _poll_update(self):
        try:
            while True:
                result = self._update_queue.get_nowait()
                self._finish_update_check(result)
        except queue.Empty:
            pass
        if self._update_checking:
            self.root.after(100, self._poll_update)
        else:
            self._update_polling = False

    def _finish_update_check(self, result):
        self._update_checking = False
        state = update_check.load_state()
        state["last_check"] = time.time()
        update_check.save_state(state)
        if not result.get("ok") or not result.get("has_update"):
            return
        if result.get("version") == state.get("skipped"):
            return

        def skip(version):
            cur = update_check.load_state()
            cur["skipped"] = version
            update_check.save_state(cur)

        pixel_theme.UpdateAvailableWindow(self.root, result, on_skip=skip)

    def _add_slider(self, parent, label, var, lo, hi, fmt):
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=(6, 0))
        row.columnconfigure(0, minsize=78)
        row.columnconfigure(1, weight=1)
        ttk.Label(row, text=label).grid(row=0, column=0, sticky="w")
        value_lbl = ttk.Label(row, width=5, anchor="e")
        scale = ttk.Scale(row, from_=lo, to=hi, variable=var, orient="horizontal",
                          command=lambda v: value_lbl.config(text=fmt(float(v))))
        scale.grid(row=0, column=1, sticky="ew", padx=(2, 6))
        value_lbl.grid(row=0, column=2, sticky="e")
        value_lbl.config(text=fmt(var.get()))
        return scale

    def _bind_traces(self):
        for var in (self.text_var, self.color_var, self.size_var, self.angle_var,
                    self.opacity_var, self.tile_var, self.tile_space_var,
                    self.img_scale_var, self.strength_var, self.image_path_var,
                    self.position_var, self.wm_font_var):
            var.trace_add(
                "write",
                lambda *a: None if self._i18n_updating
                else self.schedule_refresh())
        self.mode_var.trace_add(
            "write",
            lambda *a: None if self._i18n_updating
            else (self._sync_mode(), self.schedule_refresh()))
        self.tile_var.trace_add("write", lambda *a: self._sync_mode())
        self.color_var.trace_add("write", lambda *a: self._update_color_chip())
        self.compress_var.trace_add(
            "write",
            lambda *a: None if self._i18n_updating
            else self.schedule_compress_estimate())

    def _pick_language(self, _event=None):
        code = i18n.CODE_BY_NAME.get(self.lang_name_var.get())
        if not code or code == i18n.current():
            return
        i18n.set_language(code)
        self.apply_language()

    def _pick_font(self, _event=None):
        label = self.wm_font_var.get()
        self._font_key = next((key for text, key in FONT_CHOICES
                               if i18n.t(text) == label or text == label), "sans")
        self.schedule_refresh()

    def _pick_position(self, _event=None):
        label = self.position_var.get()
        self._position_key = next(
            (key for key, text in POSITION_CHOICES
             if i18n.t(text) == label or text == label), "center")
        self.schedule_refresh()

    def _pick_compress(self, _event=None):
        label = self.compress_var.get()
        self._compress_key = next(
            (key for key, text in COMPRESS_CHOICES
             if i18n.t(text) == label or text == label), "balanced")
        self.schedule_compress_estimate()

    def apply_language(self):
        if self._refresh_after is not None and self.doc:
            try:
                self.root.after_cancel(self._refresh_after)
            except Exception:
                pass
            self._refresh_after = None
            if self.canvas.winfo_exists():
                self.refresh_view(update_status=False)
        i18n.retranslate(self.root)
        self._i18n_updating = True
        try:
            self._refresh_font_options()
            self._refresh_position_options()
            self._refresh_redact_options()
            self._refresh_compress_options()
            self._refresh_encrypt_labels()
            self.lang_name_var.set(i18n.current_name())
        finally:
            self._i18n_updating = False
        self.footer_label.config(
            text=i18n.t("本地处理 · 不上传互联网 · BY {author} · v{version}").format(
                author=APP_AUTHOR, version=APP_VERSION))
        self._refresh_page_label()
        self._refresh_page_label_width()
        self._refresh_image_label()
        self._render_compress_info()
        if not self.doc:
            self._draw_placeholder()
        self.root.update_idletasks()
        if self._refresh_after is not None and self.doc:
            try:
                self.root.after_cancel(self._refresh_after)
            except Exception:
                pass
            self._refresh_after = None
        self._refresh_status()

    def _refresh_font_options(self):
        self.wm_font_combo["values"] = [i18n.t(label) for label, _key in FONT_CHOICES]
        label = next((text for text, key in FONT_CHOICES
                      if key == self._font_key), FONT_CHOICES[0][0])
        self.wm_font_var.set(i18n.t(label))

    def _refresh_position_options(self):
        self.position_combo["values"] = [i18n.t(label)
                                         for _key, label in POSITION_CHOICES]
        self.position_var.set(i18n.t(POSITION_LABELS.get(self._position_key, "居中")))

    def _refresh_redact_options(self):
        self.redact_preset_combo["values"] = [
            i18n.t(label) for _key, label, _pattern in REDACT_PRESETS
        ] + [i18n.t("自定义")]
        if self._redact_key in REDACT_BY_KEY:
            label = REDACT_BY_KEY[self._redact_key][0]
        else:
            label = "自定义"
        self.redact_preset_var.set(i18n.t(label))

    def _refresh_compress_options(self):
        self.compress_combo["values"] = [i18n.t(label)
                                         for _key, label in COMPRESS_CHOICES]
        self.compress_var.set(i18n.t(COMPRESS_LABELS.get(self._compress_key, "平衡压缩")))

    def _refresh_encrypt_labels(self):
        width = max(5, len(i18n.t("密码")), len(i18n.t("确认")))
        self.lbl_pw.configure(width=width)
        self.lbl_confirm.configure(width=width)

    def _refresh_page_label(self):
        if self.doc:
            self.lbl_page.config(
                text=i18n.t("第 {page} / {pages} 页").format(
                    page=self.page_idx + 1, pages=self.doc.page_count))
        else:
            self.lbl_page.config(text=i18n.t("未打开文件"))

    def _refresh_page_label_width(self):
        no_file = i18n.t("未打开文件")
        page_text = i18n.t("第 {page} / {pages} 页").format(page=888, pages=888)
        self.lbl_page.configure(width=max(14, len(no_file) + 1,
                                          len(page_text) + 1))

    def _refresh_image_label(self):
        path = self.image_path_var.get()
        if path:
            self.lbl_image.config(text=os.path.basename(path),
                                  foreground=pixel_theme.TEXT)
        else:
            self.lbl_image.config(text=i18n.t("未选择"),
                                  foreground=pixel_theme.MUTED)

    def _set_status(self, source, **values):
        self._status = (source, values)
        try:
            text = i18n.t(source).format(**values) if values else i18n.t(source)
        except Exception:
            text = i18n.t(source)
        self.status_var.set(text)

    def _refresh_status(self):
        source, values = self._status or ("就绪", {})
        self._set_status(source, **values)

    def _set_compress_state(self, source=None, no_images=False, **values):
        self._compress_state = (
            {"source": source, "values": values, "no_images": no_images}
            if source else None)
        self._render_compress_info()

    def _render_compress_info(self):
        state = self._compress_state
        if not state:
            self.compress_info.config(
                text=i18n.t("打开 PDF 后显示整份文件的预估大小"))
            return
        try:
            text = i18n.t(state["source"]).format(**state["values"])
        except Exception:
            text = i18n.t(state["source"])
        if state.get("no_images"):
            text += i18n.t("\n没有内嵌图片，三档压缩结果接近")
        self.compress_info.config(text=text)

    def _on_header_configure(self, event):
        want_author = event.width >= 1200
        want_tagline = event.width >= 1100
        if want_author != self._author_shown:
            self._author_shown = want_author
            if want_author:
                self.author_frame.pack(side="left", padx=(10, 0))
            else:
                self.author_frame.pack_forget()
        if want_tagline != self._tagline_shown:
            self._tagline_shown = want_tagline
            if want_tagline:
                self.tagline_label.pack(anchor="w", pady=(1, 0))
            else:
                self.tagline_label.pack_forget()

    def _bind_panel_wheel(self, widget):
        widget.bind("<MouseWheel>", self._on_panel_wheel)
        for child in widget.winfo_children():
            self._bind_panel_wheel(child)

    def _on_panel_wheel(self, event):
        self.panel_canvas.yview_scroll(-1 if event.delta > 0 else 1, "units")
        return "break"

    def _sync_mode(self):
        is_text = self.mode_var.get() == "text"
        for w in (self.ent_text, self.wm_font_combo, self.chk_tile,
                  self.ent_color, self.btn_color, self.scale_size,
                  self.scale_angle):
            w.configure(state="normal" if is_text else "disabled")
        for w in (self.btn_pick_image, self.btn_clear_image, self.scale_img_scale):
            w.configure(state="disabled" if is_text else "normal")
        self.position_combo.configure(
            state="disabled" if self.tile_var.get() else "readonly")
        self.scale_tile_space.configure(
            state="normal" if (is_text and self.tile_var.get()) else "disabled")

    def _update_color_chip(self):
        try:
            r, g, b = parse_color(self.color_var.get())
            self.color_chip.config(bg=f"#{r:02x}{g:02x}{b:02x}")
        except Exception:
            pass

    # ---------- actions ----------

    def pick_color(self):
        _, hexval = colorchooser.askcolor(color=self.color_var.get())
        if hexval:
            self.color_var.set(hexval)

    def pick_image(self):
        path = filedialog.askopenfilename(
            title=i18n.t("选择水印图片"),
            filetypes=[(i18n.t("图片"), "*.png *.jpg *.jpeg *.bmp *.gif *.webp"),
                       (i18n.t("所有文件"), "*.*")])
        if path:
            self.image_path_var.set(path)
            self._refresh_image_label()
            self.mode_var.set("image")

    def clear_image(self):
        self.image_path_var.set("")
        self._refresh_image_label()

    # ---------- watermark presets ----------

    def apply_preset(self):
        name = self.preset_var.get()
        p = self.presets.get(name)
        if not isinstance(p, dict):
            return
        try:
            self.mode_var.set(p.get("mode", "text"))
            self.text_var.set(p.get("text", ""))
            self.size_var.set(float(p.get("size_pct", 12)))
            self.angle_var.set(float(p.get("angle", 30)))
            self.color_var.set(p.get("color", "#808080"))
            self.opacity_var.set(float(p.get("opacity", 0.3)) * 100)
            self.tile_var.set(bool(p.get("tile", False)))
            self.tile_space_var.set(float(p.get("tile_spacing", 50)))
            fkey = p.get("font", "sans")
            if fkey not in {key for _label, key in FONT_CHOICES}:
                fkey = "sans"
            self._font_key = fkey
            label = next(text for text, key in FONT_CHOICES if key == fkey)
            self.wm_font_var.set(i18n.t(label))
            self._position_key = _position_key(p.get("position", "center"))
            self.position_var.set(i18n.t(POSITION_LABELS[self._position_key]))
            self.img_scale_var.set(float(p.get("img_scale", 40)))
            img = p.get("image_path", "")
            if img and os.path.exists(img):
                self.image_path_var.set(img)
                self._refresh_image_label()
        except Exception:
            pass
        self.schedule_refresh()
        self._set_status("已应用水印预设：{name}", name=name)

    def save_preset(self):
        name = simpledialog.askstring(
            i18n.t("保存水印预设"), i18n.t("预设名称："), parent=self.root,
            initialvalue=self.preset_var.get() or i18n.t("我的预设"))
        if not name:
            return
        self.presets[name] = {
            "mode": self.mode_var.get(),
            "text": self.text_var.get(),
            "size_pct": float(self.size_var.get()),
            "angle": float(self.angle_var.get()),
            "color": self.color_var.get(),
            "opacity": max(0.01, min(1.0, float(self.opacity_var.get()) / 100.0)),
            "tile": bool(self.tile_var.get()),
            "tile_spacing": float(self.tile_space_var.get()),
            "font": self._font_key,
            "position": self._position_key,
            "img_scale": float(self.img_scale_var.get()),
            "image_path": self.image_path_var.get(),
        }
        save_presets(self.presets)
        self.preset_combo["values"] = list(self.presets)
        self.preset_var.set(name)
        self._set_status("已保存水印预设：{name}", name=name)

    def delete_preset(self):
        name = self.preset_var.get()
        if not name or name not in self.presets:
            return
        if not messagebox.askyesno(
                i18n.t("删除预设"),
                i18n.t("删除水印预设「{name}」？").format(name=name)):
            return
        self.presets.pop(name, None)
        save_presets(self.presets)
        self.preset_combo["values"] = list(self.presets)
        self.preset_var.set("")
        self._set_status("已删除水印预设：{name}", name=name)

    def _sync_encrypt_ui(self):
        state = "normal" if self.encrypt_var.get() else "disabled"
        self.encrypt_pw_entry.configure(state=state)
        self.encrypt_pw2_entry.configure(state=state)

    def _output_password(self):
        """返回 None（不加密）、密码字符串，或 False（输入无效，应中止）。"""
        if not self.encrypt_var.get():
            return None
        pw = self.encrypt_pw_var.get()
        pw2 = self.encrypt_pw2_var.get()
        if not pw:
            messagebox.showerror(i18n.t("密码为空"),
                                 i18n.t("已勾选加密，但密码为空。"))
            return False
        if pw != pw2:
            messagebox.showerror(i18n.t("密码不一致"),
                                 i18n.t("两次输入的密码不一致。"))
            return False
        return pw

    def _apply_source_encryption_ui(self, source_pw):
        self._source_password = source_pw
        if source_pw:
            self.encrypt_var.set(True)
            self.encrypt_pw_var.set(source_pw)
            self.encrypt_pw2_var.set(source_pw)
        else:
            self.encrypt_var.set(False)
            self.encrypt_pw_var.set("")
            self.encrypt_pw2_var.set("")
        self._sync_encrypt_ui()

    def open_pdf(self):
        path = filedialog.askopenfilename(
            title=i18n.t("选择 PDF"),
            filetypes=[(i18n.t("PDF 文件"), "*.pdf"),
                       (i18n.t("所有文件"), "*.*")])
        if path:
            self.open_path(path)

    def open_path(self, path):
        try:
            with open(path, "rb") as f:
                raw = f.read()
        except Exception as exc:
            pixel_theme.error(
                self.root, i18n.t("打开失败"),
                i18n.t("无法读取这个文件：\n{exc}\n\n请确认文件未被占用、路径可访问。").format(exc=exc))
            return
        if b"%PDF-" not in raw[:1024]:
            self._set_status("导入失败：不是 PDF 文件")
            pixel_theme.error(
                self.root, i18n.t("无法导入"),
                i18n.t("这个文件不是 PDF，无法导入。\n\n请选择 .pdf 文件；其他格式请先转换为 PDF。\n图片可在右侧「01 // 水印」中选择作为图片水印。"))
            return
        data = raw
        source_pw = None
        if PdfReader is not None:
            try:
                data = decrypt_pdf_bytes(raw)
            except PdfPasswordRequired:
                pwd = simpledialog.askstring(
                    i18n.t("需要密码"), i18n.t("该 PDF 已加密，请输入打开密码："), show="*")
                if pwd is None:
                    return
                try:
                    data = decrypt_pdf_bytes(raw, pwd)
                    source_pw = pwd
                except PdfWrongPassword:
                    messagebox.showerror(i18n.t("打开失败"), i18n.t("密码错误，无法打开。"))
                    return
                except Exception as exc:
                    messagebox.showerror(
                        i18n.t("打开失败"),
                        i18n.t("无法解密这个 PDF：\n{exc}").format(exc=exc))
                    return
            except Exception:
                data = raw
        try:
            doc = pymupdf.open("pdf", data)
        except Exception as exc:
            pixel_theme.error(
                self.root, i18n.t("打开失败"),
                i18n.t("无法打开这个 PDF：文件可能已损坏、不是有效的 PDF，或使用了不支持的加密方式。\n\n{exc}").format(exc=exc))
            return
        if doc.needs_pass:
            pwd = simpledialog.askstring(
                i18n.t("需要密码"), i18n.t("该 PDF 已加密，请输入打开密码："), show="*")
            if not pwd or not doc.authenticate(pwd):
                doc.close()
                messagebox.showerror(i18n.t("打开失败"), i18n.t("密码错误，无法打开。"))
                return
            source_pw = pwd
            data = doc.tobytes()
            doc.close()
            try:
                doc = pymupdf.open("pdf", data)
            except Exception as exc:
                messagebox.showerror(
                    i18n.t("打开失败"),
                    i18n.t("无法打开这个 PDF：\n{exc}").format(exc=exc))
                return
            if doc.needs_pass:
                doc.close()
                messagebox.showerror(
                    i18n.t("打开失败"),
                    i18n.t("这个 PDF 的加密方式不受支持，无法安全解密。"))
                return
        if doc.page_count == 0:
            doc.close()
            messagebox.showerror(i18n.t("打开失败"), i18n.t("该 PDF 没有页面。"))
            return
        if source_pw:
            try:
                doc[0].get_pixmap(matrix=pymupdf.Matrix(0.5, 0.5))
            except Exception:
                doc.close()
                messagebox.showerror(
                    i18n.t("打开失败"),
                    i18n.t("解密后的内容校验失败，无法安全打开这个 PDF。"))
                return
        if self.doc:
            self.doc.close()
        self.doc = doc
        self.source_path = path
        self.page_idx = 0
        self.rects = {}
        self._preview_cache = {}
        self.selected_rect = None
        self._doc_version += 1
        self._compress_cache = None
        self._apply_source_encryption_ui(source_pw)
        self._sync_mode()
        self.refresh_view()
        if source_pw:
            self._set_status("已打开：{name}（已解密，保存时默认沿用密码加密）",
                             name=os.path.basename(path))
        else:
            self._set_status("已打开：{name}", name=os.path.basename(path))
        self.schedule_compress_estimate(400)

    def goto(self, idx):
        if not self.doc:
            return
        self.page_idx = max(0, min(self.doc.page_count - 1, idx))
        self.selected_rect = None
        self.refresh_view()
        self._refresh_compress_thumb_for_page()

    def undo_rect(self):
        if self.doc and self.rects.get(self.page_idx):
            self.rects[self.page_idx].pop()
            if not self.rects[self.page_idx]:
                self.rects.pop(self.page_idx, None)
            self.selected_rect = None
            self.refresh_view()

    def clear_page_rects(self):
        if self.doc:
            self.rects.pop(self.page_idx, None)
            self.selected_rect = None
            self.refresh_view()

    def clear_all_rects(self):
        self.rects = {}
        self.selected_rect = None
        if self.doc:
            self.refresh_view()

    def _hit_rect(self, nx, ny):
        items = self.rects.get(self.page_idx, [])
        for idx in range(len(items) - 1, -1, -1):
            x0, y0, x1, y1 = items[idx]
            if x0 - 0.004 <= nx <= x1 + 0.004 and y0 - 0.004 <= ny <= y1 + 0.004:
                return idx
        return None

    def delete_selected_rect(self):
        rects = self.rects.get(self.page_idx) or []
        if self.selected_rect is None or not (0 <= self.selected_rect < len(rects)):
            return
        rects.pop(self.selected_rect)
        if not rects:
            self.rects.pop(self.page_idx, None)
        self.selected_rect = None
        self.refresh_view()
        self._set_status("已删除选中的马赛克框")

    def _on_delete_key(self, event):
        w = self.root.focus_get()
        if isinstance(w, (tk.Entry, ttk.Entry, ttk.Combobox, tk.Text)):
            return
        self.delete_selected_rect()

    def apply_rects_to_all(self):
        if not self.doc:
            return
        current = list(self.rects.get(self.page_idx, []))
        total = self.doc.page_count
        if not current:
            messagebox.showinfo(i18n.t("提示"), i18n.t("本页还没有马赛克框。"))
            return
        if total <= 1:
            self._set_status("当前文档只有一页")
            return
        if not messagebox.askyesno(
                i18n.t("应用到所有页"),
                i18n.t("把本页的 {count} 个框应用到全部 {pages} 页？\n其他页原有的框会被替换。").format(
                    count=len(current), pages=total)):
            return
        for pno in range(total):
            self.rects[pno] = list(current)
        self.selected_rect = None
        self.refresh_view()
        self._set_status("已把本页的框应用到全部 {pages} 页", pages=total)

    def apply_pattern_redaction(self):
        if not self.doc:
            messagebox.showinfo(i18n.t("提示"), i18n.t("请先打开一个 PDF 文件。"))
            return
        pattern = self.pattern_var.get().strip()
        if not pattern:
            messagebox.showinfo(i18n.t("提示"),
                                i18n.t("请输入要打码的关键词或正则表达式。"))
            return
        if not self.pattern_regex_var.get():
            pattern = re.escape(pattern)
        self.root.config(cursor="watch")
        self.root.update_idletasks()
        try:
            hits = find_pattern_rects(self.doc, pattern)
        except ValueError as exc:
            messagebox.showerror(i18n.t("表达式错误"), str(exc))
            return
        finally:
            self.root.config(cursor="")
        total = sum(len(v) for v in hits.values())
        if not total:
            self._set_status("自动打码：没有找到匹配的文字")
            messagebox.showinfo(i18n.t("没有命中"),
                                i18n.t("所有页面里都没有找到匹配的文字。"))
            return
        for pno, items in hits.items():
            existing = self.rects.setdefault(pno, [])
            for rect in items:
                if not any(all(abs(rect[i] - old[i]) < 0.002 for i in range(4))
                           for old in existing):
                    existing.append(rect)
        self.selected_rect = None
        self.refresh_view()
        self._set_status("自动打码：{count} 处（涉及 {pages} 页），误选可点选删除",
                         count=total, pages=len(hits))

    def _pick_redact_preset(self, _event=None):
        name = self.redact_preset_var.get()
        for key, label, pattern in REDACT_PRESETS:
            if name == label or name == i18n.t(label):
                self._redact_key = key
                self.pattern_var.set(pattern)
                self.pattern_regex_var.set(True)
                return
        self._redact_key = "custom"

    def _wm_cfg(self):
        return Watermark(
            mode=self.mode_var.get(),
            text=self.text_var.get(),
            size_pct=float(self.size_var.get()),
            angle=float(self.angle_var.get()),
            color=self.color_var.get(),
            opacity=max(0.01, min(1.0, float(self.opacity_var.get()) / 100.0)),
            tile=bool(self.tile_var.get()),
            tile_spacing=float(self.tile_space_var.get()),
            font=self._font_key,
            position=self._position_key,
            image_path=self.image_path_var.get(),
            img_scale=float(self.img_scale_var.get()),
        )

    def _level_key(self):
        return self._compress_key

    def schedule_compress_estimate(self, delay=250):
        if self._compress_after is not None:
            try:
                self.root.after_cancel(self._compress_after)
            except Exception:
                pass
        self._compress_after = self.root.after(delay, self._start_compress_estimate)

    def _start_compress_estimate(self):
        self._compress_after = None
        if not self.doc:
            self._set_compress_state()
            self.compress_thumb.config(image="")
            self._compress_thumb = None
            return
        level = self._level_key()
        page_idx = self.page_idx
        version = self._doc_version
        try:
            src = self.doc.tobytes()
        except Exception as exc:
            self._set_compress_state("预估失败：{err}", err=exc)
            return
        token = object()
        self._estimate_token = token
        self._set_compress_state("正在计算整份文件的预估大小…")

        def work():
            try:
                data = compress_bytes(src, level)
                img = render_thumb(data, page_idx)
                err = None
            except Exception as exc:
                data, img, err = None, None, str(exc)
            self._estimate_queue.put((token, version, level, data, img, err))

        threading.Thread(target=work, daemon=True).start()
        self._ensure_estimate_poll()

    def _ensure_estimate_poll(self):
        if self._estimate_polling:
            return
        self._estimate_polling = True
        self.root.after(100, self._poll_estimate)

    def _poll_estimate(self):
        try:
            while True:
                item = self._estimate_queue.get_nowait()
                self._finish_estimate(*item)
        except queue.Empty:
            pass
        if self._estimate_token is None:
            self._estimate_polling = False
            return
        self.root.after(100, self._poll_estimate)

    def _finish_estimate(self, token, version, level, data, img, err):
        if token is not self._estimate_token:
            return
        self._estimate_token = None
        if err or data is None:
            self._set_compress_state("预估失败：{err}",
                                     err=err or i18n.t("未知错误"))
            return
        self._compress_cache = (version, level, data)
        orig = None
        if self.source_path and os.path.exists(self.source_path):
            orig = os.path.getsize(self.source_path)
        if self._has_images_version != version:
            self._has_images = doc_has_images(self.doc)
            self._has_images_version = version
        no_images = not self._has_images
        if orig:
            pct = (1 - len(data) / orig) * 100
            sign = "-" if pct >= 0 else "+"
            self._set_compress_state(
                "整份预估 {size}\n原文件 {orig}，{sign}{pct}%",
                no_images=no_images, size=fmt_size(len(data)),
                orig=fmt_size(orig), sign=sign, pct=f"{abs(pct):.0f}")
        else:
            self._set_compress_state("整份预估 {size}", no_images=no_images,
                                     size=fmt_size(len(data)))
        self._set_compress_thumb(img)

    def _set_compress_thumb(self, img):
        if img is None:
            self.compress_thumb.config(image="")
            self._compress_thumb = None
            return
        self._compress_thumb = ImageTk.PhotoImage(img)
        self.compress_thumb.config(image=self._compress_thumb)

    def _refresh_compress_thumb_for_page(self):
        cache = self._compress_cache
        if not cache or cache[0] != self._doc_version or cache[1] != self._level_key():
            self.schedule_compress_estimate()
            return
        self._set_compress_thumb(render_thumb(cache[2], self.page_idx))

    def _ask_output_path(self, title, default_name):
        initial_dir = (os.path.dirname(os.path.abspath(self.source_path))
                       if self.source_path else os.path.expanduser("~"))
        dlg = pixel_theme.PixelDialog(
            self.root, title,
            i18n.t("保存位置：可直接输入完整路径，或点击「浏览…」选择文件夹和文件名。"),
            show_input=True, initial=os.path.join(initial_dir, default_name),
            browse=True, initial_dir=initial_dir, default_name=default_name,
            no_text=i18n.t("取消"))
        path = dlg.show()
        if not path:
            return None
        path = os.path.expanduser(path.strip().strip('"'))
        if path.endswith(("/", "\\")):
            path = os.path.join(path, default_name)
        elif os.path.isdir(path):
            path = os.path.join(path, default_name)
        root, ext = os.path.splitext(path)
        if ext.lower() != ".pdf":
            path = root + ".pdf" if ext else path + ".pdf"
        folder = os.path.dirname(os.path.abspath(path))
        if not os.path.isdir(folder):
            pixel_theme.error(
                self.root, i18n.t("路径无效"),
                i18n.t("目标文件夹不存在：\n{folder}\n\n请重新选择保存位置。").format(folder=folder))
            return None
        if (self.source_path and
                os.path.abspath(path) == os.path.abspath(self.source_path)):
            pixel_theme.error(self.root, i18n.t("无法保存"),
                              i18n.t("不能覆盖原文件，请换一个文件名或文件夹。"))
            return None
        if os.path.exists(path) and not pixel_theme.confirm(
                self.root, i18n.t("覆盖文件"),
                i18n.t("文件已存在，是否覆盖？\n{path}").format(path=path)):
            return None
        return path

    def compress_pdf(self):
        if not self.doc:
            messagebox.showinfo(i18n.t("提示"), i18n.t("请先打开一个 PDF 文件。"))
            return
        stem = os.path.splitext(os.path.basename(self.source_path or "output"))[0]
        path = self._ask_output_path(
            i18n.t("压缩并保存"),
            i18n.t("{stem}_压缩.pdf").format(stem=stem))
        if not path:
            return
        if self.source_path and os.path.abspath(path) == os.path.abspath(self.source_path):
            messagebox.showerror(i18n.t("无法保存"),
                                 i18n.t("不能覆盖原文件，请换一个文件名。"))
            return
        level = self._level_key()
        password = self._output_password()
        if password is False:
            return
        self.root.config(cursor="watch")
        self.root.update_idletasks()
        tmp = path + ".part"
        try:
            cache = self._compress_cache
            if cache and cache[0] == self._doc_version and cache[1] == level:
                data = cache[2]
            else:
                data = compress_document(self.doc, level)
            if password:
                data = encrypt_pdf_bytes(data, password)
            validate_pdf_data(data, password)
            with open(tmp, "wb") as f:
                f.write(data)
            os.replace(tmp, path)
        except Exception as exc:
            try:
                if os.path.exists(tmp):
                    os.remove(tmp)
            except Exception:
                pass
            messagebox.showerror(i18n.t("压缩失败"), str(exc))
            return
        finally:
            self.root.config(cursor="")
        orig = None
        if self.source_path and os.path.exists(self.source_path):
            orig = os.path.getsize(self.source_path)
        new = os.path.getsize(path)
        sizes = f"{fmt_size(orig)} → {fmt_size(new)}" if orig else fmt_size(new)
        note = i18n.t("（AES-256 加密）") if password else ""
        text = i18n.t("已保存{note}：{path}\n\n{sizes}").format(
            note=note, path=path, sizes=sizes)
        if orig and new >= orig:
            text += i18n.t("\n\n压缩后没有变小，原文件可能已经很紧凑，可以试试强力压缩。")
        self._set_status("已压缩：{sizes}", sizes=sizes)
        pixel_theme.info(self.root, i18n.t("压缩完成"), text)

    def export_pdf(self):
        if not self.doc:
            messagebox.showinfo(i18n.t("提示"), i18n.t("请先打开一个 PDF 文件。"))
            return
        stem = os.path.splitext(os.path.basename(self.source_path or "output"))[0]
        path = self._ask_output_path(
            i18n.t("导出 PDF"),
            i18n.t("{stem}_已处理.pdf").format(stem=stem))
        if not path:
            return
        if self.source_path and os.path.abspath(path) == os.path.abspath(self.source_path):
            messagebox.showerror(i18n.t("无法导出"),
                                 i18n.t("不能覆盖原文件，请换一个文件名。"))
            return
        try:
            dpi = int(self.quality_var.get().split()[0])
        except Exception:
            dpi = 200
        wm = self._wm_cfg()
        strength = float(self.strength_var.get())
        password = self._output_password()
        if password is False:
            return
        self.root.config(cursor="watch")
        self.root.update_idletasks()

        def progress(done, total):
            self._set_status("正在导出 {done} / {total} 页…",
                             done=done, total=total)
            self.root.update_idletasks()

        tmp = path + ".part"
        try:
            export_pdf(self.doc, self.rects, wm, strength, dpi, tmp, progress)
            finalize_pdf_output(tmp, path, password)
        except Exception as exc:
            try:
                if os.path.exists(tmp):
                    os.remove(tmp)
            except Exception:
                pass
            messagebox.showerror(i18n.t("导出失败"),
                                 f"{exc}\n\n{traceback.format_exc(limit=3)}")
            self._set_status("导出失败")
            return
        finally:
            self.root.config(cursor="")
        note = i18n.t("（AES-256 加密）") if password else ""
        self._set_status("已导出{note}：{path}", note=note, path=path)
        pixel_theme.info(
            self.root, i18n.t("导出完成"),
            i18n.t("已导出{note}：\n{path}").format(note=note, path=path))

    # ---------- preview ----------

    def _get_preview(self, idx):
        if idx not in self._preview_cache:
            self._preview_cache[idx] = render_preview(self.doc[idx])
        return self._preview_cache[idx]

    def _canvas_to_norm(self, x, y):
        ox, oy, dw, dh = self._disp
        if dw <= 0 or dh <= 0:
            return None
        nx = (x - ox) / dw
        ny = (y - oy) / dh
        return (min(1.0, max(0.0, nx)), min(1.0, max(0.0, ny)))

    def _on_press(self, event):
        if not self.doc:
            return
        ox, oy, dw, dh = self._disp
        inside = ox <= event.x <= ox + dw and oy <= event.y <= oy + dh
        if not inside:
            return
        norm = self._canvas_to_norm(event.x, event.y)
        hit = self._hit_rect(*norm) if norm else None
        if hit is not None:
            self.selected_rect = hit
            self._moving = {"index": hit, "x": event.x, "y": event.y,
                            "orig": self.rects[self.page_idx][hit]}
            self.canvas.config(cursor="fleur")
            self._redraw_outlines()
            return
        self.selected_rect = None
        self._moving = None
        self._drag_start = (event.x, event.y)
        self._redraw_outlines()

    def _on_drag(self, event):
        if self._moving:
            m = self._moving
            ox, oy, dw, dh = self._disp
            dx = (event.x - m["x"]) / max(1, dw)
            dy = (event.y - m["y"]) / max(1, dh)
            x0, y0, x1, y1 = m["orig"]
            w, h = x1 - x0, y1 - y0
            nx0 = min(max(0.0, x0 + dx), 1.0 - w)
            ny0 = min(max(0.0, y0 + dy), 1.0 - h)
            new = (nx0, ny0, nx0 + w, ny0 + h)
            self.rects[self.page_idx][m["index"]] = new
            if m["index"] < len(self._rect_items):
                self.canvas.coords(
                    self._rect_items[m["index"]],
                    ox + new[0] * dw, oy + new[1] * dh,
                    ox + new[2] * dw, oy + new[3] * dh)
            return
        if not self._drag_start:
            return
        x0, y0 = self._drag_start
        if self._rubber:
            self.canvas.coords(self._rubber, x0, y0, event.x, event.y)
        else:
            self._rubber = self.canvas.create_rectangle(
                x0, y0, event.x, event.y, outline=pixel_theme.ACCENT_LIGHT, width=2, dash=(4, 2))

    def _on_release(self, event):
        if self._moving:
            self._moving = None
            self.canvas.config(cursor="crosshair")
            self.refresh_view()
            return
        if not self._drag_start:
            return
        x0, y0 = self._drag_start
        self._drag_start = None
        if self._rubber:
            self.canvas.delete(self._rubber)
            self._rubber = None
        if abs(event.x - x0) < 4 or abs(event.y - y0) < 4:
            return
        a = self._canvas_to_norm(x0, y0)
        b = self._canvas_to_norm(event.x, event.y)
        if not a or not b:
            return
        rect = (min(a[0], b[0]), min(a[1], b[1]),
                max(a[0], b[0]), max(a[1], b[1]))
        items = self.rects.setdefault(self.page_idx, [])
        items.append(rect)
        self.selected_rect = len(items) - 1
        self.refresh_view()

    def _redraw_outlines(self):
        for item in self._rect_items:
            try:
                self.canvas.delete(item)
            except Exception:
                pass
        self._rect_items = []
        ox, oy, dw, dh = self._disp
        if dw <= 0:
            return
        for idx, rect in enumerate(self.rects.get(self.page_idx, [])):
            coords = (ox + rect[0] * dw, oy + rect[1] * dh,
                      ox + rect[2] * dw, oy + rect[3] * dh)
            if idx == self.selected_rect:
                item = self.canvas.create_rectangle(
                    *coords, outline=pixel_theme.ACCENT, width=3)
            else:
                item = self.canvas.create_rectangle(
                    *coords, outline=pixel_theme.ACCENT_LIGHT, width=2, dash=(4, 2))
            self._rect_items.append(item)

    def schedule_refresh(self, delay=120):
        if self._refresh_after is not None:
            try:
                self.root.after_cancel(self._refresh_after)
            except Exception:
                pass
        self._refresh_after = self.root.after(delay, self.refresh_view)

    def refresh_view(self, update_status=True):
        self._refresh_after = None
        if not self.canvas.winfo_exists():
            return
        if not self.doc:
            self._draw_placeholder()
            return
        img = self._get_preview(self.page_idx).copy()
        for rect in self.rects.get(self.page_idx, []):
            pixelate_region(img, rect, float(self.strength_var.get()))
        apply_watermark(img, self._wm_cfg())

        cw = max(self.canvas.winfo_width(), 50)
        ch = max(self.canvas.winfo_height(), 50)
        scale = min((cw - 16) / img.width, (ch - 16) / img.height, 1.0)
        dw = max(1, int(img.width * scale))
        dh = max(1, int(img.height * scale))
        disp = img if scale >= 1.0 else img.resize((dw, dh), Image.LANCZOS)

        self._photo = ImageTk.PhotoImage(disp)
        ox = (cw - dw) // 2
        oy = (ch - dh) // 2
        self._disp = (ox, oy, dw, dh)

        self.canvas.delete("all")
        self._draw_stage_grid()
        self.canvas.create_rectangle(ox + 7, oy + 8, ox + dw + 7, oy + dh + 8,
                                     fill=self._shadow_a, outline="")
        self.canvas.create_rectangle(ox + 3, oy + 3, ox + dw + 3, oy + dh + 3,
                                     fill=self._shadow_b, outline="")
        self.canvas.create_image(ox, oy, anchor="nw", image=self._photo)
        self._rect_items = []
        self._redraw_outlines()

        n = len(self.rects.get(self.page_idx, []))
        self._refresh_page_label()
        if update_status:
            self._set_status("本页马赛克：{count} 处", count=n)

    def _on_drop(self, event):
        try:
            paths = self.root.tk.splitlist(event.data)
        except Exception:
            paths = [str(event.data)]
        for path in paths:
            if str(path).lower().endswith(".pdf") and os.path.isfile(path):
                self.open_path(path)
                return
        self._set_status("导入失败：不是 PDF 文件")
        pixel_theme.error(
            self.root, i18n.t("无法导入"),
            i18n.t("只能拖入 PDF 文件。\n\n其他格式请先转换为 PDF；图片可在右侧「01 // 水印」中选择作为图片水印。"))

    def _draw_stage_grid(self):
        cw = max(self.canvas.winfo_width(), 1)
        ch = max(self.canvas.winfo_height(), 1)
        for x in range(0, cw, 16):
            self.canvas.create_line(x, 0, x, ch, fill=pixel_theme.GRID)
        for y in range(0, ch, 16):
            self.canvas.create_line(0, y, cw, y, fill=pixel_theme.GRID)

    def _draw_placeholder(self):
        self.canvas.delete("all")
        self._draw_stage_grid()
        cw = max(self.canvas.winfo_width(), 50)
        ch = max(self.canvas.winfo_height(), 50)
        self.canvas.create_text(cw // 2, ch // 2,
                                text=i18n.t("打开一个 PDF 文件开始\n也可以把 PDF 直接拖进窗口"),
                                fill=self._hint_color, justify="center",
                                font=pixel_theme.font("head"))

    def _on_error(self, exc, val, tb):
        messagebox.showerror(i18n.t("程序错误"),
                             "".join(traceback.format_exception(exc, val, tb)))


def _log_uncaught(exc_type, exc, tb):
    try:
        log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "error.log")
        with open(log_path, "a", encoding="utf-8") as f:
            f.write("".join(traceback.format_exception(exc_type, exc, tb)))
    except Exception:
        pass


sys.excepthook = _log_uncaught


def main():
    root = TkinterDnD.Tk() if TkinterDnD is not None else tk.Tk()
    pixel_theme.install_theme(root)
    pixel_theme.install_dialogs(root)
    icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.ico")
    if os.path.exists(icon_path):
        try:
            root.iconbitmap(icon_path)
        except Exception:
            pass
    app = App(root)
    if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
        root.after(100, lambda: app.open_path(sys.argv[1]))
    root.mainloop()


if __name__ == "__main__":
    main()
