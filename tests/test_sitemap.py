"""The sitemap page, sitemap.xml and robots.txt (live), and the not-live local copy scripts/devserve.py serves."""
import importlib.util
import re
import shutil
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SM = _load("build_sitemap", "scripts/build-sitemap.py")
DEV = _load("devserve", "scripts/devserve.py")


def pages():
    return sorted(SITE.rglob("*.html"))


def is_redirect(html: str) -> bool:
    return 'http-equiv="refresh"' in html


def locs():
    return [e.text for e in ET.parse(SITE / "sitemap.xml").getroot().findall("s:url/s:loc", NS)]


class SitemapTest(unittest.TestCase):
    def test_committed_files_match_the_page_list(self):
        """site/sitemap.xml and site/sitemap/index.html are generated: re-run scripts/build-sitemap.py."""
        self.assertEqual(locs(), [SM.BASE_URL + p[0] for p in SM.PAGES])

    def test_xml_uses_absolute_urls_of_existing_pages(self):
        for loc in locs():
            self.assertTrue(loc.startswith(SM.BASE_URL + "/"), loc)
            path = loc[len(SM.BASE_URL):]
            if path == "/demo/":  # built by GitHup at deploy time
                continue
            self.assertTrue((SITE / path.lstrip("/") / "index.html").is_file(), path)

    def test_page_is_grouped_and_links_every_page(self):
        html = (SITE / "sitemap" / "index.html").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'<h2 class="sitemap-group">([^<]+)</h2>', html),
                         [title for title, _ in SM.GROUPS])
        self.assertIn("Boring Legal Stuff", [title for title, _ in SM.GROUPS])
        self.assertEqual(len(dict(SM.GROUPS)["Boring Legal Stuff"]), 7, "the hub and its 6 sub-pages")
        cards = re.findall(r'<li><a href="([^"]+)"><strong>', html)
        self.assertEqual([SM.BASE_URL + c for c in cards], locs())
        self.assertIn('<a href="/sitemap.xml">sitemap.xml</a>', html)
        self.assertIn('<p class="crumbs"><a href="/">Home</a> / Sitemap</p>', html)

    def test_every_footer_links_the_sitemap_next_to_boring_legal_stuff(self):
        for p in pages():
            html = p.read_text(encoding="utf-8")
            if is_redirect(html):
                continue
            footer = html[html.index("<footer"):]
            self.assertRegex(footer, r'<a href="/legal/">Boring Legal Stuff</a></li>\s*<li><a href="/sitemap/">Sitemap</a>',
                             p.relative_to(SITE).as_posix())

    def test_live_robots_lists_the_sitemap_and_disallows_nothing(self):
        robots = (SITE / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("User-agent: *\nAllow: /", robots)
        self.assertIn(f"Sitemap: {SM.BASE_URL}/sitemap.xml", robots)
        self.assertNotIn("Disallow", robots)

    def test_live_pages_carry_no_noindex(self):
        for p in pages():
            self.assertNotIn("noindex", p.read_text(encoding="utf-8"), p.relative_to(SITE).as_posix())


class NotLiveCopyTest(unittest.TestCase):
    """The local dev copy: noindex on every page and response, robots.txt with no sitemap."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.copy = self.tmp / "public"
        shutil.copytree(SITE, self.copy)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_mark_not_live(self):
        marked = DEV.mark_not_live(self.copy)
        self.assertEqual(marked, len(list(self.copy.rglob("*.html"))))
        robots = (self.copy / "robots.txt").read_text(encoding="utf-8")
        self.assertNotIn("Sitemap:", robots)
        self.assertNotIn("Disallow", robots)
        self.assertIn("User-agent: *\nAllow: /", robots)
        for p in self.copy.rglob("*.html"):
            head = p.read_text(encoding="utf-8").split("</head>", 1)[0]
            self.assertEqual(head.count('<meta name="robots" content="noindex, nofollow">'), 1, p)
        self.assertEqual(DEV.mark_not_live(self.copy), 0, "running it twice adds nothing")

    def test_served_with_x_robots_tag_and_manifest_type(self):
        class Quiet(DEV.NoIndexHandler):
            def log_message(self, *args):
                pass

        with ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(self.copy))) as httpd:
            threading.Thread(target=httpd.serve_forever, daemon=True).start()
            try:
                base = f"http://127.0.0.1:{httpd.server_address[1]}"
                for path in ("/", "/favicon.ico", "/apple-touch-icon.png", "/site.webmanifest", "/missing"):
                    try:
                        resp = urllib.request.urlopen(base + path)
                    except urllib.error.HTTPError as e:
                        resp = e
                    self.assertEqual(resp.headers["X-Robots-Tag"], "noindex, nofollow", path)
                    if path != "/missing":
                        self.assertEqual(resp.status, 200, path)
                self.assertTrue(urllib.request.urlopen(base + "/site.webmanifest").headers["Content-Type"]
                                .startswith("application/manifest+json"))
            finally:
                httpd.shutdown()


if __name__ == "__main__":
    unittest.main()
