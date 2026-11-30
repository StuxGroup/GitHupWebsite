#!/usr/bin/env python3
"""Serve the local dev build (.dev/public) as a copy that is not live.

    python scripts/devserve.py [--live] [--bind ADDRESS] [--directory DIR] [port]

githup.stux.group itself is only ever served by GitHub Pages from `main`, and that is the live copy:
its robots.txt lists the sitemap and no page carries noindex. Every other copy (today: the local one
dev-server.sh/.bat builds in dev mode) must never show up in search results, so before serving, this:

- adds <meta name="robots" content="noindex, nofollow"> to every page in DIR,
- replaces DIR/robots.txt with one that allows crawling (a Disallow would hide the noindex from
  crawlers) but lists no sitemap,

and then serves DIR like `python -m http.server`, with `X-Robots-Tag: noindex, nofollow` on every
response. It only ever touches DIR, a throwaway copy of site/. With --live (dev-server --no-dev-mode)
it serves DIR as it is, the way production renders, with no marking and no header.

Copyright (c) 2026 Stux.Group. All Rights Reserved.
"""
import argparse
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROBOTS = "noindex, nofollow"
META = f'<meta name="robots" content="{ROBOTS}">'
ROBOTS_TXT = ("# Not the live copy: every page sends noindex, nofollow, so no sitemap is listed here.\n"
              "User-agent: *\nAllow: /\n")


def mark_not_live(directory: Path) -> int:
    """Add the noindex meta tag to every page under ``directory`` and swap in the non-live robots.txt."""
    marked = 0
    for page in directory.rglob("*.html"):
        html = page.read_text(encoding="utf-8")
        if 'name="robots"' in html:
            continue
        head_at = html.find("<head>")
        if head_at < 0:
            continue
        cut = html.find("\n", head_at) + 1 or head_at + len("<head>")
        page.write_text(html[:cut] + META + "\n" + html[cut:], encoding="utf-8", newline="\n")
        marked += 1
    (directory / "robots.txt").write_text(ROBOTS_TXT, encoding="utf-8", newline="\n")
    return marked


class Handler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".webmanifest": "application/manifest+json"}


class NoIndexHandler(Handler):
    def end_headers(self):
        self.send_header("X-Robots-Tag", ROBOTS)
        super().end_headers()


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="scripts/devserve.py", description=__doc__.splitlines()[0])
    p.add_argument("port", nargs="?", type=int, default=8000)
    p.add_argument("--live", action="store_true", help="serve as production renders: no noindex marking or header")
    p.add_argument("--bind", default="127.0.0.1", help="address to listen on (default: 127.0.0.1)")
    p.add_argument("--directory", default=".dev/public", help="folder to serve (default: .dev/public)")
    args = p.parse_args(argv)
    directory = Path(args.directory)
    if not args.live:
        print(f"Marked {mark_not_live(directory)} page(s) noindex; robots.txt lists no sitemap.", flush=True)
    handler = functools.partial(Handler if args.live else NoIndexHandler, directory=str(directory))
    with ThreadingHTTPServer((args.bind, args.port), handler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
