#!/usr/bin/env python3
"""Rebuild the site's icon set from its square icon. Run by hand when the icon changes.

    python scripts/make-icons.py

Needs Pillow (pip install pillow); nothing else in the repo does, and the site itself stays static.
From site/assets/icon.png (512 px, transparent) it writes:

- site/favicon.ico: 16, 32 and 48 px PNGs in one file (browsers, bookmarks and search engines ask for it).
- site/apple-touch-icon.png: 180 px on the site's dark background (iOS fills transparency with black).
- site/assets/icon-32.png and site/assets/icon-192.png.
- site/assets/icon-maskable-512.png: the glyph in the middle 80 % on the dark background, so an Android
  circle or squircle mask never cuts it.

site/assets/icon.png itself stays the plain 512 px manifest entry. After running this, run
scripts/stamp-head.py (the commit scripts do) so the ?v= on every page's icon links changes too.

Copyright (c) 2026 Stux.Group. All Rights Reserved.
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
SOURCE = SITE / "assets" / "icon.png"
BACKGROUND = (0x0D, 0x11, 0x17)  # --bg in site/assets/site.css (dark theme)
SAFE_ZONE = 0.8  # maskable icons: keep the glyph inside the middle 80 %


def scaled(src: Image.Image, size: int) -> Image.Image:
    return src.resize((size, size), Image.LANCZOS)


def on_background(src: Image.Image, size: int, glyph: float = 1.0) -> Image.Image:
    """``src`` scaled to ``glyph`` of ``size``, centred on the opaque background (RGB, no alpha)."""
    canvas = Image.new("RGB", (size, size), BACKGROUND)
    inner = round(size * glyph)
    mark = scaled(src, inner)
    offset = (size - inner) // 2
    canvas.paste(mark, (offset, offset), mark)
    return canvas


def main() -> None:
    src = Image.open(SOURCE).convert("RGBA")
    if src.size[0] != src.size[1]:
        raise SystemExit(f"{SOURCE} must be square, got {src.size}")
    # Pillow writes each ICO entry as a PNG (PNG-in-ICO).
    src.save(SITE / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    on_background(src, 180, glyph=0.8).save(SITE / "apple-touch-icon.png", optimize=True)
    scaled(src, 32).save(SITE / "assets" / "icon-32.png", optimize=True)
    scaled(src, 192).save(SITE / "assets" / "icon-192.png", optimize=True)
    on_background(src, 512, glyph=SAFE_ZONE).save(SITE / "assets" / "icon-maskable-512.png", optimize=True)
    print("Wrote site/favicon.ico, site/apple-touch-icon.png and site/assets/icon-32.png, icon-192.png, "
          "icon-maskable-512.png. Now run scripts/stamp-head.py.")


if __name__ == "__main__":
    main()
