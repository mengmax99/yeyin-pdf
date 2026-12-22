#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""页隐 PDF - Web 版（fnOS / NAS）

浏览器打开 → 上传 PDF → 框选打马赛克 → 文字/图片水印 → 导出 PDF。
导出整页栅格化，马赛克和水印会写入页面，不可还原。
"""

import base64
import hmac
import io
import os
import re
import threading
import time
import traceback
import uuid

import pymupdf
from flask import (Flask, jsonify, redirect, render_template, request,
                   send_file, send_from_directory, session)
from PIL import Image, ImageColor, ImageDraw, ImageFont

import update_check

try:
    from pypdf import PdfReader, PdfWriter
except Exception:
    PdfReader = None
    PdfWriter = None

APP_VERSION = "1.6.0"
PREVIEW_LONG_EDGE = 3000
PREVIEW_CACHE_PAGES = 6
SESSION_TTL = 6 * 3600
MAX_PAGES = 300
UPDATE_CACHE_TTL = 600

COMPRESS_LEVELS = {
    "lossless": None,
    "balanced": dict(dpi_threshold=144, dpi_target=96, quality=80),
    "strong": dict(dpi_threshold=96, dpi_target=72, quality=65),
}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_ASSETS = {
    "sans": "NotoSansSC-Regular.otf",
    "serif": "NotoSerifSC-Regular.otf",
    "bold": "NotoSansSC-Bold.otf",
}
FONT_KEYS = set(FONT_ASSETS)

FONT_CANDIDATES = [
    os.path.join(BASE_DIR, "assets", "NotoSansSC-Regular.otf"),
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\arial.ttf",
]

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 256 * 1024 * 1024
app.secret_key = os.urandom(32)


def _load_app_password():
    pw = os.environ.get("PDFMOSAIC_PASSWORD", "").strip()
    if pw:
        return pw
    var_dir = os.environ.get("TRIM_PKGVAR", "")
    if var_dir:
        path = os.path.join(var_dir, "password.txt")
        try:
            with open(path, encoding="utf-8") as f:
                return f.read().strip()
        except Exception:
            return ""
    return ""


APP_PASSWORD = _load_app_password()

ERRORS = {
    "need_login": "需要访问口令",
    "too_large": "文件太大（上限 256MB）",
    "session_expired": "会话已过期，请重新上传 PDF",
    "locked": "该 PDF 已加密，请先输入密码",
    "need_password": "该 PDF 已加密，请先输入密码",
    "no_file": "没有收到文件",
    "cannot_parse": "无法解析这个 PDF",
    "no_pages": "这个 PDF 没有页面",
    "too_many_pages": "页数太多（上限 {limit} 页）",
    "not_encrypted": "这个文件不需要密码",
    "wrong_password": "密码错误",
    "cannot_decrypt": "无法解密这个 PDF",
    "decrypt_check": "解密后的内容校验失败，无法安全打开",
    "bad_page": "页码无效",
    "preview_failed": "预览生成失败",
    "empty_pattern": "请输入要打码的关键词或正则表达式",
    "search_failed": "搜索失败",
    "no_image": "没有收到图片",
    "bad_image": "无法解析这张图片",
    "estimate_failed": "压缩预估失败",
    "encrypt_empty": "已启用加密，但密码为空",
    "compress_failed": "压缩失败",
    "export_busy": "正在导出，请稍候",
    "export_failed": "导出失败",
    "export_not_ready": "导出文件尚未准备好",
    "login_wrong": "口令错误，请重试",
}


def api_error(code, status=400, **extra):
    msg = ERRORS.get(code, code)
    if extra:
        try:
            msg = msg.format(**extra)
        except Exception:
            pass
    data = {"error": msg, "code": code}
    data.update(extra)
    return jsonify(data), status



@app.before_request
def _require_auth():
    if not APP_PASSWORD:
        return None
    if request.path in ("/login", "/favicon.ico") or request.path.startswith(
            ("/static/", "/assets/")):
        return None
    if session.get("auth"):
        return None
    if request.path.startswith("/api/"):
        return api_error("need_login", 401, need_login=True)
    return redirect("/login")


@app.get("/login")
def login_page():
    if not APP_PASSWORD:
        return redirect("/")
    return render_template("login.html", error_code=None, app_version=APP_VERSION)


@app.post("/login")
def login_post():
    if not APP_PASSWORD:
        return redirect("/")
    pw = request.form.get("password", "")
    if hmac.compare_digest(pw, APP_PASSWORD):
        session["auth"] = True
        return redirect("/")
    return render_template("login.html", error_code="login_wrong",
                           app_version=APP_VERSION)


SESSIONS = {}
SESSIONS_LOCK = threading.Lock()


@app.errorhandler(413)
def too_large(_e):
    return api_error("too_large", 413)


def clamp(value, lo, hi):
    return max(lo, min(hi, value))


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
        return ImageColor.getrgb(str(value).strip())
    except Exception:
        return (128, 128, 128)


def pixelate_region(img, rect_norm, strength):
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


def text_tile(wm, page_h):
    size_px = max(8, int(page_h * wm["size_pct"] / 100.0))
    font = load_font(size_px, wm.get("font", "sans"))
    bbox = font.getbbox(wm["text"])
    tw, th = max(1, bbox[2] - bbox[0]), max(1, bbox[3] - bbox[1])
    pad = max(4, int(size_px * 0.2))
    tile = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(tile)
    r, g, b = parse_color(wm["color"])
    draw.text((pad - bbox[0], pad - bbox[1]), wm["text"], font=font,
              fill=(r, g, b, 255))
    if abs(wm["angle"]) > 0.1:
        tile = tile.rotate(wm["angle"], expand=True, resample=Image.BICUBIC)
    alpha = tile.getchannel("A").point(lambda v: int(v * wm["opacity"]))
    tile.putalpha(alpha)
    return tile


def _wm_xy(img_w, img_h, wm_w, wm_h, position):
    margin = max(12, img_w // 80)
    if position == "左上":
        return margin, margin
    if position == "右上":
        return img_w - wm_w - margin, margin
    if position == "左下":
        return margin, img_h - wm_h - margin
    if position == "右下":
        return img_w - wm_w - margin, img_h - wm_h - margin
    return (img_w - wm_w) // 2, (img_h - wm_h) // 2


def _tile_positions(total, tile_len, step, stagger=False):
    step = max(1, int(step))
    positions = []
    x = -(step // 2) if stagger else 0
    while x < total:
        if x + tile_len > 0:
            positions.append(x)
        x += step
    return positions


def apply_watermark(img, wm, wm_image):
    if wm["mode"] == "text":
        if not wm["text"].strip():
            return img
        w, h = img.size
        tile = text_tile(wm, h)
        if wm["tile"]:
            spacing = clamp(float(wm.get("tile_spacing", 50)), 0, 200)
            gap = max(0, int(tile.height * spacing / 100.0))
            sx, sy = tile.width + gap, tile.height + gap
            ys = _tile_positions(h, tile.height, sy)
            for row, y in enumerate(ys):
                for x in _tile_positions(w, tile.width, sx, stagger=bool(row % 2)):
                    img.paste(tile, (x, y), tile)
        else:
            img.paste(tile, _wm_xy(w, h, tile.width, tile.height, wm["position"]),
                      tile)
    elif wm["mode"] == "image" and wm_image is not None:
        w, h = img.size
        target_w = max(16, int(w * wm["img_scale"] / 100.0))
        ratio = target_w / wm_image.width
        wm_img = wm_image.resize(
            (target_w, max(1, int(wm_image.height * ratio))), Image.LANCZOS)
        alpha = wm_img.getchannel("A").point(lambda v: int(v * wm["opacity"]))
        wm_img.putalpha(alpha)
        img.paste(wm_img, _wm_xy(w, h, wm_img.width, wm_img.height,
                                 wm["position"]), wm_img)
    return img


def render_preview(page):
    rect = page.rect
    zoom = PREVIEW_LONG_EDGE / max(rect.width, rect.height)
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


# ---------- compression / encryption ----------

def compress_bytes(pdf_bytes, level):
    doc = pymupdf.open("pdf", pdf_bytes)
    if doc.needs_pass:
        doc.close()
        raise ValueError("该 PDF 已加密，请先用密码打开后再压缩。")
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
    try:
        rx = re.compile(pattern)
    except re.error as exc:
        raise ValueError(f"正则表达式无效：{exc}") from exc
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


class PdfPasswordRequired(Exception):
    pass


class PdfWrongPassword(Exception):
    pass


def decrypt_pdf_bytes(data, password=None):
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
    if PdfReader is None or PdfWriter is None:
        raise ValueError("缺少 pypdf 库，无法加密输出")
    reader = PdfReader(io.BytesIO(data))
    if reader.is_encrypted:
        raise ValueError("内部错误：输出文件不应已加密")
    writer = PdfWriter(clone_from=reader)
    writer.encrypt(user_password=password, owner_password=password,
                   algorithm="AES-256")
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def validate_pdf_data(data, password=None):
    if PdfReader is None:
        return
    reader = PdfReader(io.BytesIO(data))
    if reader.is_encrypted:
        if not password or not reader.decrypt(password):
            raise ValueError("校验失败：生成的加密 PDF 无法用设定密码打开")
    try:
        total = len(reader.pages)
    except Exception as exc:
        raise ValueError(f"校验失败：生成的 PDF 无法读取（{exc}）") from exc
    if total == 0:
        raise ValueError("校验失败：生成的 PDF 没有页面")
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
            raise ValueError("校验失败：生成的 PDF 没有页面")
        doc[0].get_pixmap(matrix=pymupdf.Matrix(0.5, 0.5))
    finally:
        doc.close()


def thumb_data_url(pdf_bytes, page_idx, max_edge=520):
    doc = pymupdf.open("pdf", pdf_bytes)
    try:
        page = doc[max(0, min(doc.page_count - 1, page_idx))]
        zoom = max_edge / max(page.rect.width, page.rect.height)
        pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        buf = io.BytesIO()
        img.save(buf, "PNG")
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    finally:
        doc.close()


# ---------- sessions ----------

def wm_from_payload(payload):
    p = payload or {}
    try:
        opacity = float(p.get("opacity", 30)) / 100.0
    except Exception:
        opacity = 0.3
    try:
        size_pct = float(p.get("size_pct", 12))
        angle = float(p.get("angle", 30))
        img_scale = float(p.get("img_scale", 40))
    except Exception:
        size_pct, angle, img_scale = 12.0, 30.0, 40.0
    position = p.get("position")
    if position not in ("居中", "左上", "右上", "左下", "右下"):
        position = "居中"
    font = p.get("font")
    if font not in FONT_KEYS:
        font = "sans"
    try:
        tile_spacing = float(p.get("tile_spacing", 50))
    except Exception:
        tile_spacing = 50.0
    return {
        "mode": "image" if p.get("mode") == "image" else "text",
        "text": str(p.get("text", ""))[:200],
        "size_pct": clamp(size_pct, 2, 40),
        "angle": clamp(angle, -90, 90),
        "color": str(p.get("color", "#808080")),
        "opacity": clamp(opacity, 0.02, 1.0),
        "tile": bool(p.get("tile")),
        "tile_spacing": clamp(tile_spacing, 0, 200),
        "font": font,
        "position": position,
        "img_scale": clamp(img_scale, 5, 100),
    }


def new_session(doc, name, orig_size=0, pending=None, password=None):
    sid = uuid.uuid4().hex
    SESSIONS[sid] = {
        "sid": sid,
        "doc": doc,
        "name": name,
        "wm_image": None,
        "preview_cache": {},
        "lock": threading.RLock(),
        "last": time.time(),
        "orig_size": orig_size,
        "pending": pending,
        "password": password,
        "doc_version": 0,
        "compress_cache": None,
        "has_images": None,
        "export_job": None,
    }
    return sid


def get_session(sid):
    with SESSIONS_LOCK:
        s = SESSIONS.get(str(sid))
    if s is not None:
        s["last"] = time.time()
    return s


def prune_sessions():
    now = time.time()
    with SESSIONS_LOCK:
        dead = [k for k, s in SESSIONS.items() if now - s["last"] > SESSION_TTL]
        for key in dead:
            s = SESSIONS.pop(key)
            try:
                if s.get("doc") is not None:
                    s["doc"].close()
            except Exception:
                pass


def _session_or_error():
    data = request.get_json(force=True, silent=True) or {}
    s = get_session(data.get("sid"))
    if s is None:
        return None, None, (api_error("session_expired", 410))
    return s, data, None


def _locked_response(s):
    if s.get("doc") is not None:
        return None
    return api_error("locked", 409, need_password=True, sid=s.get("sid"))


# ---------- routes ----------

@app.get("/")
def index():
    return render_template("index.html", app_version=APP_VERSION)


_UPDATE_CACHE = {"time": 0.0, "data": None}
_UPDATE_LOCK = threading.Lock()


def _update_status(force=False):
    now = time.time()
    with _UPDATE_LOCK:
        cached = _UPDATE_CACHE["data"]
        if (not force and cached is not None
                and now - _UPDATE_CACHE["time"] < UPDATE_CACHE_TTL):
            return cached
    data = update_check.check(APP_VERSION, timeout=5)
    with _UPDATE_LOCK:
        _UPDATE_CACHE["time"] = time.time()
        _UPDATE_CACHE["data"] = data
    return data


@app.get("/api/update/check")
def api_update_check():
    force = request.args.get("force") == "1"
    return jsonify(_update_status(force=force))


@app.get("/assets/<path:filename>")
def assets(filename):
    return send_from_directory(os.path.join(BASE_DIR, "assets"), filename)


@app.post("/api/open")
def api_open():
    f = request.files.get("file")
    if not f:
        return api_error("no_file", 400)
    raw = f.read()
    base = os.path.splitext(os.path.basename(f.filename or "document"))[0]
    base = base or "document"
    data = raw
    if PdfReader is not None:
        try:
            data = decrypt_pdf_bytes(raw)
        except PdfPasswordRequired:
            prune_sessions()
            sid = new_session(None, base, len(raw), pending=raw)
            return jsonify(sid=sid, need_password=True, name=base, pages=0)
        except Exception:
            data = raw
    try:
        doc = pymupdf.open("pdf", data)
    except Exception:
        return api_error("cannot_parse", 400)
    if doc.needs_pass:
        doc.close()
        prune_sessions()
        sid = new_session(None, base, len(raw), pending=raw)
        return jsonify(sid=sid, need_password=True, name=base, pages=0)
    if doc.page_count == 0:
        doc.close()
        return api_error("no_pages", 400)
    if doc.page_count > MAX_PAGES:
        doc.close()
        return api_error("too_many_pages", 400, limit=MAX_PAGES)
    prune_sessions()
    sid = new_session(doc, base, len(raw))
    return jsonify(sid=sid, pages=doc.page_count, name=base)


@app.post("/api/unlock")
def api_unlock():
    data = request.get_json(force=True, silent=True) or {}
    s = get_session(data.get("sid"))
    if s is None:
        return api_error("session_expired", 410)
    pending = s.get("pending")
    if not pending:
        return api_error("not_encrypted", 400)
    pwd = str(data.get("password") or "")
    try:
        plain = decrypt_pdf_bytes(pending, pwd)
    except (PdfPasswordRequired, PdfWrongPassword):
        return api_error("wrong_password", 403, need_password=True)
    except Exception:
        traceback.print_exc()
        return api_error("cannot_decrypt", 400)
    try:
        doc = pymupdf.open("pdf", plain)
    except Exception:
        return api_error("cannot_parse", 400)
    if doc.needs_pass or doc.page_count == 0:
        doc.close()
        return api_error("cannot_decrypt", 400)
    if doc.page_count > MAX_PAGES:
        doc.close()
        return api_error("too_many_pages", 400, limit=MAX_PAGES)
    try:
        doc[0].get_pixmap(matrix=pymupdf.Matrix(0.5, 0.5))
    except Exception:
        doc.close()
        return api_error("decrypt_check", 400)
    s["doc"] = doc
    s["pending"] = None
    s["password"] = pwd or None
    return jsonify(pages=doc.page_count, name=s.get("name") or "document")


@app.post("/api/preview")
def api_preview():
    s, data, err = _session_or_error()
    if err:
        return err
    locked = _locked_response(s)
    if locked:
        return locked
    try:
        idx = int(data.get("page", 0))
        strength = clamp(float(data.get("strength", 10)), 2, 40)
        rects = [tuple(float(v) for v in r[:4]) for r in data.get("rects", [])]
        wm = wm_from_payload(data.get("wm"))
        with s["lock"]:
            doc = s["doc"]
            if not 0 <= idx < doc.page_count:
                return api_error("bad_page", 400)
            page = doc[idx]
            page_w = float(page.rect.width)
            page_h = float(page.rect.height)
            base = s["preview_cache"].get(idx)
            if base is None:
                base = render_preview(page)
                s["preview_cache"][idx] = base
                while len(s["preview_cache"]) > PREVIEW_CACHE_PAGES:
                    oldest = next(k for k in s["preview_cache"] if k != idx)
                    s["preview_cache"].pop(oldest, None)
            img = base.copy()
            for rect in rects:
                pixelate_region(img, rect, strength)
            apply_watermark(img, wm, s.get("wm_image"))
            buf = io.BytesIO()
            img.save(buf, "PNG")
        buf.seek(0)
        resp = send_file(buf, mimetype="image/png", max_age=0)
        resp.headers["X-Page-Width-Pt"] = f"{page_w:.4f}"
        resp.headers["X-Page-Height-Pt"] = f"{page_h:.4f}"
        return resp
    except Exception:
        traceback.print_exc()
        return api_error("preview_failed", 500)


@app.post("/api/redact")
def api_redact():
    s, data, err = _session_or_error()
    if err:
        return err
    locked = _locked_response(s)
    if locked:
        return locked
    pattern = str(data.get("pattern", "")).strip()[:500]
    if not pattern:
        return api_error("empty_pattern", 400)
    if not data.get("regex", True):
        pattern = re.escape(pattern)
    try:
        with s["lock"]:
            hits = find_pattern_rects(s["doc"], pattern)
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    except Exception:
        traceback.print_exc()
        return api_error("search_failed", 500)
    pages = {str(k): [list(r) for r in v] for k, v in hits.items()}
    return jsonify(count=sum(len(v) for v in hits.values()), pages=pages)


@app.post("/api/wm-image")
def api_wm_image():
    sid = request.form.get("sid")
    s = get_session(sid)
    if s is None:
        return api_error("session_expired", 410)
    f = request.files.get("file")
    if not f:
        return api_error("no_image", 400)
    try:
        img = Image.open(io.BytesIO(f.read())).convert("RGBA")
    except Exception:
        return api_error("bad_image", 400)
    s["wm_image"] = img
    return jsonify(ok=True)


@app.delete("/api/wm-image/<sid>")
def api_wm_image_clear(sid):
    s = get_session(sid)
    if s is not None:
        s["wm_image"] = None
    return jsonify(ok=True)


@app.post("/api/compress/preview")
def api_compress_preview():
    s, data, err = _session_or_error()
    if err:
        return err
    locked = _locked_response(s)
    if locked:
        return locked
    level = data.get("level")
    if level not in COMPRESS_LEVELS:
        level = "balanced"
    try:
        page_idx = max(0, int(data.get("page", 0)))
    except Exception:
        page_idx = 0
    try:
        with s["lock"]:
            version = s.get("doc_version", 0)
            cache = s.get("compress_cache")
            if cache and cache[0] == version and cache[1] == level:
                pdf_bytes = cache[2]
            else:
                pdf_bytes = compress_document(s["doc"], level)
                s["compress_cache"] = (version, level, pdf_bytes)
            if s.get("has_images") is None:
                s["has_images"] = doc_has_images(s["doc"])
            has_images = bool(s["has_images"])
        img_url = thumb_data_url(pdf_bytes, page_idx)
        return jsonify(size=len(pdf_bytes),
                       orig_size=int(s.get("orig_size") or 0),
                       has_images=has_images,
                       image=img_url)
    except Exception:
        traceback.print_exc()
        return api_error("estimate_failed", 500)


@app.post("/api/compress")
def api_compress():
    s, data, err = _session_or_error()
    if err:
        return err
    locked = _locked_response(s)
    if locked:
        return locked
    level = data.get("level")
    if level not in COMPRESS_LEVELS:
        level = "balanced"
    encrypt = bool(data.get("encrypt"))
    password = str(data.get("password") or "")
    if encrypt and not password:
        return api_error("encrypt_empty", 400)
    try:
        with s["lock"]:
            version = s.get("doc_version", 0)
            cache = s.get("compress_cache")
            if cache and cache[0] == version and cache[1] == level:
                pdf_bytes = cache[2]
            else:
                pdf_bytes = compress_document(s["doc"], level)
                s["compress_cache"] = (version, level, pdf_bytes)
        if encrypt:
            pdf_bytes = encrypt_pdf_bytes(pdf_bytes, password)
        validate_pdf_data(pdf_bytes, password if encrypt else None)
    except Exception:
        traceback.print_exc()
        return api_error("compress_failed", 500)
    name = f"{s.get('name') or 'document'}_压缩.pdf"
    resp = send_file(io.BytesIO(pdf_bytes), mimetype="application/pdf",
                     as_attachment=True, download_name=name)
    resp.headers["X-Original-Size"] = str(int(s.get("orig_size") or 0))
    resp.headers["X-Compressed-Size"] = str(len(pdf_bytes))
    return resp


@app.post("/api/export")
def api_export():
    s, data, err = _session_or_error()
    if err:
        return err
    locked = _locked_response(s)
    if locked:
        return locked
    job = s.get("export_job")
    if job and job.get("state") == "running":
        return api_error("export_busy", 409)
    try:
        dpi = clamp(int(data.get("dpi", 200)), 100, 400)
        strength = clamp(float(data.get("strength", 10)), 2, 40)
        wm = wm_from_payload(data.get("wm"))
        all_rects = {}
        for key, value in (data.get("rects") or {}).items():
            try:
                all_rects[int(key)] = [tuple(float(v) for v in r[:4])
                                       for r in value]
            except Exception:
                continue
        encrypt = bool(data.get("encrypt"))
        password = str(data.get("password") or "")
        if encrypt and not password:
            return api_error("encrypt_empty", 400)
        with s["lock"]:
            snapshot = s["doc"].tobytes()
            total = s["doc"].page_count
            wm_image = s.get("wm_image")
            name = s.get("name") or "document"
        job = {"state": "running", "done": 0, "total": total,
               "data": None, "error": None}
        s["export_job"] = job

        def work():
            try:
                out = pymupdf.open()
                src = pymupdf.open("pdf", snapshot)
                try:
                    zoom = dpi / 72.0
                    for i in range(src.page_count):
                        page = src[i]
                        pix = page.get_pixmap(
                            matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
                        img = Image.frombytes("RGB", (pix.width, pix.height),
                                              pix.samples)
                        for rect in all_rects.get(i, []):
                            pixelate_region(img, rect, strength)
                        apply_watermark(img, wm, wm_image)
                        buf = io.BytesIO()
                        img.save(buf, "PNG")
                        new_page = out.new_page(
                            width=pix.width * 72.0 / dpi,
                            height=pix.height * 72.0 / dpi)
                        new_page.insert_image(new_page.rect, stream=buf.getvalue())
                        job["done"] = i + 1
                    pdf_buf = io.BytesIO()
                    out.save(pdf_buf, deflate=True)
                    pdf_bytes = pdf_buf.getvalue()
                finally:
                    out.close()
                    src.close()
                if encrypt:
                    pdf_bytes = encrypt_pdf_bytes(pdf_bytes, password)
                validate_pdf_data(pdf_bytes, password if encrypt else None)
                job["data"] = pdf_bytes
                job["state"] = "done"
            except Exception as exc:
                traceback.print_exc()
                job["error"] = str(exc)
                job["state"] = "error"

        threading.Thread(target=work, daemon=True).start()
        return jsonify(state="running", total=total)
    except Exception:
        traceback.print_exc()
        return api_error("export_failed", 500)


@app.post("/api/export/status")
def api_export_status():
    s, _data, err = _session_or_error()
    if err:
        return err
    job = s.get("export_job")
    if not job:
        return jsonify(state="none")
    return jsonify(state=job.get("state"), done=job.get("done", 0),
                   total=job.get("total", 0), error=job.get("error"))


@app.post("/api/export/download")
def api_export_download():
    s, _data, err = _session_or_error()
    if err:
        return err
    job = s.get("export_job")
    if not job or job.get("state") != "done" or not job.get("data"):
        return api_error("export_not_ready", 404)
    pdf_bytes = job["data"]
    s["export_job"] = None
    name = f"{s.get('name') or 'document'}_已处理.pdf"
    return send_file(io.BytesIO(pdf_bytes), mimetype="application/pdf",
                     as_attachment=True, download_name=name)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8760"))
    app.run(host="0.0.0.0", port=port, threaded=True, use_reloader=False)
