"""The favicon set at the site root and the tags every page's <head> carries for it."""
import importlib.util
import json
import re
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
PNG = b"\x89PNG\r\n\x1a\n"

_spec = importlib.util.spec_from_file_location("stamp_head", ROOT / "scripts/stamp-head.py")
STAMP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(STAMP)
VERSION = (ROOT / "VERSION.md").read_text(encoding="utf-8").strip()
# The five tags, each with ?v=<VERSION.md>; scripts/stamp-head.py writes them (the commit scripts run it).
TAGS = STAMP.icon_tags(VERSION)
ICON_LINK = re.compile(r'<link rel="(?:icon|apple-touch-icon|manifest)"[^>]*>')


def png_size(data: bytes):
    assert data[:8] == PNG
    return struct.unpack(">II", data[16:24])


def png_colour_type(data: bytes) -> int:
    return data[25]


class FaviconTest(unittest.TestCase):
    def test_favicon_ico_holds_16_32_and_48px_pngs(self):
        data = (SITE / "favicon.ico").read_bytes()
        reserved, kind, count = struct.unpack("<HHH", data[:6])
        self.assertEqual((0, 1), (reserved, kind))
        sizes = set()
        for i in range(count):
            entry = data[6 + 16 * i: 22 + 16 * i]
            size, offset = struct.unpack("<II", entry[8:16])
            image = data[offset:offset + size]
            self.assertEqual(PNG, image[:8], "PNG-in-ICO")
            sizes.add(png_size(image))
        self.assertEqual({(16, 16), (32, 32), (48, 48)}, sizes)

    def test_apple_touch_icon_is_180px_and_opaque(self):
        data = (SITE / "apple-touch-icon.png").read_bytes()
        self.assertEqual((180, 180), png_size(data))
        self.assertIn(png_colour_type(data), (0, 2), "no alpha channel: iOS fills transparency with black")

    def test_manifest(self):
        m = json.loads((SITE / "site.webmanifest").read_text(encoding="utf-8"))
        for key in ("name", "short_name", "theme_color", "background_color"):
            self.assertTrue(m.get(key), key)
        self.assertEqual("/", m["start_url"])
        self.assertEqual("standalone", m["display"])
        found = set()
        for icon in m["icons"]:
            data = (SITE / icon["src"].lstrip("/")).read_bytes()
            w, h = png_size(data)
            self.assertEqual(icon["sizes"], f"{w}x{h}", icon["src"])
            if icon.get("purpose") == "maskable":
                self.assertIn(png_colour_type(data), (0, 2), "the maskable icon needs an opaque background")
            found.add((w, icon.get("purpose", "any")))
        self.assertLessEqual({(192, "any"), (512, "any"), (512, "maskable")}, found)

    def test_32_and_192_px_pngs(self):
        self.assertEqual((32, 32), png_size((SITE / "assets/icon-32.png").read_bytes()))
        self.assertEqual((192, 192), png_size((SITE / "assets/icon-192.png").read_bytes()))

    def test_tags_carry_the_current_version(self):
        self.assertEqual(5, len(TAGS))
        for tag in TAGS:
            self.assertIn(f"?v={VERSION}", tag)
        self.assertIn('rel="apple-touch-icon" sizes="180x180"', TAGS[3])

    def test_every_page_links_the_set(self):
        pages = sorted(SITE.rglob("*.html"))
        self.assertTrue(pages)
        for p in pages:
            head = p.read_text(encoding="utf-8").split("</head>", 1)[0]
            self.assertIn("<head", head, p)
            # exactly the five tags, in order: a stale ?v= means scripts/stamp-head.py wasn't run
            self.assertEqual(TAGS, ICON_LINK.findall(head), p.relative_to(SITE).as_posix())


if __name__ == "__main__":
    unittest.main()
