#!/usr/bin/env python3
"""Write the five icon tags, with ?v=<VERSION.md>, into the <head> of every page in site/.

    python scripts/stamp-head.py

commit.sh / commit.bat run it before committing a release, so the ?v= always matches the version and
phones and browsers fetch a changed icon instead of a cached one; tests/test_favicons.py checks it.
Every existing icon, apple-touch-icon and manifest link is replaced by exactly ICON_TAGS, in place.

Copyright (c) 2026 Stux.Group. All Rights Reserved.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
LINK = re.compile(r'^([ \t]*)<link rel="(?:icon|apple-touch-icon|manifest)"[^>]*>\r?\n', re.M)


def icon_tags(version: str) -> list[str]:
    v = f"?v={version}"
    return [
        f'<link rel="icon" href="/favicon.ico{v}" sizes="48x48">',
        f'<link rel="icon" type="image/png" sizes="32x32" href="/assets/icon-32.png{v}">',
        f'<link rel="icon" type="image/png" sizes="192x192" href="/assets/icon-192.png{v}">',
        f'<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png{v}">',
        f'<link rel="manifest" href="/site.webmanifest{v}">',
    ]


def stamp(html: str, version: str) -> str:
    head, sep, rest = html.partition("</head>")
    first = LINK.search(head)
    if not first:
        raise ValueError("no icon links in <head> to replace")
    indent = first.group(1)
    block = "".join(f"{indent}{tag}\n" for tag in icon_tags(version))
    head = head[:first.start()] + "\0" + LINK.sub("", head[first.start():])
    return head.replace("\0", block, 1) + sep + rest


def main() -> None:
    version = (ROOT / "VERSION.md").read_text(encoding="utf-8").strip()
    changed = 0
    for page in sorted(SITE.rglob("*.html")):
        raw = page.read_bytes().decode("utf-8")
        new = stamp(raw, version)
        if new != raw:
            page.write_bytes(new.encode("utf-8"))
            changed += 1
    print(f"Icon tags at ?v={version}: {changed} page(s) updated.")


if __name__ == "__main__":
    main()
