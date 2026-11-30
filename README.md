<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="site/assets/logo-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="site/assets/logo.svg">
    <img src="site/assets/logo.svg" width="220" height="64" alt="GitHup">
  </picture>
</p>

# GitHupWebsite

### *The website for [GitHup](https://github.com/StuxGroup/GitHup), with a live demo that GitHup runs itself. [A Stux.Group Service](https://services.stux.group).*

**Website:** [githup.stux.group](https://githup.stux.group) · **Live demo:** [githup.stux.group/demo](https://githup.stux.group/demo/)

## What's here

- **`site/`**: the static website (home page, `/docs/`, `/changelogs/` (with a redirect from
  `/changelog/`), `404.html`, the **Boring Legal Stuff** hub at `/legal/` with its six
  sub-pages, the grouped `/sitemap/` page with `sitemap.xml` and `robots.txt`, `assets/`, and the favicon
  set: `favicon.ico`, `apple-touch-icon.png`, `assets/icon-32.png`, `assets/icon-192.png`, the maskable
  512 px icon and `site.webmanifest`). Plain HTML, one stylesheet and a few small scripts, no build step. The
  look follows GitHup's social preview: the purple-to-blue
  (`#b06bff` → `#3ba7ff`) gradient on dark `#0d1117`, or on a light theme that follows the
  system until the header toggle picks one. `/docs/` renders GitHup's README (from the `v1`
  tag) in the browser, the same way `/changelogs/` renders the changelogs.
- **`.githup.yml`**: the demo's monitors, in groups: the GitHup website, Stux.Group, some Stux.Group
  brands and the Ream.st streaming sites, plus a collapsed *Outage demo* group whose monitor (`thispagedoesnotexist.stuxgroup.net`) is meant
  to be down, so the demo always shows an outage and a group opening itself.
- **`CHANGELOG.md`** and **`VERSION.md`** are published with the site: `/changelogs/` renders
  the changelog (next to GitHup's own, fetched from its `v1` tag) and every footer shows the
  version.
- **`data/`**: the demo's monitoring history, committed by `github-actions[bot]` after every check.
- **`.github/workflows/site.yml`**: runs a GitHup `check` on a `*/5` schedule (GitHub runs it best-effort, often far less often), then (when a status
  changes, hourly, and on every push to `site/`) copies `site/`, `CHANGELOG.md` and `VERSION.md` into `_site`, builds the GitHup
  status page into `_site/demo` with `site-dir`, and deploys `_site` with `actions/deploy-pages`.
- **`scripts/`**: small generators whose output is committed, plus the local server:
  - `build-sitemap.py`: the one grouped page list, and from it the sitemap page, `sitemap.xml` and `robots.txt`.
  - `build-discord-embeds.py`: the Discord link preview in each page's `<head>`, with the Open Graph tags as its
    fallback.
  - `make-icons.py`: rebuilds the favicon set from `site/assets/icon.png` (needs Pillow; run by hand when the
    icon changes).
  - `stamp-head.py`: writes the five icon tags, each with `?v=<VERSION.md>`, into every page. The commit
    scripts run it, so a release always busts the icon cache on phones and browsers.
  - `devserve.py`: what `dev-server` serves with (see Local development).
- **`tests/`**: plain-Python tests, no dependencies: `./tests/run.sh`.

Incidents on the demo are real: when a demo monitor goes down, GitHup opens an Issue on this
repository labelled `githup`, `incident` and `demo`, and closes it on recovery.

## Local development

```bash
./dev-server.sh                 # or dev-server.bat on Windows; add a port as the last argument
./dev-server.sh --no-dev-mode   # production rendering, no dev banner
./dev-server.sh --lan           # also reachable from phones/tablets on your network
```

`dev-server` copies `site/` into `.dev/public`, generates 90 days of example data for the demo
monitors, builds the demo into `.dev/public/demo` and serves everything at
`http://127.0.0.1:8000`, so `/demo/` works just as it does live. It uses GitHup from
`$GITHUP_PATH`, a sibling `../GitHup` checkout, or a fresh clone in `.dev/GitHup`.

The server listens on `127.0.0.1` only. `--lan` listens on `0.0.0.0` instead and prints a URL for each of the
machine's IPv4 addresses (usually the `192.168.x.x` one) to open on another device; allow Python through the
firewall if asked. Opened that way, the home page's demo preview still reads the local `/demo/summary.json`.

GitHub Pages only ever serves the live copy, from `main`: its `robots.txt` lists the sitemap and no page
carries `noindex`. The local copy in dev mode is not live, so `scripts/devserve.py` marks every page with
`<meta name="robots" content="noindex, nofollow">`, swaps in a `robots.txt` that allows crawling but lists no
sitemap, and sends `X-Robots-Tag: noindex, nofollow` on every response. `--no-dev-mode` serves it exactly the way
production renders.

## Versioning

GitHupWebsite uses [Date Versioning](https://datevers.ing): each version is the UTC release date
as `YY.MM.DD` (e.g. `v26.10.23`), plus `-1`, `-2`... for later releases the same UTC day
(`v26.10.23-1`). The current version is in [`VERSION.md`](VERSION.md); releases up to v1.4.4 used
Semantic Versioning. See [CHANGELOG.md](CHANGELOG.md) for what changed in each release.

Releases are committed and tagged on the `test` branch, then go `test` → `staging` → `main` through pull requests;
the site goes live when the pull request from `staging` into `main` is merged. See
[Branches and going live](CONTRIBUTING.md#branches-and-going-live).

## Hosting

GitHub Pages, deployed by Actions (**Settings → Pages → Source: GitHub Actions**), with the custom
domain `githup.stux.group` set in the Pages settings. DNS: a `CNAME` record for `githup` pointing
at `stuxgroup.github.io`.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Work happens on `test` (or a branch off it), never on `main`. Changes reach `main` only through a pull request from `test`; the release commit and tag are made on `test` and go live when the pull request is merged.

## License

The website code is MIT, copyright © Stux.Group, see [LICENSE](LICENSE). The GitHup name, logo
and branding are not covered by the license.

---

*GitHup is [a Stux.Group Service](https://services.stux.group), built & maintained by <img src="https://github.com/StuxGroup.png" height="14" alt="Stux.Group" valign="middle"> [Stux.Group](https://github.com/StuxGroup).  
GitHup is a part of the <picture><source media="(prefers-color-scheme: dark)" srcset="https://global.media.stux.group/icon-light.png"><source media="(prefers-color-scheme: light)" srcset="https://global.media.stux.group/icon-dark.png"><img src="https://global.media.stux.group/icon-dark.png" height="14" alt="Stux.Group" valign="middle"></picture> Stux.Group Brand of Companies.*
