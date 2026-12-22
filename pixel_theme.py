"""像素风主题：注册 Fusion Pixel 字体并统一 ttk / tk 控件样式。

与「字幕翻译与剪映工程」共用同一套像素视觉。
支持夜间 / 白天两套配色，可在运行时切换。
"""

from __future__ import annotations

import ctypes
import os
import queue
import shutil
import sys
import threading
import time
import webbrowser
from pathlib import Path

import tkinter as tk
import tkinter.font as tkfont
from tkinter import filedialog, ttk

from PIL import Image, ImageTk

import desktop_i18n as i18n
import update_check

APP_DIR = Path(__file__).resolve().parent
FONT_FILE = APP_DIR / "assets" / "fonts" / "FusionPixel12.ttf"
FONT_FAMILY = ("Fusion Pixel 12px Prop zh-Hans",)

DARK = {
    "BG": "#1a1c2c",
    "STAGE": "#141625",
    "GRID": "#1b1e2e",
    "PANEL": "#24283b",
    "PANEL_ALT": "#2f3450",
    "INPUT": "#0f1020",
    "BORDER": "#566c86",
    "BORDER_LIGHT": "#94b0c2",
    "BORDER_DARK": "#0b0c16",
    "TEXT": "#f4f4f4",
    "MUTED": "#94b0c2",
    "ACCENT": "#ef7d57",
    "ACCENT_DARK": "#b13e53",
    "ACCENT_LIGHT": "#ffcd75",
    "ON_ACCENT": "#1a1c2c",
    "CYAN": "#73eff7",
    "GREEN": "#a7f070",
    "RED": "#ff5d73",
    "LOGO_PAPER": "#f4f4f4",
    "LOGO_PAGE": "#ef7d57",
    "LOGO_FOLD": "#ffcd75",
    "LOGO_Z": "#0b0c16",
    "LOGO_LINE": "#f4f4f4",
}

LIGHT = {
    "BG": "#f4efe4",
    "STAGE": "#e8e0d0",
    "GRID": "#d8d0c1",
    "PANEL": "#fffaf1",
    "PANEL_ALT": "#e7dcc7",
    "INPUT": "#fffdf8",
    "BORDER": "#9a8d76",
    "BORDER_LIGHT": "#6e6250",
    "BORDER_DARK": "#3b3328",
    "TEXT": "#241f17",
    "MUTED": "#6b6660",
    "ACCENT": "#d45d35",
    "ACCENT_DARK": "#a63f1f",
    "ACCENT_LIGHT": "#8a3b18",
    "ON_ACCENT": "#3b3328",
    "CYAN": "#1a7f8c",
    "GREEN": "#3f7a2a",
    "RED": "#b3263c",
    "LOGO_PAPER": "#fffdf8",
    "LOGO_PAGE": "#d45d35",
    "LOGO_FOLD": "#ffcd75",
    "LOGO_Z": "#0b0c16",
    "LOGO_LINE": "#3b3328",
}

THEMES = {"dark": DARK, "light": LIGHT}

# 运行时全局配色；apply_theme 会原地替换这些值。
BG = DARK["BG"]
STAGE = DARK["STAGE"]
GRID = DARK["GRID"]
PANEL = DARK["PANEL"]
PANEL_ALT = DARK["PANEL_ALT"]
INPUT = DARK["INPUT"]
BORDER = DARK["BORDER"]
BORDER_LIGHT = DARK["BORDER_LIGHT"]
BORDER_DARK = DARK["BORDER_DARK"]
TEXT = DARK["TEXT"]
MUTED = DARK["MUTED"]
ACCENT = DARK["ACCENT"]
ACCENT_DARK = DARK["ACCENT_DARK"]
ACCENT_LIGHT = DARK["ACCENT_LIGHT"]
ON_ACCENT = DARK["ON_ACCENT"]
CYAN = DARK["CYAN"]
GREEN = DARK["GREEN"]
RED = DARK["RED"]
LOGO_PAPER = DARK["LOGO_PAPER"]
LOGO_PAGE = DARK["LOGO_PAGE"]
LOGO_FOLD = DARK["LOGO_FOLD"]
LOGO_Z = DARK["LOGO_Z"]
LOGO_LINE = DARK["LOGO_LINE"]

_fonts: dict[str, tkfont.Font] = {}
_installed = False
_current: str | None = None

_COLOR_OPTIONS = {
    "background", "foreground", "activebackground", "activeforeground",
    "selectcolor", "highlightbackground", "highlightcolor", "troughcolor",
    "insertbackground", "readonlybackground", "disabledforeground",
    "selectbackground", "selectforeground", "inactiveselectbackground",
    "indicatorbackground", "indicatorforeground",
}

_SETTINGS_DIR = Path(os.environ.get("APPDATA") or
                     (Path.home() / ".config")) / "YeYinPDF"
_THEME_FILE = _SETTINGS_DIR / "theme.txt"


def _register_windows(path: Path) -> bool:
    try:
        return ctypes.windll.gdi32.AddFontResourceExW(str(path), 0x10, 0) > 0
    except Exception:
        return False


def _register_macos(path: Path) -> bool:
    try:
        from ctypes import c_bool, c_char_p, c_long, c_uint32, c_void_p, cdll

        cf = cdll.LoadLibrary(
            "/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
        ct = cdll.LoadLibrary(
            "/System/Library/Frameworks/CoreText.framework/CoreText")
        cf.CFURLCreateFromFileSystemRepresentation.restype = c_void_p
        cf.CFURLCreateFromFileSystemRepresentation.argtypes = [
            c_void_p, c_char_p, c_long, c_bool]
        raw = str(path).encode("utf-8")
        url = cf.CFURLCreateFromFileSystemRepresentation(
            None, raw, len(raw), False)
        if not url:
            return False
        ct.CTFontManagerRegisterFontsForURL.restype = c_bool
        ct.CTFontManagerRegisterFontsForURL.argtypes = [
            c_void_p, c_uint32, c_void_p]
        ok = bool(ct.CTFontManagerRegisterFontsForURL(url, 1, None))
        cf.CFRelease(url)
        return ok
    except Exception:
        return False


def _register_linux(path: Path) -> bool:
    target = Path.home() / ".local" / "share" / "fonts" / path.name
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            shutil.copy2(path, target)
        return True
    except Exception:
        return False


def _family(root: tk.Misc) -> str:
    try:
        available = set(tkfont.families(root))
    except tk.TclError:
        available = set()
    for name in FONT_FAMILY:
        if name in available:
            return name
    return "Consolas" if sys.platform == "win32" else "TkFixedFont"


def _px(root: tk.Misc, pixels: float) -> int:
    try:
        scale = root.winfo_fpixels("1i") / 96.0
    except tk.TclError:
        scale = 1.0
    return max(9, int(round(pixels * max(1.0, scale))))


def _set_titlebar(root: tk.Misc, dark: bool) -> None:
    if sys.platform != "win32":
        return
    try:
        hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
        value = ctypes.c_int(1 if dark else 0)
        for attribute in (20, 19):
            if ctypes.windll.dwmapi.DwmSetWindowAttribute(
                    hwnd, attribute, ctypes.byref(value),
                    ctypes.sizeof(value)) == 0:
                break
    except Exception:
        pass


def _configure_option_db(root: tk.Misc) -> None:
    family = _fonts["body"].actual("family")
    body_px = abs(int(_fonts["body"].actual("size")))
    for pattern, value in (
        ("*TCombobox*Listbox.background", INPUT),
        ("*TCombobox*Listbox.foreground", TEXT),
        ("*TCombobox*Listbox.selectBackground", ACCENT),
        ("*TCombobox*Listbox.selectForeground", ON_ACCENT),
        ("*TCombobox*Listbox.font", "{%s} %d" % (family, body_px)),
        ("*Menu.background", PANEL),
        ("*Menu.foreground", TEXT),
        ("*Menu.activeBackground", ACCENT),
        ("*Menu.activeForeground", ON_ACCENT),
    ):
        try:
            root.option_add(pattern, value)
        except tk.TclError:
            pass


def _configure_styles(root: tk.Misc) -> None:
    style = ttk.Style(root)
    try:
        if "clam" in style.theme_names():
            style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure(
        ".", background=BG, foreground=TEXT, font=_fonts["body"],
        bordercolor=BORDER, lightcolor=BORDER_LIGHT, darkcolor=BORDER_DARK,
        troughcolor=INPUT, focuscolor=ACCENT, selectbackground=ACCENT,
        selectforeground=ON_ACCENT)
    style.configure("TFrame", background=BG)
    style.configure("Panel.TFrame", background=PANEL)
    style.configure("TLabel", background=BG, foreground=TEXT)
    style.configure("Hint.TLabel", background=BG, foreground=MUTED,
                    font=_fonts["small"])
    style.configure("Path.TLabel", background=BG, foreground=CYAN,
                    font=_fonts["small"])
    style.configure("Title.TLabel", background=BG, foreground=ACCENT_LIGHT,
                    font=_fonts["title"])
    style.configure("Subtitle.TLabel", background=BG, foreground=MUTED,
                    font=_fonts["small"])
    style.configure("Heading.TLabel", background=BG, foreground=CYAN,
                    font=_fonts["head"])
    style.configure("Author.TLabel", background=BG, foreground=ACCENT_LIGHT,
                    font=_fonts["small"])

    style.configure(
        "TButton", background=PANEL_ALT, foreground=TEXT, borderwidth=2,
        relief="raised", padding=(10, 5), focusthickness=1,
        focuscolor=ACCENT, font=_fonts["body"])
    style.map(
        "TButton",
        background=[("disabled", PANEL), ("pressed", ACCENT_DARK),
                    ("active", BORDER)],
        foreground=[("disabled", MUTED), ("pressed", TEXT), ("active", TEXT)],
        bordercolor=[("focus", ACCENT_LIGHT)])
    style.configure(
        "Accent.TButton", background=ACCENT, foreground=ON_ACCENT, borderwidth=2,
        padding=(14, 6), font=_fonts["body"])
    style.map(
        "Accent.TButton",
        background=[("disabled", PANEL_ALT), ("pressed", ACCENT_DARK),
                    ("active", ACCENT_LIGHT)],
        foreground=[("disabled", MUTED), ("pressed", TEXT), ("active", ON_ACCENT)])
    style.configure("Small.TButton", width=0, padding=(6, 4))
    style.configure("Icon.TButton", width=0, padding=(5, 5))

    style.configure(
        "TEntry", fieldbackground=INPUT, foreground=TEXT, bordercolor=BORDER,
        lightcolor=BORDER_LIGHT, darkcolor=BORDER_DARK, borderwidth=2,
        padding=4)
    style.map("TEntry",
              fieldbackground=[("readonly", PANEL)],
              foreground=[("readonly", MUTED)])
    style.configure(
        "TCombobox", fieldbackground=INPUT, background=PANEL_ALT,
        foreground=TEXT, arrowcolor=TEXT, bordercolor=BORDER,
        lightcolor=BORDER_LIGHT, darkcolor=BORDER_DARK, padding=4)
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", INPUT)],
        foreground=[("readonly", TEXT)],
        selectbackground=[("readonly", INPUT)],
        selectforeground=[("readonly", TEXT)])

    style.configure(
        "TCheckbutton", background=BG, foreground=TEXT,
        indicatorbackground=INPUT, indicatorforeground=ACCENT,
        upperbordercolor=BORDER, lowerbordercolor=BORDER_LIGHT,
        focuscolor=ACCENT)
    style.map("TCheckbutton",
              background=[("active", BG)],
              foreground=[("disabled", MUTED)])
    style.configure(
        "TRadiobutton", background=BG, foreground=TEXT,
        indicatorbackground=INPUT, indicatorforeground=ACCENT,
        upperbordercolor=BORDER, lowerbordercolor=BORDER_LIGHT,
        focuscolor=ACCENT)
    style.map("TRadiobutton",
              background=[("active", BG)],
              foreground=[("disabled", MUTED)])

    style.configure(
        "Horizontal.TScale", background=BG, troughcolor=INPUT,
        bordercolor=BORDER, lightcolor=ACCENT_LIGHT, darkcolor=ACCENT_DARK,
        sliderlength=_px(root, 18), gripcount=0)
    style.map("Horizontal.TScale", background=[("active", BG)])

    style.configure(
        "TScrollbar", background=PANEL_ALT, troughcolor=INPUT,
        bordercolor=BORDER, arrowcolor=TEXT, lightcolor=BORDER_LIGHT,
        darkcolor=BORDER_DARK, width=_px(root, 14))
    style.map("TScrollbar", background=[("active", ACCENT)])
    style.configure(
        "Vertical.TScrollbar", background=PANEL_ALT, troughcolor=INPUT,
        bordercolor=BORDER, arrowcolor=TEXT, lightcolor=BORDER_LIGHT,
        darkcolor=BORDER_DARK, width=_px(root, 14))
    style.configure("Card.TFrame", background=PANEL)
    style.configure("Card.TLabel", background=PANEL, foreground=TEXT)
    style.configure("CardHint.TLabel", background=PANEL, foreground=MUTED,
                    font=_fonts["small"])
    style.configure(
        "Card.TCheckbutton", background=PANEL, foreground=TEXT,
        indicatorbackground=INPUT, indicatorforeground=ACCENT,
        upperbordercolor=BORDER, lowerbordercolor=BORDER_LIGHT,
        focuscolor=ACCENT)
    style.map("Card.TCheckbutton",
              background=[("active", PANEL)],
              foreground=[("disabled", MUTED)])
    style.configure(
        "Card.TRadiobutton", background=PANEL, foreground=TEXT,
        indicatorbackground=INPUT, indicatorforeground=ACCENT,
        upperbordercolor=BORDER, lowerbordercolor=BORDER_LIGHT,
        focuscolor=ACCENT)
    style.map("Card.TRadiobutton",
              background=[("active", PANEL)],
              foreground=[("disabled", MUTED)])
    style.configure(
        "Card.Horizontal.TScale", background=PANEL, troughcolor=INPUT,
        bordercolor=BORDER, lightcolor=ACCENT_LIGHT, darkcolor=ACCENT_DARK,
        sliderlength=_px(root, 18), gripcount=0)
    style.map("Card.Horizontal.TScale", background=[("active", PANEL)])
    style.configure("TSeparator", background=BORDER_DARK)


def _retint(widget: tk.Misc, mapping: dict[str, str]) -> None:
    try:
        keys = widget.keys()
    except Exception:
        keys = ()
    for option in keys:
        if option not in _COLOR_OPTIONS:
            continue
        try:
            raw = widget.cget(option)
        except Exception:
            continue
        if not isinstance(raw, str):
            continue
        replacement = mapping.get(raw.upper())
        if replacement:
            try:
                widget.configure(**{option: replacement})
            except Exception:
                pass
    try:
        children = widget.winfo_children()
    except Exception:
        children = ()
    for child in children:
        _retint(child, mapping)


def install_theme(root: tk.Misc) -> None:
    global _installed
    _soften_text(root)
    if not _installed:
        if FONT_FILE.exists():
            if sys.platform == "win32":
                _register_windows(FONT_FILE)
            elif sys.platform == "darwin":
                _register_macos(FONT_FILE)
            else:
                _register_linux(FONT_FILE)

        family = _family(root)
        body_px = _px(root, 12)
        small_px = _px(root, 11)
        head_px = _px(root, 14)
        title_px = _px(root, 26)
        brand_px = _px(root, 19)
        tiny_px = _px(root, 10)

        _fonts.update({
            "body": tkfont.Font(root=root, family=family, size=-body_px),
            "small": tkfont.Font(root=root, family=family, size=-small_px),
            "head": tkfont.Font(root=root, family=family, size=-head_px),
            "title": tkfont.Font(root=root, family=family, size=-title_px),
            "brand": tkfont.Font(root=root, family=family, size=-brand_px),
            "tiny": tkfont.Font(root=root, family=family, size=-tiny_px),
        })

        for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont",
                     "TkHeadingFont", "TkTooltipFont"):
            try:
                tkfont.nametofont(name, root=root).configure(
                    family=family, size=-body_px)
            except tk.TclError:
                pass
        _installed = True

    apply_theme(root, load_saved_theme())


def apply_theme(root: tk.Misc, name: str = "dark") -> None:
    """切换配色；ttk 样式与已有 tk 控件的颜色会一起更新。"""
    global _current
    if name not in THEMES or name == _current:
        return
    old = {key: globals()[key] for key in DARK}
    for key, value in THEMES[name].items():
        globals()[key] = value
    # 这些键与其他键共用色值，但含义不同；它们不参与控件重染色，
    # 以免把背景误当成文字色或按钮前景色。logo 会单独重绘。
    skip = {"LOGO_PAPER", "LOGO_PAGE", "LOGO_FOLD", "LOGO_Z", "LOGO_LINE",
            "ON_ACCENT", "GRID"}
    mapping = {old[key].upper(): THEMES[name][key]
               for key in old if key not in skip}
    _current = name

    try:
        root.configure(bg=BG)
    except tk.TclError:
        pass
    _configure_option_db(root)
    _configure_styles(root)
    _retint(root, mapping)
    for widget in _walk(root):
        size = getattr(widget, "_pixel_mark_size", None)
        if size:
            _draw_mark(widget, size)
    _set_titlebar(root, name == "dark")


def _walk(widget: tk.Misc):
    try:
        children = widget.winfo_children()
    except Exception:
        return
    for child in children:
        yield child
        yield from _walk(child)


def current_theme() -> str:
    return _current or "dark"


def load_saved_theme() -> str:
    try:
        value = _THEME_FILE.read_text(encoding="utf-8").strip()
        if value in THEMES:
            return value
    except Exception:
        pass
    return "dark"


def save_theme(name: str) -> None:
    if name not in THEMES:
        return
    try:
        _SETTINGS_DIR.mkdir(parents=True, exist_ok=True)
        _THEME_FILE.write_text(name, encoding="utf-8")
    except Exception:
        pass


def font(name: str = "body") -> tkfont.Font:
    return _fonts[name]


def _soften_text(window: tk.Misc) -> None:
    """Force grayscale text AA on Windows; ClearType fringes look green."""
    if sys.platform != "win32":
        return
    try:
        window.wm_attributes("-transparentcolor", "#01fe03")
    except tk.TclError:
        pass


def theme_icon(master: tk.Misc, kind: str, color: str) -> tk.PhotoImage:
    """16x16 pixel sun/moon icon, transparent background."""
    img = tk.PhotoImage(master=master, width=16, height=16)
    if kind == "sun":
        rects = [(5, 5, 11, 11),
                 (7, 1, 9, 3), (7, 13, 9, 15),
                 (1, 7, 3, 9), (13, 7, 15, 9),
                 (3, 3, 5, 5), (11, 3, 13, 5),
                 (3, 11, 5, 13), (11, 11, 13, 13)]
    else:
        rects = [(6, 2, 10, 4), (4, 4, 8, 6), (3, 6, 6, 8),
                 (3, 8, 6, 10), (3, 10, 6, 12), (4, 12, 8, 14),
                 (6, 14, 10, 16)]
    for x0, y0, x1, y1 in rects:
        img.put(color, to=(x0, y0, x1, y1))
    return img


def button(parent, text: str, command=None, accent: bool = False, **kwargs):
    return ttk.Button(parent, text=text, command=command,
                      style="Accent.TButton" if accent else "TButton", **kwargs)


def checkbutton(parent, text: str, variable, command=None, **kwargs):
    return tk.Checkbutton(
        parent, text=text, variable=variable, command=command, bg=BG, fg=TEXT,
        activebackground=BG, activeforeground=ACCENT_LIGHT, selectcolor=INPUT,
        relief="flat", bd=0, highlightthickness=0, anchor="w",
        font=font("body"), **kwargs)


def radiobutton(parent, text: str, variable, value, command=None, **kwargs):
    return tk.Radiobutton(
        parent, text=text, variable=variable, value=value, command=command,
        bg=BG, fg=TEXT, activebackground=BG, activeforeground=ACCENT_LIGHT,
        selectcolor=ACCENT, relief="flat", bd=0, highlightthickness=0,
        anchor="w", font=font("body"), **kwargs)


def entry(parent, textvariable=None, show: str = "", width: int | None = None,
          **kwargs):
    """带高对比光标、橙色选中和焦点描边的像素风输入框。"""
    options = dict(
        textvariable=textvariable, show=show,
        bg=INPUT, fg=TEXT, insertbackground=ACCENT_LIGHT, insertwidth=2,
        selectbackground=ACCENT, selectforeground=ON_ACCENT,
        disabledbackground=INPUT, disabledforeground=MUTED,
        readonlybackground=INPUT, relief="flat", bd=0,
        highlightthickness=2, highlightbackground=BORDER,
        highlightcolor=ACCENT_LIGHT, font=font("body"))
    if width is not None:
        options["width"] = width
    options.update(kwargs)
    return tk.Entry(parent, **options)


class Card(tk.Frame):
    """Web 版右侧卡片的桌面实现：粗边框 + 右下块状阴影 + 橙色方点标题。"""

    def __init__(self, parent, title: str):
        super().__init__(parent, bg=BORDER_DARK)
        inner = tk.Frame(self, bg=PANEL, highlightbackground=BORDER,
                         highlightthickness=2, bd=0)
        inner.pack(fill="both", expand=True, padx=(0, 4), pady=(0, 4))
        head = tk.Frame(inner, bg=PANEL)
        head.pack(fill="x", padx=10, pady=(8, 0))
        tk.Label(head, text="■", bg=PANEL, fg=ACCENT,
                 font=font("small")).pack(side="left")
        tk.Label(head, text=title, bg=PANEL, fg=ACCENT_LIGHT,
                 font=font("head")).pack(side="left", padx=(7, 0))
        self.body = tk.Frame(inner, bg=PANEL)
        self.body.pack(fill="both", expand=True, padx=10, pady=(6, 10))
        self.after_idle(self._panelize)

    def _panelize(self):
        def walk(widget):
            for child in widget.winfo_children():
                cls = child.winfo_class()
                try:
                    if cls == "TFrame":
                        child.configure(style="Card.TFrame")
                    elif cls == "TLabel":
                        child.configure(style="Card.TLabel")
                    elif cls == "TCheckbutton":
                        child.configure(style="Card.TCheckbutton")
                    elif cls == "TRadiobutton":
                        child.configure(style="Card.TRadiobutton")
                    elif cls == "TScale":
                        child.configure(style="Card.Horizontal.TScale")
                except tk.TclError:
                    pass
                walk(child)
        walk(self.body)


class PixelDialog(tk.Toplevel):
    """像素风模态窗口；输入框可带“浏览…”选择保存路径。"""

    def __init__(self, parent, title: str, message: str = "", kind: str = "info",
                 show_input: bool = False, initial: str = "",
                 password: bool = False, browse: bool = False,
                 initial_dir: str | None = None,
                 default_name: str | None = None,
                 no_text: str | None = None):
        super().__init__(parent)
        self.withdraw()
        self.result = None
        _soften_text(self)
        self._title = title
        self._browse_dir = initial_dir
        self._browse_name = default_name
        self._var = tk.StringVar(value=initial)
        self._drag = None

        try:
            self.transient(parent)
        except tk.TclError:
            pass
        self.overrideredirect(True)
        self.configure(bg=BORDER_DARK)

        outer = tk.Frame(self, bg=PANEL, highlightthickness=2,
                         highlightbackground=ACCENT_LIGHT, bd=0)
        outer.pack(fill="both", expand=True, padx=(0, 7), pady=(0, 7))

        bar = tk.Frame(outer, bg=PANEL)
        bar.pack(fill="x")
        title_color = RED if kind == "error" else ACCENT_LIGHT
        tk.Label(bar, text=title, bg=PANEL, fg=title_color, anchor="w",
                 font=font("head")).pack(side="left", padx=12, pady=(10, 4))
        ttk.Button(bar, text="×", width=3,
                   command=self._cancel).pack(side="right", padx=6, pady=6)

        body = tk.Frame(outer, bg=PANEL)
        body.pack(fill="both", expand=True, padx=14, pady=10)

        if message:
            self._message = message
            tk.Label(body, text=message, bg=PANEL, fg=MUTED,
                     font=font("body"), justify="left", anchor="w",
                     wraplength=460).pack(fill="x")

        self._entry = None
        if show_input:
            row = tk.Frame(body, bg=PANEL)
            row.pack(fill="x", pady=(10, 0))
            field = entry(row, textvariable=self._var,
                          show="*" if password else "")
            field.pack(side="left", fill="x", expand=True)
            if browse:
                ttk.Button(row, text=i18n.t("浏览…"), command=self._browse).pack(
                    side="left", padx=(8, 0))
            self._entry = field

        actions = tk.Frame(body, bg=PANEL)
        actions.pack(fill="x", pady=(12, 0))
        self._ok = ttk.Button(actions, text=i18n.t("确定"), style="Accent.TButton",
                              command=self._ok_clicked)
        self._ok.pack(side="right")
        if no_text is not None:
            ttk.Button(actions, text=no_text,
                       command=self._cancel).pack(side="right", padx=(0, 8))

        self.bind("<Escape>", lambda _e: self._cancel())
        self.bind("<Return>", lambda _e: self._ok_clicked())
        bar.bind("<ButtonPress-1>", self._drag_start)
        bar.bind("<B1-Motion>", self._drag_move)

        self.update_idletasks()
        w = max(self.winfo_reqwidth(), 400)
        h = self.winfo_reqheight()
        self.geometry(f"{w}x{h}")
        self.update_idletasks()
        if parent is not None and parent.winfo_viewable():
            x = parent.winfo_rootx() + (parent.winfo_width() - w) // 2
            y = parent.winfo_rooty() + (parent.winfo_height() - h) // 3
        else:
            x = (self.winfo_screenwidth() - w) // 2
            y = (self.winfo_screenheight() - h) // 3
        self.geometry(f"+{max(0, x)}+{max(0, y)}")
        self.deiconify()
        self.lift()
        try:
            self.grab_set()
        except tk.TclError:
            pass
        self.focus_force()
        self.after(30, self._focus)

    def _focus(self):
        if self._entry is not None:
            self._entry.focus_set()
            self._entry.select_range(0, "end")
        else:
            self._ok.focus_set()

    def _drag_start(self, event):
        self._drag = (event.x_root - self.winfo_x(),
                      event.y_root - self.winfo_y())

    def _drag_move(self, event):
        if self._drag is None:
            return
        dx, dy = self._drag
        self.geometry(f"+{event.x_root - dx}+{event.y_root - dy}")

    def _browse(self):
        path = filedialog.asksaveasfilename(
            parent=self, title=self._title,
            initialdir=self._browse_dir or os.path.expanduser("~"),
            initialfile=self._browse_name or "",
            defaultextension=".pdf",
            filetypes=[(i18n.t("PDF 文件"), "*.pdf")])
        if path:
            self._var.set(path)

    def _ok_clicked(self):
        self.result = (self._var.get().strip()
                       if self._entry is not None else True)
        self._close()

    def _cancel(self):
        self.result = None if self._entry is not None else False
        self._close()

    def _close(self):
        try:
            self.grab_release()
        except tk.TclError:
            pass
        self.destroy()

    def show(self):
        self.wait_window(self)
        return self.result


def _qr_photo(path: Path, size: int = 128):
    try:
        image = Image.open(path).convert("RGB")
        image.thumbnail((size, size), Image.LANCZOS)
        return ImageTk.PhotoImage(image)
    except Exception:
        return None


class AboutWindow(tk.Toplevel):
    """关于页：版本、许可、作者与赞助二维码，风格与 Web 版一致。"""

    def __init__(self, parent, version: str, author: str = "Max-Zzz"):
        super().__init__(parent)
        self.withdraw()
        self._drag = None
        self._version = version
        self._photos: list = []
        self._checking_update = False
        self._update_queue = None
        _soften_text(self)

        try:
            self.transient(parent)
        except tk.TclError:
            pass
        self.overrideredirect(True)
        self.configure(bg=BORDER_DARK)

        outer = tk.Frame(self, bg=PANEL, highlightthickness=2,
                         highlightbackground=ACCENT_LIGHT, bd=0)
        outer.pack(fill="both", expand=True, padx=(0, 7), pady=(0, 7))

        bar = tk.Frame(outer, bg=PANEL)
        bar.pack(fill="x")
        tk.Label(bar, text=i18n.t("关于 页隐 PDF"), bg=PANEL, fg=ACCENT_LIGHT,
                 anchor="w", font=font("head")).pack(
                     side="left", padx=14, pady=(10, 4))
        ttk.Button(bar, text="×", width=3,
                   command=self._close).pack(side="right", padx=6, pady=6)

        body = tk.Frame(outer, bg=PANEL)
        body.pack(fill="both", expand=True, padx=16, pady=12)

        head = tk.Frame(body, bg=PANEL)
        head.pack(fill="x")
        mark = pixel_mark(head, 46)
        mark.configure(bg=PANEL)
        mark.pack(side="left", padx=(0, 12))
        name_box = tk.Frame(head, bg=PANEL)
        name_box.pack(side="left")
        tk.Label(name_box, text="页隐 PDF", bg=PANEL, fg=ACCENT_LIGHT,
                 font=font("title")).pack(anchor="w")
        tk.Label(name_box,
                 text=i18n.t("本地优先的 PDF 隐私处理工具"),
                 bg=PANEL, fg=MUTED, font=font("small")).pack(
                     anchor="w", pady=(2, 0))

        tk.Label(body,
                 text=i18n.t("页隐 PDF 是一款本地优先的 PDF 隐私工具：框选马赛克、自动打码、文字/图片水印、压缩与 AES-256 加密导出。所有处理都在你的电脑或 NAS 上完成，文件不会上传互联网。"),
                 bg=PANEL, fg=TEXT, font=font("body"), justify="left",
                 anchor="w", wraplength=480).pack(fill="x", pady=(12, 8))

        meta = tk.Frame(body, bg=PANEL)
        meta.pack(fill="x")
        meta_labels = [i18n.t("版本"), i18n.t("作者"),
                       i18n.t("许可"), i18n.t("技术")]
        meta_width = max(5, *(len(text) for text in meta_labels))
        for label, value, color in (
                (meta_labels[0], "v%s" % version, ACCENT_LIGHT),
                (meta_labels[1], author, ACCENT_LIGHT),
                (meta_labels[2], "AGPL-3.0", TEXT),
                (meta_labels[3], "Python · PyMuPDF · Pillow", TEXT)):
            row = tk.Frame(meta, bg=PANEL)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=label, bg=PANEL, fg=MUTED, width=meta_width,
                     anchor="w", font=font("small")).pack(side="left")
            tk.Label(row, text=value, bg=PANEL, fg=color,
                     anchor="w", font=font("small")).pack(side="left")

        tk.Frame(body, height=2, bg=BORDER).pack(fill="x", pady=(12, 10))
        tk.Label(body, text=i18n.t("支持作者"), bg=PANEL, fg=ACCENT_LIGHT,
                 anchor="w", font=font("head")).pack(fill="x")
        tk.Label(body,
                 text=i18n.t("如果这个工具帮到了你，欢迎请作者喝杯咖啡。"),
                 bg=PANEL, fg=MUTED, anchor="w",
                 font=font("small")).pack(fill="x", pady=(2, 8))

        sponsors = tk.Frame(body, bg=PANEL)
        sponsors.pack(fill="x")
        sponsor_dir = APP_DIR / "assets" / "sponsor"
        if not sponsor_dir.is_dir():
            sponsor_dir = APP_DIR / "docs" / "sponsor"
        for name, filename in ((i18n.t("微信支付"), "wechat-pay-qr.jpg"),
                               (i18n.t("支付宝"), "alipay-qr.jpg"),
                               (i18n.t("爱发电"), "afdian-qr.jpg")):
            cell = tk.Frame(sponsors, bg=PANEL)
            cell.pack(side="left", expand=True)
            path = sponsor_dir / filename
            photo = _qr_photo(path, 200)
            if photo is not None:
                self._photos.append(photo)
                thumb = tk.Label(cell, image=photo, bg=PANEL, bd=0,
                                 cursor="hand2")
                thumb.pack()
                thumb.bind("<Button-1>",
                           lambda _e, p=path, n=name: self._show_qr(p, n))
            else:
                tk.Label(cell, text=i18n.t("二维码缺失"), bg=PANEL, fg=MUTED,
                         width=16, height=7, font=font("small")).pack()
            caption = tk.Label(cell, text=name, bg=PANEL, fg=TEXT,
                               font=font("small"),
                               cursor="hand2" if photo is not None else "")
            caption.pack(pady=(4, 0))
            if photo is not None:
                caption.bind("<Button-1>",
                             lambda _e, p=path, n=name: self._show_qr(p, n))
        tk.Label(body, text=i18n.t("点击二维码可放大"), bg=PANEL, fg=MUTED,
                 font=font("small")).pack(fill="x", pady=(4, 0))

        actions = tk.Frame(body, bg=PANEL)
        actions.pack(fill="x", pady=(12, 0))
        self._check_btn = ttk.Button(actions, text=i18n.t("检查更新"),
                                     command=self._check_update)
        self._check_btn.pack(side="left")
        auto_state = update_check.load_state().get("auto", True)
        self._auto_var = tk.BooleanVar(value=bool(auto_state))
        ttk.Checkbutton(actions, text=i18n.t("启动时自动检查更新"),
                        variable=self._auto_var, style="Card.TCheckbutton",
                        command=self._toggle_auto).pack(side="left", padx=(12, 0))
        ttk.Button(actions, text=i18n.t("关闭"), style="Accent.TButton",
                   command=self._close).pack(side="right")

        self.bind("<Escape>", lambda _e: self._close())
        bar.bind("<ButtonPress-1>", self._drag_start)
        bar.bind("<B1-Motion>", self._drag_move)
        self.bind("<Destroy>", lambda _e: None)

        self.update_idletasks()
        w = max(self.winfo_reqwidth(), 560)
        h = self.winfo_reqheight()
        self.geometry(f"{w}x{h}")
        self.update_idletasks()
        if parent is not None and parent.winfo_viewable():
            x = parent.winfo_rootx() + (parent.winfo_width() - w) // 2
            y = parent.winfo_rooty() + (parent.winfo_height() - h) // 2
        else:
            x = (self.winfo_screenwidth() - w) // 2
            y = (self.winfo_screenheight() - h) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")
        self.deiconify()
        self.lift()
        try:
            self.grab_set()
        except tk.TclError:
            pass
        self.focus_force()

    def _drag_start(self, event):
        self._drag = (event.x_root - self.winfo_x(),
                      event.y_root - self.winfo_y())

    def _drag_move(self, event):
        if self._drag is None:
            return
        dx, dy = self._drag
        self.geometry(f"+{event.x_root - dx}+{event.y_root - dy}")

    def _toggle_auto(self):
        state = update_check.load_state()
        state["auto"] = bool(self._auto_var.get())
        update_check.save_state(state)

    def _check_update(self):
        if self._checking_update:
            return
        self._checking_update = True
        self._check_btn.configure(text=i18n.t("正在检查更新…"), state="disabled")
        self._update_queue = queue.Queue()

        def work():
            try:
                result = update_check.check(self._version)
            except Exception:
                result = {"ok": False, "current": self._version}
            self._update_queue.put(result)

        threading.Thread(target=work, daemon=True).start()
        self.after(100, self._poll_check_update)

    def _poll_check_update(self):
        if not self.winfo_exists():
            return
        try:
            result = self._update_queue.get_nowait()
        except queue.Empty:
            self.after(100, self._poll_check_update)
            return
        self._checking_update = False
        self._check_btn.configure(text=i18n.t("检查更新"), state="normal")
        self._finish_check_update(result)

    def _finish_check_update(self, result):
        state = update_check.load_state()
        state["last_check"] = time.time()
        update_check.save_state(state)
        if not result.get("ok"):
            PixelDialog(self, i18n.t("检查更新失败"),
                        i18n.t("无法连接更新服务器，请检查网络后重试。"),
                        kind="error").show()
            self._regrab()
            return
        if not result.get("has_update"):
            PixelDialog(self, i18n.t("已是最新版本"),
                        i18n.t("当前版本 v{version} 已是最新版本。").format(
                            version=self._version),
                        kind="info").show()
            self._regrab()
            return
        win = UpdateAvailableWindow(self, result, on_skip=self._skip_version)
        self.wait_window(win)
        self._regrab()

    def _regrab(self):
        try:
            self.grab_set()
        except tk.TclError:
            pass

    def _skip_version(self, version: str):
        state = update_check.load_state()
        state["skipped"] = version
        update_check.save_state(state)

    def _show_qr(self, path: Path, name: str):
        win = QrZoomWindow(self, path, name)
        self.wait_window(win)
        try:
            self.grab_set()
        except tk.TclError:
            pass

    def _close(self):
        try:
            self.grab_release()
        except tk.TclError:
            pass
        self.destroy()


class UpdateAvailableWindow(tk.Toplevel):
    """发现新版本：显示发布日期、更新说明，以及下载 / 跳过按钮。"""

    def __init__(self, parent, info: dict, on_skip=None):
        super().__init__(parent)
        self.withdraw()
        self._drag = None
        self._info = info
        self._on_skip = on_skip
        _soften_text(self)

        try:
            self.transient(parent)
        except tk.TclError:
            pass
        self.overrideredirect(True)
        self.configure(bg=BORDER_DARK)

        outer = tk.Frame(self, bg=PANEL, highlightthickness=2,
                         highlightbackground=ACCENT_LIGHT, bd=0)
        outer.pack(fill="both", expand=True, padx=(0, 7), pady=(0, 7))

        bar = tk.Frame(outer, bg=PANEL)
        bar.pack(fill="x")
        version = info.get("version") or ""
        tk.Label(bar,
                 text=i18n.t("发现新版本 v{version}").format(version=version),
                 bg=PANEL, fg=ACCENT_LIGHT, anchor="w",
                 font=font("head")).pack(side="left", padx=14, pady=(10, 4))
        ttk.Button(bar, text="×", width=3,
                   command=self._close).pack(side="right", padx=6, pady=6)

        body = tk.Frame(outer, bg=PANEL)
        body.pack(fill="both", expand=True, padx=16, pady=12)

        meta = i18n.t("当前版本 v{current} → 最新版本 v{latest}").format(
            current=info.get("current", ""), latest=version)
        published = info.get("published") or ""
        if published:
            meta += "   ·   " + i18n.t("发布日期：{date}").format(date=published)
        tk.Label(body, text=meta, bg=PANEL, fg=MUTED, anchor="w",
                 font=font("small")).pack(fill="x")

        tk.Label(body, text=i18n.t("更新说明"), bg=PANEL, fg=ACCENT_LIGHT,
                 anchor="w", font=font("head")).pack(fill="x", pady=(10, 4))

        notes_box = tk.Frame(body, bg=PANEL)
        notes_box.pack(fill="both", expand=True)
        notes = tk.Text(notes_box, height=11, width=54, wrap="word",
                        bg=INPUT, fg=TEXT, insertbackground=TEXT, bd=0,
                        highlightthickness=2, highlightbackground=BORDER,
                        font=font("small"), padx=8, pady=6)
        scroll = ttk.Scrollbar(notes_box, orient="vertical",
                               command=notes.yview)
        notes.configure(yscrollcommand=scroll.set)
        notes.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        notes.insert("1.0", info.get("notes") or i18n.t("暂无更新说明"))
        notes.configure(state="disabled")

        actions = tk.Frame(body, bg=PANEL)
        actions.pack(fill="x", pady=(12, 0))
        ttk.Button(actions, text=i18n.t("前往下载"), style="Accent.TButton",
                   command=self._download).pack(side="right")
        if on_skip is not None:
            ttk.Button(actions, text=i18n.t("跳过此版本"),
                       command=self._skip).pack(side="right", padx=(0, 8))
        ttk.Button(actions, text=i18n.t("关闭"), command=self._close).pack(
            side="right", padx=(0, 8))

        self.bind("<Escape>", lambda _e: self._close())
        bar.bind("<ButtonPress-1>", self._drag_start)
        bar.bind("<B1-Motion>", self._drag_move)

        self.update_idletasks()
        w = max(self.winfo_reqwidth(), 580)
        h = self.winfo_reqheight()
        self.geometry(f"{w}x{h}")
        self.update_idletasks()
        if parent is not None and parent.winfo_viewable():
            x = parent.winfo_rootx() + (parent.winfo_width() - w) // 2
            y = parent.winfo_rooty() + (parent.winfo_height() - h) // 2
        else:
            x = (self.winfo_screenwidth() - w) // 2
            y = (self.winfo_screenheight() - h) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")
        self.deiconify()
        self.lift()
        try:
            self.grab_set()
        except tk.TclError:
            pass
        self.focus_force()

    def _drag_start(self, event):
        self._drag = (event.x_root - self.winfo_x(),
                      event.y_root - self.winfo_y())

    def _drag_move(self, event):
        if self._drag is None:
            return
        dx, dy = self._drag
        self.geometry(f"+{event.x_root - dx}+{event.y_root - dy}")

    def _download(self):
        url = self._info.get("url") or ""
        if url:
            try:
                webbrowser.open(url)
            except Exception:
                pass

    def _skip(self):
        if self._on_skip is not None:
            self._on_skip(self._info.get("version") or "")
        self._close()

    def _close(self):
        try:
            self.grab_release()
        except tk.TclError:
            pass
        self.destroy()


class QrZoomWindow(tk.Toplevel):
    """单张赞助二维码的放大视图。"""

    def __init__(self, parent, image_path, title: str):
        super().__init__(parent)
        self.withdraw()
        self._drag = None
        self._photo = None
        _soften_text(self)

        try:
            self.transient(parent)
        except tk.TclError:
            pass
        self.overrideredirect(True)
        self.configure(bg=BORDER_DARK)

        outer = tk.Frame(self, bg=PANEL, highlightthickness=2,
                         highlightbackground=ACCENT_LIGHT, bd=0)
        outer.pack(fill="both", expand=True, padx=(0, 7), pady=(0, 7))

        bar = tk.Frame(outer, bg=PANEL)
        bar.pack(fill="x")
        tk.Label(bar, text=title, bg=PANEL, fg=ACCENT_LIGHT, anchor="w",
                 font=font("head")).pack(side="left", padx=14, pady=(10, 4))
        ttk.Button(bar, text="×", width=3,
                   command=self._close).pack(side="right", padx=6, pady=6)

        body = tk.Frame(outer, bg=PANEL)
        body.pack(fill="both", expand=True, padx=14, pady=(6, 12))
        photo = _qr_photo(Path(image_path), 560)
        if photo is None:
            tk.Label(body, text=i18n.t("二维码缺失"), bg=PANEL, fg=MUTED,
                     width=24, height=8, font=font("small")).pack(
                         padx=20, pady=20)
        else:
            self._photo = photo
            frame = tk.Frame(body, bg=BORDER_DARK, bd=0)
            frame.pack()
            tk.Label(frame, image=photo, bg="#ffffff", bd=0).pack(
                padx=2, pady=2)

        actions = tk.Frame(body, bg=PANEL)
        actions.pack(fill="x", pady=(12, 0))
        ttk.Button(actions, text=i18n.t("关闭"), style="Accent.TButton",
                   command=self._close).pack(side="right")

        self.bind("<Escape>", lambda _e: self._close())
        bar.bind("<ButtonPress-1>", self._drag_start)
        bar.bind("<B1-Motion>", self._drag_move)

        self.update_idletasks()
        w = max(self.winfo_reqwidth(), 320)
        h = self.winfo_reqheight()
        self.geometry(f"{w}x{h}")
        self.update_idletasks()
        if parent is not None and parent.winfo_viewable():
            x = parent.winfo_rootx() + (parent.winfo_width() - w) // 2
            y = parent.winfo_rooty() + (parent.winfo_height() - h) // 2
        else:
            x = (self.winfo_screenwidth() - w) // 2
            y = (self.winfo_screenheight() - h) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")
        self.deiconify()
        self.lift()
        try:
            self.grab_set()
        except tk.TclError:
            pass
        self.focus_force()

    def _drag_start(self, event):
        self._drag = (event.x_root - self.winfo_x(),
                      event.y_root - self.winfo_y())

    def _drag_move(self, event):
        if self._drag is None:
            return
        dx, dy = self._drag
        self.geometry(f"+{event.x_root - dx}+{event.y_root - dy}")

    def _close(self):
        try:
            self.grab_release()
        except tk.TclError:
            pass
        self.destroy()


_dialog_root = None


def install_dialogs(root: tk.Misc) -> None:
    """将 tkinter 的系统弹窗替换为像素风弹窗。"""
    global _dialog_root
    _dialog_root = root
    import tkinter.messagebox as mb
    import tkinter.simpledialog as sd

    def _parent(kwargs):
        parent = kwargs.get("parent")
        return parent if parent is not None else _dialog_root

    def showerror(title=None, message=None, **kwargs):
        text = message or ""
        if len(text) > 1600:
            text = text[:1600] + "\n…"
        PixelDialog(_parent(kwargs), title or i18n.t("错误"), text,
                    kind="error").show()

    def showinfo(title=None, message=None, **kwargs):
        PixelDialog(_parent(kwargs), title or i18n.t("提示"), message or "",
                    kind="info").show()

    def showwarning(title=None, message=None, **kwargs):
        PixelDialog(_parent(kwargs), title or i18n.t("提示"), message or "",
                    kind="question").show()

    def askyesno(title=None, message=None, **kwargs):
        return bool(PixelDialog(_parent(kwargs), title or i18n.t("确认"),
                                message or "", kind="question",
                                no_text=i18n.t("取消")).show())

    def askstring(title=None, prompt=None, **kwargs):
        return PixelDialog(
            _parent(kwargs), title or i18n.t("输入"), prompt or "",
            show_input=True, initial=kwargs.get("initialvalue", ""),
            password=kwargs.get("show") == "*", no_text=i18n.t("取消")).show()

    mb.showerror = showerror
    mb.showinfo = showinfo
    mb.showwarning = showwarning
    mb.askyesno = askyesno
    sd.askstring = askstring


def error(parent, title: str, message: str) -> None:
    PixelDialog(parent, title, message, kind="error").show()


def info(parent, title: str, message: str) -> None:
    PixelDialog(parent, title, message, kind="info").show()


def confirm(parent, title: str, message: str) -> bool:
    return bool(PixelDialog(parent, title, message, kind="question",
                            no_text=i18n.t("取消")).show())


def _draw_mark(canvas: tk.Canvas, size: int) -> None:
    canvas.delete("all")
    s = size / 32.0

    def rect(x, y, w, h, color):
        canvas.create_rectangle(x * s, y * s, (x + w) * s, (y + h) * s,
                                fill=color, outline="")

    rect(9, 2, 18, 24, LOGO_PAPER)
    rect(13, 3, 12, 3, LOGO_PAGE)
    rect(4, 5, 20, 25, LOGO_Z)
    for y in range(6, 30):
        if y < 11:
            rect(5, y, 13 + (y - 6), 1, LOGO_PAGE)
            rect(18 + (y - 6), y, 5 - (y - 6), 1, LOGO_FOLD)
        else:
            rect(5, y, 18, 1, LOGO_PAGE)
    rect(9, 11, 12, 3, LOGO_Z)
    for i in range(4):
        rect(18 - 3 * i, 14 + 3 * i, 3, 3, LOGO_Z)
    rect(8, 23, 12, 3, LOGO_Z)


def pixel_mark(parent, size: int = 36) -> tk.Canvas:
    canvas = tk.Canvas(parent, width=size, height=size, bg=BG,
                       highlightthickness=0, bd=0)
    canvas._pixel_mark_size = size
    _draw_mark(canvas, size)
    return canvas
