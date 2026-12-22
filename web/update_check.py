# -*- coding: utf-8 -*-
"""检查新版本：GitHub Releases 为主，Gitee Releases 为备用。

只读取公开的发行版信息，不上传任何文件或用户数据。
"""

import json
import os
import re
import urllib.request
from pathlib import Path

GITHUB_REPO = "mengmax99/yeyin-pdf"
GITEE_REPO = "max-zzz99/yeyin-pdf"
GITHUB_LATEST_API = "https://api.github.com/repos/%s/releases/latest" % GITHUB_REPO
GITEE_LATEST_API = "https://gitee.com/api/v5/repos/%s/releases/latest" % GITEE_REPO
GITHUB_RELEASES_URL = "https://github.com/%s/releases" % GITHUB_REPO
GITEE_RELEASES_URL = "https://gitee.com/%s/releases" % GITEE_REPO
TIMEOUT = 6
MAX_NOTES = 4000


def parse_version(text):
    """把 "v1.6.0" 解析为 (1, 6, 0)；解析失败返回 None。忽略预发布后缀。"""
    match = re.match(r"^\s*[vV]?(\d+)(?:\.(\d+))?(?:\.(\d+))?", text or "")
    if not match:
        return None
    return tuple(int(part or 0) for part in match.groups())


def is_newer(latest, current):
    latest_v = parse_version(latest)
    current_v = parse_version(current)
    return bool(latest_v and current_v and latest_v > current_v)


def _get_json(url, timeout=TIMEOUT):
    request = urllib.request.Request(url, headers={
        "User-Agent": "YeyinPDF-UpdateCheck",
        "Accept": "application/json",
    })
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = response.read().decode("utf-8", "replace")
    return json.loads(payload)


def _clean_notes(text):
    notes = str(text or "").replace("\r\n", "\n").strip()
    if len(notes) > MAX_NOTES:
        notes = notes[:MAX_NOTES].rstrip() + "\n…"
    return notes


def _github_release(data):
    tag = str(data.get("tag_name") or "").strip()
    if parse_version(tag) is None:
        return None
    return {
        "source": "github",
        "tag": tag,
        "version": tag.lstrip("vV"),
        "url": data.get("html_url") or GITHUB_RELEASES_URL,
        "notes": _clean_notes(data.get("body")),
        "published": str(data.get("published_at") or "")[:10],
    }


def _gitee_release(data):
    tag = str(data.get("tag_name") or "").strip()
    if parse_version(tag) is None:
        return None
    return {
        "source": "gitee",
        "tag": tag,
        "version": tag.lstrip("vV"),
        "url": "%s/tag/%s" % (GITEE_RELEASES_URL, tag),
        "notes": _clean_notes(data.get("body")),
        "published": str(data.get("created_at") or "")[:10],
    }


def fetch_latest(timeout=TIMEOUT):
    """返回最新发布信息；GitHub 失败时尝试 Gitee。"""
    for url, builder in ((GITHUB_LATEST_API, _github_release),
                         (GITEE_LATEST_API, _gitee_release)):
        try:
            release = builder(_get_json(url, timeout))
        except Exception:
            continue
        if release:
            return release
    return None


def check(current_version, timeout=TIMEOUT):
    """检查是否有新版本。

    返回 {"ok": True, "current", "version", "tag", "has_update", "url",
          "notes", "published", "source"}；失败时 {"ok": False, "current"}。
    """
    release = fetch_latest(timeout)
    if not release:
        return {"ok": False, "current": current_version}
    release.update({
        "ok": True,
        "current": current_version,
        "has_update": is_newer(release["version"], current_version),
    })
    return release


def default_state_path():
    base = os.environ.get("APPDATA") or os.path.join(
        os.path.expanduser("~"), ".config")
    return Path(base) / "YeYinPDF" / "update.json"


def load_state(path=None):
    file_path = Path(path) if path else default_state_path()
    try:
        data = json.loads(file_path.read_text(encoding="utf-8"))
    except Exception:
        data = {}
    if not isinstance(data, dict):
        data = {}
    return {
        "last_check": float(data.get("last_check") or 0),
        "skipped": str(data.get("skipped") or ""),
        "auto": data.get("auto", True) is not False,
    }


def save_state(state, path=None):
    file_path = Path(path) if path else default_state_path()
    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(json.dumps({
            "last_check": float(state.get("last_check") or 0),
            "skipped": str(state.get("skipped") or ""),
            "auto": state.get("auto", True) is not False,
        }, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass
