# -*- coding: utf-8 -*-
"""页隐 PDF 桌面版文案与语言切换。

中文原文作为键；界面始终先按中文构建，再套用当前语言。
capture() 记录控件的中文原文，retranslate() 在切换语言时原地更新，
因此已打开的 PDF、页码、框选和全部设置都不会丢失。
"""

import os
import tkinter as tk
from pathlib import Path

LANGS = [
    ("zh", "中文"),
    ("en", "English"),
    ("fr", "Français"),
    ("ko", "한국어"),
    ("ja", "日本語"),
]
LANG_BY_CODE = dict(LANGS)
CODE_BY_NAME = {name: code for code, name in LANGS}

_LANG_FILE = Path(os.environ.get("APPDATA") or Path.home()) / "YeYinPDF" / "lang.txt"


def _load() -> str:
    try:
        code = _LANG_FILE.read_text(encoding="utf-8").strip()
    except Exception:
        return "zh"
    return code if code in LANG_BY_CODE else "zh"


_current = _load()


def current() -> str:
    return _current


def current_name() -> str:
    return LANG_BY_CODE.get(_current, "中文")


def set_language(code: str) -> None:
    global _current
    if code not in LANG_BY_CODE:
        return
    _current = code
    try:
        _LANG_FILE.parent.mkdir(parents=True, exist_ok=True)
        _LANG_FILE.write_text(code, encoding="utf-8")
    except Exception:
        pass


def t(source: str) -> str:
    if _current == "zh":
        return source
    return TRANSLATIONS.get(_current, {}).get(source, source)


# 仅键集合：用于 capture() 判断某个控件文字是否是待翻译文案
_SOURCES = None


def _sources():
    global _SOURCES
    if _SOURCES is None:
        _SOURCES = set()
        for catalog in TRANSLATIONS.values():
            _SOURCES.update(catalog)
    return _SOURCES


def _walk(widget):
    try:
        children = widget.winfo_children()
    except Exception:
        return
    for child in children:
        yield child
        yield from _walk(child)


def capture(root: tk.Misc) -> None:
    """记录中文界面里每个静态控件的中文原文。"""
    sources = _sources()
    for widget in _walk(root):
        try:
            keys = widget.keys()
        except Exception:
            continue
        if "text" not in keys:
            continue
        try:
            if widget.cget("textvariable"):
                continue
            text = widget.cget("text")
        except Exception:
            continue
        if text in sources:
            widget._i18n_key = text


def retranslate(root: tk.Misc) -> None:
    """按当前语言原地更新所有已记录控件。"""
    for widget in _walk(root):
        key = getattr(widget, "_i18n_key", None)
        if not key:
            continue
        try:
            widget.configure(text=t(key))
        except Exception:
            pass


TRANSLATIONS = {
    "en": {
        # header / footer
        "LOCAL FIRST  //  本地处理 · 不上传互联网":
            "LOCAL FIRST  //  ON-DEVICE · NEVER UPLOADED",
        "打开 PDF": "Open PDF",
        "导出 PDF": "Export PDF",
        "未打开文件": "No file open",
        "导出质量": "Export quality",
        "就绪": "Ready",
        "本地处理 · 不上传互联网 · BY {author} · v{version}":
            "On-device · never uploaded · BY {author} · v{version}",
        # cards
        "01 // 水印": "01 // WATERMARK",
        "02 // 马赛克": "02 // MOSAIC",
        "03 // 自动打码": "03 // AUTO REDACT",
        "04 // 压缩": "04 // COMPRESS",
        "05 // 输出加密": "05 // ENCRYPTION",
        # watermark
        "文字": "Text",
        "图片": "Image",
        "字体": "Font",
        "大小": "Size",
        "角度": "Angle",
        "不透明度": "Opacity",
        "颜色": "Color",
        "平铺水印": "Tile watermark",
        "平铺间距": "Tile spacing",
        "位置": "Position",
        "未选择": "Not selected",
        "选择…": "Choose…",
        "清除": "Clear",
        "图片宽度": "Image width",
        "预设": "Preset",
        "保存预设…": "Save preset…",
        "删除预设": "Delete preset",
        "黑体": "Sans",
        "宋体": "Serif",
        "粗黑体": "Black",
        "居中": "Center",
        "左上": "Top left",
        "右上": "Top right",
        "左下": "Bottom left",
        "右下": "Bottom right",
        # mosaic
        "强度": "Strength",
        "在上方页面上按住左键拖动，框选要打码的区域。":
            "Drag with the left mouse button on the page above to select an area to redact.",
        "撤销框选": "Undo box",
        "清除本页": "Clear page",
        "清除全部": "Clear all",
        "删除选中框": "Delete selected",
        "应用到所有页": "Apply to all pages",
        # auto redact
        "手机号": "Phone (CN)",
        "身份证号": "ID (CN)",
        "邮箱": "Email",
        "自定义": "Custom",
        "正则表达式": "Regular expression",
        "查找并打码": "Find & redact",
        "在所有页面搜索匹配文字并打码，误选的框可点选后删除。":
            "Search every page for matching text and redact it; click a wrong box to delete it.",
        # compression
        "无损压缩": "Lossless",
        "平衡压缩": "Balanced",
        "强力压缩": "Strong",
        "三档主要压缩内嵌图片；纯文字 PDF 差异很小。":
            "The three levels mainly recompress embedded images; text-only PDFs change very little.",
        "打开 PDF 后显示整份文件的预估大小":
            "Open a PDF to see the estimated size",
        "压缩并保存…": "Compress & save…",
        # encryption
        "导出/压缩时加密（AES-256）": "Encrypt on export/compress (AES-256)",
        "密码": "Password",
        "确认": "Confirm",
        "密码只保存在内存中，不写入磁盘；请牢记密码。":
            "The password stays in memory and is never written to disk. Keep it safe.",
        # file / dialogs
        "选择水印图片": "Choose watermark image",
        "所有文件": "All files",
        "PDF 文件": "PDF files",
        "保存水印预设": "Save watermark preset",
        "预设名称：": "Preset name: ",
        "我的预设": "My preset",
        "已应用水印预设：{name}": "Applied watermark preset: {name}",
        "已保存水印预设：{name}": "Saved watermark preset: {name}",
        "删除水印预设「{name}」？": "Delete watermark preset \"{name}\"?",
        "已删除水印预设：{name}": "Deleted watermark preset: {name}",
        "密码为空": "Password is empty",
        "已勾选加密，但密码为空。":
            "Encryption is on, but the password is empty.",
        "密码不一致": "Passwords do not match",
        "两次输入的密码不一致。": "The two passwords do not match.",
        "选择 PDF": "Choose PDF",
        "打开失败": "Could not open",
        "无法读取这个文件：\n{exc}\n\n请确认文件未被占用、路径可访问。":
            "Could not read this file:\n{exc}\n\nMake sure it is not in use and the path is accessible.",
        "导入失败：不是 PDF 文件": "Import failed: not a PDF file",
        "无法导入": "Cannot import",
        "这个文件不是 PDF，无法导入。\n\n请选择 .pdf 文件；其他格式请先转换为 PDF。\n图片可在右侧「01 // 水印」中选择作为图片水印。":
            "This file is not a PDF and cannot be imported.\n\nChoose a .pdf file; convert other formats to PDF first.\nImages can be used as an image watermark from “01 // WATERMARK” on the right.",
        "需要密码": "Password required",
        "该 PDF 已加密，请输入打开密码：": "Enter the open password:",
        "密码错误，无法打开。": "Wrong password. Could not open.",
        "无法解密这个 PDF：\n{exc}": "Could not decrypt this PDF:\n{exc}",
        "无法打开这个 PDF：\n{exc}": "Could not open this PDF:\n{exc}",
        "无法打开这个 PDF：文件可能已损坏、不是有效的 PDF，或使用了不支持的加密方式。\n\n{exc}":
            "Could not open this PDF: the file may be damaged, not a valid PDF, or use an unsupported encryption method.\n\n{exc}",
        "这个 PDF 的加密方式不受支持，无法安全解密。":
            "This PDF uses an unsupported encryption method and cannot be decrypted safely.",
        "该 PDF 没有页面。": "This PDF has no pages.",
        "解密后的内容校验失败，无法安全打开这个 PDF。":
            "Decrypted content failed validation and cannot be opened safely.",
        "已打开：{name}": "Opened: {name}",
        "已打开：{name}（已解密，保存时默认沿用密码加密）":
            "Opened: {name} (decrypted; export will reuse the password)",
        "已删除选中的马赛克框": "Deleted the selected mosaic box",
        "提示": "Notice",
        "本页还没有马赛克框。": "No mosaic boxes on this page yet.",
        "当前文档只有一页": "This document has only one page",
        "把本页的 {count} 个框应用到全部 {pages} 页？\n其他页原有的框会被替换。":
            "Apply the {count} boxes from this page to all {pages} pages?\nExisting boxes on other pages will be replaced.",
        "已把本页的框应用到全部 {pages} 页":
            "Applied this page's boxes to all {pages} pages",
        "请先打开一个 PDF 文件。": "Open a PDF first.",
        "请输入要打码的关键词或正则表达式。":
            "Enter a keyword or regular expression to redact.",
        "表达式错误": "Pattern error",
        "正则表达式无效：{exc}": "Invalid regular expression: {exc}",
        "自动打码：没有找到匹配的文字": "Auto redact: no matches found",
        "没有命中": "No matches",
        "所有页面里都没有找到匹配的文字。":
            "No matching text was found on any page.",
        "自动打码：{count} 处（涉及 {pages} 页），误选可点选删除":
            "Auto redact: {count} matches on {pages} page(s); click a wrong box to delete it",
        # compression estimate / output
        "预估失败：{err}": "Estimate failed: {err}",
        "未知错误": "Unknown error",
        "正在计算整份文件的预估大小…": "Calculating the estimated size…",
        "整份预估 {size}\n原文件 {orig}，{sign}{pct}%":
            "Estimated total {size}\nOriginal {orig}, {sign}{pct}%",
        "整份预估 {size}": "Estimated total {size}",
        "\n没有内嵌图片，三档压缩结果接近":
            "\nNo embedded images; all three levels are similar",
        "保存位置：可直接输入完整路径，或点击「浏览…」选择文件夹和文件名。":
            "Save location: type a full path, or click “Browse…” to choose a folder and file name.",
        "取消": "Cancel",
        "路径无效": "Invalid path",
        "目标文件夹不存在：\n{folder}\n\n请重新选择保存位置。":
            "The target folder does not exist:\n{folder}\n\nChoose another save location.",
        "无法保存": "Cannot save",
        "不能覆盖原文件，请换一个文件名或文件夹。":
            "The original file cannot be overwritten. Choose another file name or folder.",
        "覆盖文件": "Overwrite file",
        "文件已存在，是否覆盖？\n{path}":
            "The file already exists. Overwrite it?\n{path}",
        "压缩并保存": "Compress & save",
        "{stem}_压缩.pdf": "{stem}_compressed.pdf",
        "不能覆盖原文件，请换一个文件名。":
            "The original file cannot be overwritten. Choose another file name.",
        "压缩失败": "Compression failed",
        "（AES-256 加密）": " (AES-256)",
        "已保存{note}：{path}\n\n{sizes}": "Saved{note}: {path}\n\n{sizes}",
        "\n\n压缩后没有变小，原文件可能已经很紧凑，可以试试强力压缩。":
            "\n\nThe file did not get smaller; it may already be compact. Try Strong compression.",
        "已压缩：{sizes}": "Compressed: {sizes}",
        "压缩完成": "Compression complete",
        "{stem}_已处理.pdf": "{stem}_processed.pdf",
        "无法导出": "Cannot export",
        "正在导出 {done} / {total} 页…": "Exporting {done} / {total} pages…",
        "导出失败": "Export failed",
        "已导出{note}：{path}": "Exported{note}: {path}",
        "导出完成": "Export complete",
        "已导出{note}：\n{path}": "Exported{note}:\n{path}",
        # page / status / drop
        "第 {page} / {pages} 页": "Page {page} / {pages}",
        "本页马赛克：{count} 处": "Mosaic boxes on this page: {count}",
        "只能拖入 PDF 文件。\n\n其他格式请先转换为 PDF；图片可在右侧「01 // 水印」中选择作为图片水印。":
            "Only PDF files can be dropped.\n\nConvert other formats to PDF first; images can be used as an image watermark from “01 // WATERMARK” on the right.",
        "打开一个 PDF 文件开始\n也可以把 PDF 直接拖进窗口":
            "Open a PDF to get started\nYou can also drop a PDF into the window",
        "程序错误": "Program error",
        # core errors
        "该 PDF 已加密，请先用密码打开后再压缩。":
            "This PDF is encrypted. Open it with its password before compressing.",
        "缺少 pypdf 库，无法加密输出":
            "The pypdf library is missing; encrypted output is unavailable.",
        "内部错误：输出文件不应已加密":
            "Internal error: the output file should not already be encrypted.",
        "校验失败：生成的加密 PDF 无法用设定密码打开":
            "Validation failed: the encrypted PDF cannot be opened with the set password.",
        "校验失败：生成的 PDF 无法读取（{exc}）":
            "Validation failed: the generated PDF cannot be read ({exc}).",
        "校验失败：生成的 PDF 没有页面":
            "Validation failed: the generated PDF has no pages.",
        # about / dialogs
        "关于 页隐 PDF": "About Yeyin PDF",
        "本地优先的 PDF 隐私处理工具": "A local-first PDF privacy tool",
        "页隐 PDF 是一款本地优先的 PDF 隐私工具：框选马赛克、自动打码、文字/图片水印、压缩与 AES-256 加密导出。所有处理都在你的电脑或 NAS 上完成，文件不会上传互联网。":
            "Yeyin PDF is a local-first privacy tool for PDFs: mosaic, auto redaction, text/image watermarks, compression and AES-256 encrypted export. Everything runs on your computer or NAS; files are never uploaded.",
        "版本": "Version",
        "作者": "Author",
        "许可": "License",
        "技术": "Tech",
        "支持作者": "Sponsor the author",
        "点击二维码可放大": "Click a QR code to enlarge it",
        "如果这个工具帮到了你，欢迎请作者喝杯咖啡。":
            "If this tool has helped you, you're welcome to buy the author a coffee.",
        "微信支付": "WeChat Pay",
        "支付宝": "Alipay",
        "爱发电": "Afdian",
        "二维码缺失": "QR code missing",
        "关闭": "Close",
        "检查更新": "Check for updates",
        "正在检查更新…": "Checking for updates…",
        "启动时自动检查更新": "Check for updates on startup",
        "检查更新失败": "Update check failed",
        "无法连接更新服务器，请检查网络后重试。":
            "Could not reach the update server. Check your network and try again.",
        "已是最新版本": "You're up to date",
        "当前版本 v{version} 已是最新版本。": "Version v{version} is up to date.",
        "发现新版本 v{version}": "New version v{version} available",
        "当前版本 v{current} → 最新版本 v{latest}":
            "Current v{current} → Latest v{latest}",
        "发布日期：{date}": "Released: {date}",
        "更新说明": "Release notes",
        "暂无更新说明": "No release notes.",
        "前往下载": "Download",
        "跳过此版本": "Skip this version",
        "错误": "Error",
        "输入": "Input",
        "确定": "OK",
        "浏览…": "Browse…",
    },
    "fr": {
        "LOCAL FIRST  //  本地处理 · 不上传互联网":
            "LOCAL FIRST  //  TRAITEMENT LOCAL · AUCUN ENVOI",
        "打开 PDF": "Ouvrir un PDF",
        "导出 PDF": "Exporter le PDF",
        "未打开文件": "Aucun fichier ouvert",
        "导出质量": "Qualité d'export",
        "就绪": "Prêt",
        "本地处理 · 不上传互联网 · BY {author} · v{version}":
            "Traitement local · aucun envoi · BY {author} · v{version}",
        "01 // 水印": "01 // FILIGRANE",
        "02 // 马赛克": "02 // MOSAÏQUE",
        "03 // 自动打码": "03 // MASQUAGE AUTO",
        "04 // 压缩": "04 // COMPRESSION",
        "05 // 输出加密": "05 // CHIFFREMENT",
        "文字": "Texte",
        "图片": "Image",
        "字体": "Police",
        "大小": "Taille",
        "角度": "Angle",
        "不透明度": "Opacité",
        "颜色": "Couleur",
        "平铺水印": "Filigrane répété",
        "平铺间距": "Espacement",
        "位置": "Position",
        "未选择": "Aucune",
        "选择…": "Choisir…",
        "清除": "Effacer",
        "图片宽度": "Largeur de l'image",
        "预设": "Préréglage",
        "保存预设…": "Enregistrer…",
        "删除预设": "Supprimer",
        "黑体": "Sans",
        "宋体": "Serif",
        "粗黑体": "Gras",
        "居中": "Centre",
        "左上": "Haut gauche",
        "右上": "Haut droite",
        "左下": "Bas gauche",
        "右下": "Bas droite",
        "强度": "Intensité",
        "在上方页面上按住左键拖动，框选要打码的区域。":
            "Faites glisser avec le bouton gauche sur la page ci-dessus pour sélectionner une zone à masquer.",
        "撤销框选": "Annuler le cadre",
        "清除本页": "Effacer la page",
        "清除全部": "Tout effacer",
        "删除选中框": "Supprimer la sélection",
        "应用到所有页": "Appliquer à toutes les pages",
        "手机号": "Téléphone (CN)",
        "身份证号": "N° ID (CN)",
        "邮箱": "E-mail",
        "自定义": "Personnalisé",
        "正则表达式": "Expression régulière",
        "查找并打码": "Rechercher et masquer",
        "在所有页面搜索匹配文字并打码，误选的框可点选后删除。":
            "Recherche le texte correspondant sur toutes les pages et le masque ; cliquez sur un cadre erroné pour le supprimer.",
        "无损压缩": "Sans perte",
        "平衡压缩": "Équilibré",
        "强力压缩": "Fort",
        "三档主要压缩内嵌图片；纯文字 PDF 差异很小。":
            "Les trois niveaux recompressent surtout les images intégrées ; les PDF de texte changent très peu.",
        "打开 PDF 后显示整份文件的预估大小":
            "Ouvrez un PDF pour voir la taille estimée",
        "压缩并保存…": "Compresser et enregistrer…",
        "导出/压缩时加密（AES-256）":
            "Chiffrer à l'export/compression (AES-256)",
        "密码": "Mot de passe",
        "确认": "Confirmation",
        "密码只保存在内存中，不写入磁盘；请牢记密码。":
            "Le mot de passe reste en mémoire et n'est jamais écrit sur le disque. Conservez-le précieusement.",
        "选择水印图片": "Choisir une image de filigrane",
        "所有文件": "Tous les fichiers",
        "PDF 文件": "Fichiers PDF",
        "保存水印预设": "Enregistrer le préréglage",
        "预设名称：": "Nom du préréglage : ",
        "我的预设": "Mon préréglage",
        "已应用水印预设：{name}": "Préréglage de filigrane appliqué : {name}",
        "已保存水印预设：{name}": "Préréglage enregistré : {name}",
        "删除水印预设「{name}」？": "Supprimer le préréglage « {name} » ?",
        "已删除水印预设：{name}": "Préréglage supprimé : {name}",
        "密码为空": "Mot de passe vide",
        "已勾选加密，但密码为空。":
            "Le chiffrement est activé, mais le mot de passe est vide.",
        "密码不一致": "Mots de passe différents",
        "两次输入的密码不一致。":
            "Les deux mots de passe ne correspondent pas.",
        "选择 PDF": "Choisir un PDF",
        "打开失败": "Impossible d'ouvrir",
        "无法读取这个文件：\n{exc}\n\n请确认文件未被占用、路径可访问。":
            "Impossible de lire ce fichier :\n{exc}\n\nVérifiez qu'il n'est pas utilisé et que le chemin est accessible.",
        "导入失败：不是 PDF 文件":
            "Échec de l'import : ce n'est pas un PDF",
        "无法导入": "Impossible d'importer",
        "这个文件不是 PDF，无法导入。\n\n请选择 .pdf 文件；其他格式请先转换为 PDF。\n图片可在右侧「01 // 水印」中选择作为图片水印。":
            "Ce fichier n'est pas un PDF et ne peut pas être importé.\n\nChoisissez un fichier .pdf ; convertissez d'abord les autres formats en PDF.\nUne image peut servir de filigrane via « 01 // FILIGRANE » à droite.",
        "需要密码": "Mot de passe requis",
        "该 PDF 已加密，请输入打开密码：":
            "Saisissez le mot de passe d'ouverture :",
        "密码错误，无法打开。":
            "Mot de passe incorrect. Impossible d'ouvrir.",
        "无法解密这个 PDF：\n{exc}":
            "Impossible de déchiffrer ce PDF :\n{exc}",
        "无法打开这个 PDF：\n{exc}":
            "Impossible d'ouvrir ce PDF :\n{exc}",
        "无法打开这个 PDF：文件可能已损坏、不是有效的 PDF，或使用了不支持的加密方式。\n\n{exc}":
            "Impossible d'ouvrir ce PDF : le fichier est peut-être endommagé, n'est pas un PDF valide ou utilise un chiffrement non pris en charge.\n\n{exc}",
        "这个 PDF 的加密方式不受支持，无法安全解密。":
            "Ce PDF utilise un chiffrement non pris en charge et ne peut pas être déchiffré en toute sécurité.",
        "该 PDF 没有页面。": "Ce PDF ne contient aucune page.",
        "解密后的内容校验失败，无法安全打开这个 PDF。":
            "Le contenu déchiffré n'a pas passé la validation et ne peut pas être ouvert en sécurité.",
        "已打开：{name}": "Ouvert : {name}",
        "已打开：{name}（已解密，保存时默认沿用密码加密）":
            "Ouvert : {name} (déchiffré ; l'export réutilisera le mot de passe)",
        "已删除选中的马赛克框": "Cadre de mosaïque supprimé",
        "提示": "Information",
        "本页还没有马赛克框。":
            "Aucun cadre de mosaïque sur cette page.",
        "当前文档只有一页": "Ce document ne contient qu'une page",
        "把本页的 {count} 个框应用到全部 {pages} 页？\n其他页原有的框会被替换。":
            "Appliquer les {count} cadres de cette page aux {pages} pages ?\nLes cadres existants des autres pages seront remplacés.",
        "已把本页的框应用到全部 {pages} 页":
            "Cadres appliqués aux {pages} pages",
        "请先打开一个 PDF 文件。": "Ouvrez d'abord un PDF.",
        "请输入要打码的关键词或正则表达式。":
            "Saisissez un mot-clé ou une expression régulière à masquer.",
        "表达式错误": "Erreur de motif",
        "正则表达式无效：{exc}":
            "Expression régulière invalide : {exc}",
        "自动打码：没有找到匹配的文字":
            "Masquage auto : aucune correspondance",
        "没有命中": "Aucune correspondance",
        "所有页面里都没有找到匹配的文字。":
            "Aucun texte correspondant n'a été trouvé sur aucune page.",
        "自动打码：{count} 处（涉及 {pages} 页），误选可点选删除":
            "Masquage auto : {count} correspondances sur {pages} page(s) ; cliquez sur un cadre erroné pour le supprimer",
        "预估失败：{err}": "Échec de l'estimation : {err}",
        "未知错误": "Erreur inconnue",
        "正在计算整份文件的预估大小…":
            "Calcul de la taille estimée…",
        "整份预估 {size}\n原文件 {orig}，{sign}{pct}%":
            "Estimation totale {size}\nOriginal {orig}, {sign}{pct} %",
        "整份预估 {size}": "Estimation totale {size}",
        "\n没有内嵌图片，三档压缩结果接近":
            "\nAucune image intégrée ; les trois niveaux donnent un résultat proche",
        "保存位置：可直接输入完整路径，或点击「浏览…」选择文件夹和文件名。":
            "Emplacement : saisissez un chemin complet ou cliquez sur « Parcourir… » pour choisir un dossier et un nom de fichier.",
        "取消": "Annuler",
        "路径无效": "Chemin invalide",
        "目标文件夹不存在：\n{folder}\n\n请重新选择保存位置。":
            "Le dossier cible n'existe pas :\n{folder}\n\nChoisissez un autre emplacement.",
        "无法保存": "Impossible d'enregistrer",
        "不能覆盖原文件，请换一个文件名或文件夹。":
            "Le fichier d'origine ne peut pas être écrasé. Choisissez un autre nom ou dossier.",
        "覆盖文件": "Écraser le fichier",
        "文件已存在，是否覆盖？\n{path}":
            "Le fichier existe déjà. L'écraser ?\n{path}",
        "压缩并保存": "Compresser et enregistrer",
        "{stem}_压缩.pdf": "{stem}_compresse.pdf",
        "不能覆盖原文件，请换一个文件名。":
            "Le fichier d'origine ne peut pas être écrasé. Choisissez un autre nom.",
        "压缩失败": "Échec de la compression",
        "（AES-256 加密）": " (AES-256)",
        "已保存{note}：{path}\n\n{sizes}":
            "Enregistré{note} : {path}\n\n{sizes}",
        "\n\n压缩后没有变小，原文件可能已经很紧凑，可以试试强力压缩。":
            "\n\nLe fichier n'a pas diminué ; il est peut-être déjà compact. Essayez la compression Forte.",
        "已压缩：{sizes}": "Compressé : {sizes}",
        "压缩完成": "Compression terminée",
        "{stem}_已处理.pdf": "{stem}_traite.pdf",
        "无法导出": "Impossible d'exporter",
        "正在导出 {done} / {total} 页…":
            "Export {done} / {total} pages…",
        "导出失败": "Échec de l'export",
        "已导出{note}：{path}": "Exporté{note} : {path}",
        "导出完成": "Export terminé",
        "已导出{note}：\n{path}": "Exporté{note} :\n{path}",
        "第 {page} / {pages} 页": "Page {page} / {pages}",
        "本页马赛克：{count} 处":
            "Cadres de mosaïque sur cette page : {count}",
        "只能拖入 PDF 文件。\n\n其他格式请先转换为 PDF；图片可在右侧「01 // 水印」中选择作为图片水印。":
            "Seuls les fichiers PDF peuvent être déposés.\n\nConvertissez d'abord les autres formats en PDF ; une image peut servir de filigrane via « 01 // FILIGRANE » à droite.",
        "打开一个 PDF 文件开始\n也可以把 PDF 直接拖进窗口":
            "Ouvrez un PDF pour commencer\nVous pouvez aussi déposer un PDF dans la fenêtre",
        "程序错误": "Erreur du programme",
        "该 PDF 已加密，请先用密码打开后再压缩。":
            "Ce PDF est chiffré. Ouvrez-le avec son mot de passe avant de le compresser.",
        "缺少 pypdf 库，无法加密输出":
            "La bibliothèque pypdf est absente ; l'export chiffré est indisponible.",
        "内部错误：输出文件不应已加密":
            "Erreur interne : le fichier de sortie ne devrait pas déjà être chiffré.",
        "校验失败：生成的加密 PDF 无法用设定密码打开":
            "Échec de la validation : le PDF chiffré ne s'ouvre pas avec le mot de passe défini.",
        "校验失败：生成的 PDF 无法读取（{exc}）":
            "Échec de la validation : le PDF généré est illisible ({exc}).",
        "校验失败：生成的 PDF 没有页面":
            "Échec de la validation : le PDF généré ne contient aucune page.",
        "关于 页隐 PDF": "À propos de Yeyin PDF",
        "本地优先的 PDF 隐私处理工具":
            "Un outil PDF local-first pour la confidentialité",
        "页隐 PDF 是一款本地优先的 PDF 隐私工具：框选马赛克、自动打码、文字/图片水印、压缩与 AES-256 加密导出。所有处理都在你的电脑或 NAS 上完成，文件不会上传互联网。":
            "Yeyin PDF est un outil de confidentialité PDF local-first : mosaïque, masquage automatique, filigranes texte/image, compression et export chiffré AES-256. Tout s'exécute sur votre ordinateur ou votre NAS ; les fichiers ne sont jamais envoyés.",
        "版本": "Version",
        "作者": "Auteur",
        "许可": "Licence",
        "技术": "Technologies",
        "支持作者": "Soutenir l'auteur",
        "点击二维码可放大": "Cliquez sur un QR code pour l'agrandir",
        "如果这个工具帮到了你，欢迎请作者喝杯咖啡。":
            "Si cet outil vous a aidé, vous pouvez offrir un café à l'auteur.",
        "微信支付": "WeChat Pay",
        "支付宝": "Alipay",
        "爱发电": "Afdian",
        "二维码缺失": "QR code manquant",
        "关闭": "Fermer",
        "检查更新": "Vérifier les mises à jour",
        "正在检查更新…": "Recherche de mises à jour…",
        "启动时自动检查更新": "Vérifier les mises à jour au démarrage",
        "检查更新失败": "Échec de la vérification des mises à jour",
        "无法连接更新服务器，请检查网络后重试。":
            "Impossible de joindre le serveur de mise à jour. Vérifiez votre réseau et réessayez.",
        "已是最新版本": "Vous êtes à jour",
        "当前版本 v{version} 已是最新版本。": "La version v{version} est à jour.",
        "发现新版本 v{version}": "Nouvelle version v{version} disponible",
        "当前版本 v{current} → 最新版本 v{latest}":
            "Actuelle v{current} → Dernière v{latest}",
        "发布日期：{date}": "Publiée : {date}",
        "更新说明": "Notes de version",
        "暂无更新说明": "Aucune note de version.",
        "前往下载": "Télécharger",
        "跳过此版本": "Ignorer cette version",
        "错误": "Erreur",
        "输入": "Saisie",
        "确定": "OK",
        "浏览…": "Parcourir…",
    },
    "ko": {
        "LOCAL FIRST  //  本地处理 · 不上传互联网":
            "LOCAL FIRST  //  로컬 처리 · 업로드 없음",
        "打开 PDF": "PDF 열기",
        "导出 PDF": "PDF 내보내기",
        "未打开文件": "열린 파일 없음",
        "导出质量": "내보내기 품질",
        "就绪": "준비됨",
        "本地处理 · 不上传互联网 · BY {author} · v{version}":
            "로컬 처리 · 업로드 없음 · BY {author} · v{version}",
        "01 // 水印": "01 // 워터마크",
        "02 // 马赛克": "02 // 모자이크",
        "03 // 自动打码": "03 // 자동 마스킹",
        "04 // 压缩": "04 // 압축",
        "05 // 输出加密": "05 // 출력 암호화",
        "文字": "텍스트",
        "图片": "이미지",
        "字体": "글꼴",
        "大小": "크기",
        "角度": "각도",
        "不透明度": "불투명도",
        "颜色": "색상",
        "平铺水印": "워터마크 타일",
        "平铺间距": "타일 간격",
        "位置": "위치",
        "未选择": "선택 안 됨",
        "选择…": "선택…",
        "清除": "지우기",
        "图片宽度": "이미지 너비",
        "预设": "프리셋",
        "保存预设…": "프리셋 저장…",
        "删除预设": "프리셋 삭제",
        "黑体": "고딕",
        "宋体": "명조",
        "粗黑体": "볼드",
        "居中": "가운데",
        "左上": "왼쪽 위",
        "右上": "오른쪽 위",
        "左下": "왼쪽 아래",
        "右下": "오른쪽 아래",
        "强度": "강도",
        "在上方页面上按住左键拖动，框选要打码的区域。":
            "위 페이지에서 마우스 왼쪽 버튼으로 드래그해 마스킹할 영역을 선택하세요.",
        "撤销框选": "선택 취소",
        "清除本页": "현재 페이지 지우기",
        "清除全部": "전체 지우기",
        "删除选中框": "선택 영역 삭제",
        "应用到所有页": "모든 페이지에 적용",
        "手机号": "휴대폰(중국)",
        "身份证号": "주민번호(중국)",
        "邮箱": "이메일",
        "自定义": "사용자 지정",
        "正则表达式": "정규식",
        "查找并打码": "찾아서 마스킹",
        "在所有页面搜索匹配文字并打码，误选的框可点选后删除。":
            "모든 페이지에서 일치하는 텍스트를 찾아 마스킹합니다. 잘못된 상자는 클릭해 삭제할 수 있습니다.",
        "无损压缩": "무손실",
        "平衡压缩": "균형",
        "强力压缩": "강력",
        "三档主要压缩内嵌图片；纯文字 PDF 差异很小。":
            "세 수준 모두 내장 이미지를 주로 다시 압축합니다. 텍스트만 있는 PDF는 차이가 거의 없습니다.",
        "打开 PDF 后显示整份文件的预估大小":
            "PDF를 열면 예상 크기가 표시됩니다",
        "压缩并保存…": "압축 후 저장…",
        "导出/压缩时加密（AES-256）":
            "내보내기·압축 시 암호화(AES-256)",
        "密码": "비밀번호",
        "确认": "확인",
        "密码只保存在内存中，不写入磁盘；请牢记密码。":
            "비밀번호는 메모리에만 보관되며 디스크에 저장되지 않습니다. 꼭 기억하세요.",
        "选择水印图片": "워터마크 이미지 선택",
        "所有文件": "모든 파일",
        "PDF 文件": "PDF 파일",
        "保存水印预设": "워터마크 프리셋 저장",
        "预设名称：": "프리셋 이름: ",
        "我的预设": "내 프리셋",
        "已应用水印预设：{name}": "워터마크 프리셋 적용: {name}",
        "已保存水印预设：{name}": "워터마크 프리셋 저장됨: {name}",
        "删除水印预设「{name}」？":
            "워터마크 프리셋 \"{name}\"을(를) 삭제할까요?",
        "已删除水印预设：{name}": "워터마크 프리셋 삭제됨: {name}",
        "密码为空": "비밀번호가 비어 있음",
        "已勾选加密，但密码为空。":
            "암호화가 켜져 있지만 비밀번호가 비어 있습니다.",
        "密码不一致": "비밀번호가 일치하지 않음",
        "两次输入的密码不一致。":
            "두 비밀번호가 일치하지 않습니다.",
        "选择 PDF": "PDF 선택",
        "打开失败": "열기 실패",
        "无法读取这个文件：\n{exc}\n\n请确认文件未被占用、路径可访问。":
            "이 파일을 읽을 수 없습니다:\n{exc}\n\n파일이 사용 중이 아닌지, 경로에 접근할 수 있는지 확인하세요.",
        "导入失败：不是 PDF 文件":
            "가져오기 실패: PDF 파일이 아닙니다",
        "无法导入": "가져올 수 없음",
        "这个文件不是 PDF，无法导入。\n\n请选择 .pdf 文件；其他格式请先转换为 PDF。\n图片可在右侧「01 // 水印」中选择作为图片水印。":
            "이 파일은 PDF가 아니어서 가져올 수 없습니다.\n\n.pdf 파일을 선택하세요. 다른 형식은 먼저 PDF로 변환하세요.\n이미지는 오른쪽 '01 // 워터마크'에서 이미지 워터마크로 사용할 수 있습니다.",
        "需要密码": "비밀번호 필요",
        "该 PDF 已加密，请输入打开密码：":
            "열기 비밀번호를 입력하세요:",
        "密码错误，无法打开。":
            "비밀번호가 틀려 열 수 없습니다.",
        "无法解密这个 PDF：\n{exc}":
            "이 PDF를 복호화할 수 없습니다:\n{exc}",
        "无法打开这个 PDF：\n{exc}":
            "이 PDF를 열 수 없습니다:\n{exc}",
        "无法打开这个 PDF：文件可能已损坏、不是有效的 PDF，或使用了不支持的加密方式。\n\n{exc}":
            "이 PDF를 열 수 없습니다. 파일이 손상되었거나 유효한 PDF가 아니거나 지원되지 않는 암호화 방식을 사용했을 수 있습니다.\n\n{exc}",
        "这个 PDF 的加密方式不受支持，无法安全解密。":
            "이 PDF는 지원되지 않는 암호화 방식을 사용해 안전하게 복호화할 수 없습니다.",
        "该 PDF 没有页面。": "이 PDF에는 페이지가 없습니다.",
        "解密后的内容校验失败，无法安全打开这个 PDF。":
            "복호화된 내용이 검증을 통과하지 못해 안전하게 열 수 없습니다.",
        "已打开：{name}": "열림: {name}",
        "已打开：{name}（已解密，保存时默认沿用密码加密）":
            "열림: {name} (복호화됨, 내보낼 때 비밀번호를 다시 사용)",
        "已删除选中的马赛克框":
            "선택한 모자이크 상자를 삭제했습니다",
        "提示": "알림",
        "本页还没有马赛克框。":
            "이 페이지에는 아직 모자이크 상자가 없습니다.",
        "当前文档只有一页": "이 문서는 한 페이지뿐입니다",
        "把本页的 {count} 个框应用到全部 {pages} 页？\n其他页原有的框会被替换。":
            "이 페이지의 상자 {count}개를 전체 {pages}페이지에 적용할까요?\n다른 페이지의 기존 상자는 교체됩니다.",
        "已把本页的框应用到全部 {pages} 页":
            "이 페이지의 상자를 전체 {pages}페이지에 적용했습니다",
        "请先打开一个 PDF 文件。": "먼저 PDF를 여세요.",
        "请输入要打码的关键词或正则表达式。":
            "마스킹할 키워드 또는 정규식을 입력하세요.",
        "表达式错误": "패턴 오류",
        "正则表达式无效：{exc}": "잘못된 정규식: {exc}",
        "自动打码：没有找到匹配的文字":
            "자동 마스킹: 일치하는 텍스트가 없습니다",
        "没有命中": "일치 없음",
        "所有页面里都没有找到匹配的文字。":
            "모든 페이지에서 일치하는 텍스트를 찾지 못했습니다.",
        "自动打码：{count} 处（涉及 {pages} 页），误选可点选删除":
            "자동 마스킹: {count}곳({pages}페이지), 잘못된 상자는 클릭해 삭제하세요",
        "预估失败：{err}": "예상 크기 계산 실패: {err}",
        "未知错误": "알 수 없는 오류",
        "正在计算整份文件的预估大小…":
            "전체 파일의 예상 크기를 계산 중…",
        "整份预估 {size}\n原文件 {orig}，{sign}{pct}%":
            "전체 예상 {size}\n원본 {orig}, {sign}{pct}%",
        "整份预估 {size}": "전체 예상 {size}",
        "\n没有内嵌图片，三档压缩结果接近":
            "\n내장 이미지가 없어 세 수준의 결과가 비슷합니다",
        "保存位置：可直接输入完整路径，或点击「浏览…」选择文件夹和文件名。":
            "저장 위치: 전체 경로를 직접 입력하거나 '찾아보기…'를 눌러 폴더와 파일 이름을 선택하세요.",
        "取消": "취소",
        "路径无效": "잘못된 경로",
        "目标文件夹不存在：\n{folder}\n\n请重新选择保存位置。":
            "대상 폴더가 없습니다:\n{folder}\n\n저장 위치를 다시 선택하세요.",
        "无法保存": "저장할 수 없음",
        "不能覆盖原文件，请换一个文件名或文件夹。":
            "원본 파일을 덮어쓸 수 없습니다. 다른 파일 이름이나 폴더를 선택하세요.",
        "覆盖文件": "파일 덮어쓰기",
        "文件已存在，是否覆盖？\n{path}":
            "파일이 이미 있습니다. 덮어쓸까요?\n{path}",
        "压缩并保存": "압축 후 저장",
        "{stem}_压缩.pdf": "{stem}_압축.pdf",
        "不能覆盖原文件，请换一个文件名。":
            "원본 파일을 덮어쓸 수 없습니다. 다른 파일 이름을 선택하세요.",
        "压缩失败": "압축 실패",
        "（AES-256 加密）": " (AES-256 암호화)",
        "已保存{note}：{path}\n\n{sizes}":
            "저장됨{note}: {path}\n\n{sizes}",
        "\n\n压缩后没有变小，原文件可能已经很紧凑，可以试试强力压缩。":
            "\n\n압축 후 크기가 줄지 않았습니다. 원본이 이미 작을 수 있으니 '강력' 압축을 시도해 보세요.",
        "已压缩：{sizes}": "압축 완료: {sizes}",
        "压缩完成": "압축 완료",
        "{stem}_已处理.pdf": "{stem}_처리됨.pdf",
        "无法导出": "내보낼 수 없음",
        "正在导出 {done} / {total} 页…":
            "{done} / {total}페이지 내보내는 중…",
        "导出失败": "내보내기 실패",
        "已导出{note}：{path}": "내보냄{note}: {path}",
        "导出完成": "내보내기 완료",
        "已导出{note}：\n{path}": "내보냄{note}:\n{path}",
        "第 {page} / {pages} 页": "{page} / {pages} 페이지",
        "本页马赛克：{count} 处":
            "이 페이지의 모자이크: {count}곳",
        "只能拖入 PDF 文件。\n\n其他格式请先转换为 PDF；图片可在右侧「01 // 水印」中选择作为图片水印。":
            "PDF 파일만 끌어다 놓을 수 있습니다.\n\n다른 형식은 먼저 PDF로 변환하세요. 이미지는 오른쪽 '01 // 워터마크'에서 이미지 워터마크로 사용할 수 있습니다.",
        "打开一个 PDF 文件开始\n也可以把 PDF 直接拖进窗口":
            "PDF를 열어 시작하세요\nPDF를 창에 끌어다 놓아도 됩니다",
        "程序错误": "프로그램 오류",
        "该 PDF 已加密，请先用密码打开后再压缩。":
            "이 PDF는 암호화되어 있습니다. 비밀번호로 연 뒤 압축하세요.",
        "缺少 pypdf 库，无法加密输出":
            "pypdf 라이브러리가 없어 암호화 출력을 할 수 없습니다.",
        "内部错误：输出文件不应已加密":
            "내부 오류: 출력 파일이 이미 암호화되어 있으면 안 됩니다.",
        "校验失败：生成的加密 PDF 无法用设定密码打开":
            "검증 실패: 생성된 암호화 PDF를 설정한 비밀번호로 열 수 없습니다.",
        "校验失败：生成的 PDF 无法读取（{exc}）":
            "검증 실패: 생성된 PDF를 읽을 수 없습니다({exc}).",
        "校验失败：生成的 PDF 没有页面":
            "검증 실패: 생성된 PDF에 페이지가 없습니다.",
        "关于 页隐 PDF": "页隐 PDF 정보",
        "本地优先的 PDF 隐私处理工具":
            "로컬 우선 PDF 개인정보 보호 도구",
        "页隐 PDF 是一款本地优先的 PDF 隐私工具：框选马赛克、自动打码、文字/图片水印、压缩与 AES-256 加密导出。所有处理都在你的电脑或 NAS 上完成，文件不会上传互联网。":
            "页隐 PDF는 로컬 우선 PDF 개인정보 보호 도구입니다. 모자이크, 자동 마스킹, 텍스트·이미지 워터마크, 압축, AES-256 암호화 내보내기를 제공합니다. 모든 처리는 내 컴퓨터나 NAS에서 이루어지며 파일은 업로드되지 않습니다.",
        "版本": "버전",
        "作者": "개발자",
        "许可": "라이선스",
        "技术": "기술",
        "支持作者": "개발자 후원",
        "点击二维码可放大": "QR 코드를 클릭하면 크게 볼 수 있습니다",
        "如果这个工具帮到了你，欢迎请作者喝杯咖啡。":
            "이 도구가 도움이 되었다면 개발자에게 커피 한 잔을 후원해 주세요.",
        "微信支付": "위챗페이",
        "支付宝": "알리페이",
        "爱发电": "애프디안",
        "二维码缺失": "QR 코드 없음",
        "关闭": "닫기",
        "检查更新": "업데이트 확인",
        "正在检查更新…": "업데이트 확인 중…",
        "启动时自动检查更新": "시작 시 업데이트 확인",
        "检查更新失败": "업데이트 확인 실패",
        "无法连接更新服务器，请检查网络后重试。":
            "업데이트 서버에 연결할 수 없습니다. 네트워크를 확인한 뒤 다시 시도하세요.",
        "已是最新版本": "최신 버전입니다",
        "当前版本 v{version} 已是最新版本。": "현재 버전 v{version}이(가) 최신 버전입니다.",
        "发现新版本 v{version}": "새 버전 v{version} 사용 가능",
        "当前版本 v{current} → 最新版本 v{latest}":
            "현재 v{current} → 최신 v{latest}",
        "发布日期：{date}": "출시일: {date}",
        "更新说明": "업데이트 내역",
        "暂无更新说明": "업데이트 내역이 없습니다.",
        "前往下载": "다운로드",
        "跳过此版本": "이 버전 건너뛰기",
        "错误": "오류",
        "输入": "입력",
        "确定": "확인",
        "浏览…": "찾아보기…",
    },
    "ja": {
        "LOCAL FIRST  //  本地处理 · 不上传互联网":
            "LOCAL FIRST  //  ローカル処理 · アップロードなし",
        "打开 PDF": "PDF を開く",
        "导出 PDF": "PDF を書き出す",
        "未打开文件": "ファイル未選択",
        "导出质量": "書き出し品質",
        "就绪": "準備完了",
        "本地处理 · 不上传互联网 · BY {author} · v{version}":
            "ローカル処理 · アップロードなし · BY {author} · v{version}",
        "01 // 水印": "01 // 透かし",
        "02 // 马赛克": "02 // モザイク",
        "03 // 自动打码": "03 // 自動マスキング",
        "04 // 压缩": "04 // 圧縮",
        "05 // 输出加密": "05 // 出力の暗号化",
        "文字": "テキスト",
        "图片": "画像",
        "字体": "フォント",
        "大小": "サイズ",
        "角度": "角度",
        "不透明度": "不透明度",
        "颜色": "色",
        "平铺水印": "透かしを並べる",
        "平铺间距": "間隔",
        "位置": "位置",
        "未选择": "未選択",
        "选择…": "選択…",
        "清除": "クリア",
        "图片宽度": "画像幅",
        "预设": "プリセット",
        "保存预设…": "プリセットを保存…",
        "删除预设": "プリセットを削除",
        "黑体": "ゴシック",
        "宋体": "明朝",
        "粗黑体": "極太",
        "居中": "中央",
        "左上": "左上",
        "右上": "右上",
        "左下": "左下",
        "右下": "右下",
        "强度": "強さ",
        "在上方页面上按住左键拖动，框选要打码的区域。":
            "上のページ上で左ボタンを押しながらドラッグして、マスクする範囲を選択します。",
        "撤销框选": "選択を戻す",
        "清除本页": "このページをクリア",
        "清除全部": "すべてクリア",
        "删除选中框": "選択範囲を削除",
        "应用到所有页": "全ページに適用",
        "手机号": "携帯（中国）",
        "身份证号": "身分証（中国）",
        "邮箱": "メール",
        "自定义": "カスタム",
        "正则表达式": "正規表現",
        "查找并打码": "検索してマスク",
        "在所有页面搜索匹配文字并打码，误选的框可点选后删除。":
            "全ページから一致する文字を検索してマスクします。誤った枠はクリックして削除できます。",
        "无损压缩": "可逆",
        "平衡压缩": "バランス",
        "强力压缩": "強力",
        "三档主要压缩内嵌图片；纯文字 PDF 差异很小。":
            "3 つのレベルは主に埋め込み画像を再圧縮します。テキストのみの PDF ではほとんど差がありません。",
        "打开 PDF 后显示整份文件的预估大小":
            "PDF を開くと推定サイズを表示します",
        "压缩并保存…": "圧縮して保存…",
        "导出/压缩时加密（AES-256）":
            "書き出し・圧縮時に暗号化（AES-256）",
        "密码": "パスワード",
        "确认": "確認",
        "密码只保存在内存中，不写入磁盘；请牢记密码。":
            "パスワードはメモリ内だけに保持され、ディスクには書き込みません。忘れないようご注意ください。",
        "选择水印图片": "透かし画像を選択",
        "所有文件": "すべてのファイル",
        "PDF 文件": "PDF ファイル",
        "保存水印预设": "透かしプリセットを保存",
        "预设名称：": "プリセット名：",
        "我的预设": "マイプリセット",
        "已应用水印预设：{name}": "透かしプリセットを適用：{name}",
        "已保存水印预设：{name}": "透かしプリセットを保存しました：{name}",
        "删除水印预设「{name}」？":
            "透かしプリセット「{name}」を削除しますか？",
        "已删除水印预设：{name}": "透かしプリセットを削除しました：{name}",
        "密码为空": "パスワードが空です",
        "已勾选加密，但密码为空。":
            "暗号化が有効ですが、パスワードが空です。",
        "密码不一致": "パスワードが一致しません",
        "两次输入的密码不一致。":
            "2 つのパスワードが一致しません。",
        "选择 PDF": "PDF を選択",
        "打开失败": "開けませんでした",
        "无法读取这个文件：\n{exc}\n\n请确认文件未被占用、路径可访问。":
            "このファイルを読み込めません：\n{exc}\n\nファイルが使用中でないか、パスにアクセスできるか確認してください。",
        "导入失败：不是 PDF 文件":
            "読み込み失敗：PDF ファイルではありません",
        "无法导入": "読み込めません",
        "这个文件不是 PDF，无法导入。\n\n请选择 .pdf 文件；其他格式请先转换为 PDF。\n图片可在右侧「01 // 水印」中选择作为图片水印。":
            "このファイルは PDF ではないため読み込めません。\n\n.pdf ファイルを選択してください。他の形式は先に PDF に変換してください。\n画像は右側の「01 // 透かし」から画像透かしとして使用できます。",
        "需要密码": "パスワードが必要です",
        "该 PDF 已加密，请输入打开密码：":
            "開くためのパスワードを入力：",
        "密码错误，无法打开。":
            "パスワードが違うため開けません。",
        "无法解密这个 PDF：\n{exc}":
            "この PDF を復号できません：\n{exc}",
        "无法打开这个 PDF：\n{exc}":
            "この PDF を開けません：\n{exc}",
        "无法打开这个 PDF：文件可能已损坏、不是有效的 PDF，或使用了不支持的加密方式。\n\n{exc}":
            "この PDF を開けません：ファイルが破損しているか、有効な PDF ではないか、未対応の暗号化方式の可能性があります。\n\n{exc}",
        "这个 PDF 的加密方式不受支持，无法安全解密。":
            "この PDF は未対応の暗号化方式のため、安全に復号できません。",
        "该 PDF 没有页面。": "この PDF にはページがありません。",
        "解密后的内容校验失败，无法安全打开这个 PDF。":
            "復号後の内容が検証に通らず、安全に開けません。",
        "已打开：{name}": "開きました：{name}",
        "已打开：{name}（已解密，保存时默认沿用密码加密）":
            "開きました：{name}（復号済み、書き出し時は同じパスワードを使用）",
        "已删除选中的马赛克框":
            "選択したモザイク枠を削除しました",
        "提示": "お知らせ",
        "本页还没有马赛克框。":
            "このページにはまだモザイク枠がありません。",
        "当前文档只有一页": "この文書は 1 ページだけです",
        "把本页的 {count} 个框应用到全部 {pages} 页？\n其他页原有的框会被替换。":
            "このページの {count} 個の枠を全 {pages} ページに適用しますか？\n他のページの既存の枠は置き換わります。",
        "已把本页的框应用到全部 {pages} 页":
            "このページの枠を全 {pages} ページに適用しました",
        "请先打开一个 PDF 文件。": "先に PDF を開いてください。",
        "请输入要打码的关键词或正则表达式。":
            "マスクするキーワードまたは正規表現を入力してください。",
        "表达式错误": "パターンエラー",
        "正则表达式无效：{exc}": "正規表現が無効です：{exc}",
        "自动打码：没有找到匹配的文字":
            "自動マスキング：一致する文字がありません",
        "没有命中": "一致なし",
        "所有页面里都没有找到匹配的文字。":
            "すべてのページで一致する文字が見つかりませんでした。",
        "自动打码：{count} 处（涉及 {pages} 页），误选可点选删除":
            "自動マスキング：{count} 件（{pages} ページ）。誤った枠はクリックで削除できます",
        "预估失败：{err}": "推定に失敗しました：{err}",
        "未知错误": "不明なエラー",
        "正在计算整份文件的预估大小…":
            "ファイル全体の推定サイズを計算中…",
        "整份预估 {size}\n原文件 {orig}，{sign}{pct}%":
            "全体の推定 {size}\n元 {orig}、{sign}{pct}%",
        "整份预估 {size}": "全体の推定 {size}",
        "\n没有内嵌图片，三档压缩结果接近":
            "\n埋め込み画像がないため、3 つのレベルの結果はほぼ同じです",
        "保存位置：可直接输入完整路径，或点击「浏览…」选择文件夹和文件名。":
            "保存先：フルパスを直接入力するか、「参照…」をクリックしてフォルダーとファイル名を選択してください。",
        "取消": "キャンセル",
        "路径无效": "無効なパス",
        "目标文件夹不存在：\n{folder}\n\n请重新选择保存位置。":
            "保存先フォルダーがありません：\n{folder}\n\n保存先を選び直してください。",
        "无法保存": "保存できません",
        "不能覆盖原文件，请换一个文件名或文件夹。":
            "元のファイルは上書きできません。別のファイル名かフォルダーを選択してください。",
        "覆盖文件": "ファイルを上書き",
        "文件已存在，是否覆盖？\n{path}":
            "ファイルは既に存在します。上書きしますか？\n{path}",
        "压缩并保存": "圧縮して保存",
        "{stem}_压缩.pdf": "{stem}_圧縮.pdf",
        "不能覆盖原文件，请换一个文件名。":
            "元のファイルは上書きできません。別のファイル名を選択してください。",
        "压缩失败": "圧縮に失敗しました",
        "（AES-256 加密）": "（AES-256 暗号化）",
        "已保存{note}：{path}\n\n{sizes}":
            "保存しました{note}：{path}\n\n{sizes}",
        "\n\n压缩后没有变小，原文件可能已经很紧凑，可以试试强力压缩。":
            "\n\n圧縮しても小さくなりませんでした。元のファイルがすでに小さい可能性があります。「強力」圧縮をお試しください。",
        "已压缩：{sizes}": "圧縮しました：{sizes}",
        "压缩完成": "圧縮完了",
        "{stem}_已处理.pdf": "{stem}_処理済み.pdf",
        "无法导出": "書き出せません",
        "正在导出 {done} / {total} 页…":
            "{done} / {total} ページを書き出し中…",
        "导出失败": "書き出しに失敗しました",
        "已导出{note}：{path}": "書き出しました{note}：{path}",
        "导出完成": "書き出し完了",
        "已导出{note}：\n{path}": "書き出しました{note}：\n{path}",
        "第 {page} / {pages} 页": "{page} / {pages} ページ",
        "本页马赛克：{count} 处":
            "このページのモザイク：{count} 個",
        "只能拖入 PDF 文件。\n\n其他格式请先转换为 PDF；图片可在右侧「01 // 水印」中选择作为图片水印。":
            "PDF ファイルのみドロップできます。\n\n他の形式は先に PDF に変換してください。画像は右側の「01 // 透かし」から画像透かしとして使用できます。",
        "打开一个 PDF 文件开始\n也可以把 PDF 直接拖进窗口":
            "PDF を開いて開始\nPDF をウィンドウにドロップすることもできます",
        "程序错误": "プログラムエラー",
        "该 PDF 已加密，请先用密码打开后再压缩。":
            "この PDF は暗号化されています。パスワードで開いてから圧縮してください。",
        "缺少 pypdf 库，无法加密输出":
            "pypdf ライブラリがないため、暗号化出力を利用できません。",
        "内部错误：输出文件不应已加密":
            "内部エラー：出力ファイルは既に暗号化されていないはずです。",
        "校验失败：生成的加密 PDF 无法用设定密码打开":
            "検証失敗：生成した暗号化 PDF を設定したパスワードで開けません。",
        "校验失败：生成的 PDF 无法读取（{exc}）":
            "検証失敗：生成した PDF を読み込めません（{exc}）。",
        "校验失败：生成的 PDF 没有页面":
            "検証失敗：生成した PDF にページがありません。",
        "关于 页隐 PDF": "页隐 PDF について",
        "本地优先的 PDF 隐私处理工具":
            "ローカル優先の PDF プライバシーツール",
        "页隐 PDF 是一款本地优先的 PDF 隐私工具：框选马赛克、自动打码、文字/图片水印、压缩与 AES-256 加密导出。所有处理都在你的电脑或 NAS 上完成，文件不会上传互联网。":
            "页隐 PDF はローカル優先の PDF プライバシーツールです。モザイク、自動マスキング、テキスト・画像の透かし、圧縮、AES-256 暗号化書き出しを提供します。処理はすべてお使いの PC または NAS 上で行われ、ファイルはアップロードされません。",
        "版本": "バージョン",
        "作者": "作者",
        "许可": "ライセンス",
        "技术": "技術",
        "支持作者": "作者を支援",
        "点击二维码可放大": "QR コードをクリックすると拡大表示します",
        "如果这个工具帮到了你，欢迎请作者喝杯咖啡。":
            "このツールがお役に立ったら、作者にコーヒーを一杯おごってください。",
        "微信支付": "WeChat Pay",
        "支付宝": "Alipay",
        "爱发电": "Afdian",
        "二维码缺失": "QR コードが見つかりません",
        "关闭": "閉じる",
        "检查更新": "更新を確認",
        "正在检查更新…": "更新を確認しています…",
        "启动时自动检查更新": "起動時に更新を確認",
        "检查更新失败": "更新の確認に失敗しました",
        "无法连接更新服务器，请检查网络后重试。":
            "更新サーバーに接続できません。ネットワークを確認して再試行してください。",
        "已是最新版本": "最新バージョンです",
        "当前版本 v{version} 已是最新版本。": "現在のバージョン v{version} は最新です。",
        "发现新版本 v{version}": "新バージョン v{version} が利用可能",
        "当前版本 v{current} → 最新版本 v{latest}":
            "現在 v{current} → 最新 v{latest}",
        "发布日期：{date}": "公開日：{date}",
        "更新说明": "更新内容",
        "暂无更新说明": "更新内容はありません。",
        "前往下载": "ダウンロード",
        "跳过此版本": "このバージョンをスキップ",
        "错误": "エラー",
        "输入": "入力",
        "确定": "OK",
        "浏览…": "参照…",
    },
}
