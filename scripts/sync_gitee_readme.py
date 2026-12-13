#!/usr/bin/env python3
"""Generate the Gitee-specific README from README.zh-CN.md.

Gitee displays README.osc.md in preference to README.md, while GitHub keeps
using README.md (English). The generated file is Chinese and omits the
GitHub-only "项目成长" section.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "README.zh-CN.md"
TARGET = ROOT / "README.osc.md"
SECTION = "## 项目成长"
HEADER = "<!-- Gitee-specific README generated from README.zh-CN.md; GitHub-only star history removed. -->\n\n"


def render(text: str) -> str:
    start = text.find(SECTION)
    if start == -1:
        raise SystemExit(f"{SECTION!r} not found in README.zh-CN.md")
    end = text.find("\n## ", start + len(SECTION))
    if end == -1:
        raise SystemExit("next section after 项目成长 not found")
    cleaned = text[:start].rstrip() + "\n\n" + text[end + 1:]
    return HEADER + cleaned


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="fail if README.osc.md is out of date")
    args = parser.parse_args()

    generated = render(SOURCE.read_text(encoding="utf-8"))
    if args.check:
        current = TARGET.read_text(encoding="utf-8") if TARGET.exists() else ""
        if current != generated:
            print("README.osc.md is out of date; run: python scripts/sync_gitee_readme.py", file=sys.stderr)
            return 1
        print("README.osc.md is up to date")
        return 0

    TARGET.write_text(generated, encoding="utf-8", newline="\n")
    print(f"Wrote {TARGET.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
