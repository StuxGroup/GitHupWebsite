# Changelog

All notable changes to GitHupWebsite (githup.stux.group) are documented here. It follows
[Date Versioning](https://datevers.ing): each version is the UTC release date as `YY.MM.DD`, plus
`-1`, `-2`... for later releases the same day. Releases up to v1.4.4 used Semantic Versioning.

## v26.11.30

### Added

- The icon set phones, tablets and bookmarks look for: a 32 px PNG next to the existing ones, and
  `scripts/make-icons.py`, which rebuilds the whole set (`favicon.ico` with 16/32/48 px, the 180 px Apple icon
  on the dark background, the 32 and 192 px PNGs, and a maskable 512 px icon with the mark in the middle 80 %)
  from `site/assets/icon.png`
- `scripts/stamp-head.py`: writes the five icon tags into every page, each with `?v=<version>`, so a release
  busts the icon cache. The commit scripts run it, and a test fails if a page's version is stale
- A not-live local copy: in dev mode, `scripts/devserve.py` marks every page noindex, nofollow, serves a
  `robots.txt` that allows crawling but lists no sitemap, and sends `X-Robots-Tag: noindex, nofollow`.
  `--no-dev-mode` serves the site the way production renders
- Tests for the sitemap (groups, cards matching `sitemap.xml`, the footer link), the live `robots.txt`, no
  noindex on live pages, and the not-live local copy

### Changed

- The sitemap page shows its cards in groups: GitHup, About, and Boring Legal Stuff with its six pages.
  The page and `sitemap.xml` still come from one list in `scripts/build-sitemap.py`
- Every page's head now carries exactly five icon tags: `favicon.ico` (48x48), `icon-32.png`, `icon-192.png`,
  `apple-touch-icon.png` (`sizes="180x180"`) and `site.webmanifest`, replacing the SVG and 512 px tags (the
  manifest still lists the 512 px icons)
- `site.webmanifest` uses `"display": "standalone"`
- The maskable icon's mark now fills the 80 % safe zone instead of about 60 %

### Fixed

- Icon links had no cache-buster, so phones, home screens and bookmarks could keep showing an old icon after
  it changed; there was also no 32 or 192 px icon tag, and the Apple icon tag had no size. (The icon itself was
  already served: `favicon.ico`, the Apple icon and the manifest were all in place.)
- The old `/changelog/` redirect page carried `noindex`, the only one on the live site. It already points to
  `/changelogs/` with a canonical link and a redirect, so the noindex is gone

## v26.11.15-1

### Changed

- Branches: releases now go `test` → `staging` → `main` through pull requests. `staging` is the last check before
  live, and `main` (which deploys githup.stux.group) only changes through a pull request from `staging`.
  `commit.sh`/`commit.bat` refuse to run on `staging` or `main` and print the push command and both
  `gh pr create` commands after tagging
- CI also runs on pushes to `staging`
- CONTRIBUTING's "Branches" section is now "Branches and going live", and the README's Versioning section
  describes the new flow

## v26.11.15

### Added

- `dev-server.sh`/`.bat --lan`: listens on `0.0.0.0` instead of `127.0.0.1` and prints a URL for each of the
  machine's IPv4 addresses, so the site and demo open on phones and other devices on your network. Without it
  the dev server stays on `127.0.0.1` only

### Changed

- The home page's demo preview treats private network addresses (`192.168.x.x`, `10.x`, `172.16-31.x`,
  `100.64-127.x`) as local, like `127.0.0.1`, so over `--lan` it shows the local demo data instead of the live
  repo's

## v26.11.13-1

### Changed

- The Imprint's registered office now ends in "England, United Kingdom": 124 City Road, London, EC1V 2NX, England,
  United Kingdom

## v26.11.13

### Changed

- The Imprint shows Stux Group Ltd's new registered office, 124 City Road, London, EC1V 2NX, England (was 82a James
  Carter Road, Mildenhall, England, IP28 7DE). The company number and "registered in England and Wales" are
  unchanged, and the Imprint's effective date is now 13 November 2026
- `site/sitemap.xml` regenerated: two `lastmod` dates catch up with the v26.11.08 release

## v26.11.08

### Added

- The home page's demo card shows how often the demo was really checked, read from the new `cadence` in GitHup
  v26.11.08's `summary.json`: "Updated 4 min ago · checked about every 2 h 40 min". Without that field it shows
  only "Updated …" as before

### Changed

- The site no longer promises a check every 5 minutes, because GitHub runs the `*/5` schedule best-effort and
  often only a few times a day. The home page lede, the demo card, the "Scheduled checks" feature card (was
  "Checks every 5 minutes"), the quick start, the demo section, the demo's `.githup.yml` description and comment,
  the workflow comment, the README and the home page's Discord preview now say "checked regularly" or that the
  workflow *asks* for a check every 5 minutes
- `site/sitemap.xml` regenerated, which also corrects two stale `lastmod` dates

## v26.11.06-1

### Added

- A **Branches** section in `CONTRIBUTING.md`: work on `test`, reach `main` only through a pull request that needs CI to pass and is merged by Leo, with release commits and tags made on `test`
- A CI workflow (`.github/workflows/ci.yml`) that runs the tests on pushes to `main` and `test` and on pull requests

### Changed

- `README.md`'s Versioning section says releases are tagged on `test` and go live when the pull request into `main` is merged

## v26.11.06

### Changed

- `README.md` describes the demo's monitor groups as they are (the GitHup website, Stux.Group, some Stux.Group
  brands and the Ream.st streaming sites, plus the outage demo)
- `README.md` and `CONTRIBUTING.md` describe the branch flow: work and release tags on `test`, reaching `main` (and
  the live site) through a pull request. `commit.sh` and `commit.bat` suggest pushing to `test`

## v26.10.23

### Added

- A Discord link preview (a component embed) in the `<head>` of every page except `404.html`: the
  home page, `/docs/`, `/changelogs/` and the legal hub get their own previews, every other page a
  generic one with its name and description. Names and descriptions are shown as plain text, never
  as Discord formatting, and a preview that would be over Discord's 3,000-byte limit is left out, so
  Discord falls back to the Open Graph tags every page keeps. They're generated by
  `scripts/build-discord-embeds.py`
- A full favicon set at the site root: `favicon.ico` (16, 32 and 48px), `apple-touch-icon.png`
  (on a solid background, since iOS fills transparency with black) and `site.webmanifest` with
  192px, 512px and maskable 512px icons, linked from every page
- Tests (`tests/run.sh`, plain Python, no dependencies) for the version, the changelog page, the
  Discord previews and the favicons

### Changed

- Switched from Semantic Versioning (the last version was v1.4.4) to
  [Date Versioning](https://datevers.ing): versions are the UTC release date, `YY.MM.DD`, plus
  `-1`, `-2`... for later releases the same day
- `commit.sh` and `commit.bat` refuse a `VERSION.md` that isn't a valid Date Version or is dated
  after today (UTC), and warn when it's dated before today
- The changelogs page shows a same-day release number (`v26.10.23-1`) in a changelog's version badge

## v1.4.4

### Changed

- The logos and icons in the Markdown docs (README and the like) follow GitHub's light or dark theme, using each brand's `logo-light`/`logo-dark` and `icon-light`/`icon-dark` files

## v1.4.3

### Changed

- `max_response_time` raised to 15 seconds (GitHup's new default), so a slow but working site is no longer shown as degraded

## v1.4.2

### Changed

- The footer's copyright year is worked out automatically: the start year alone in the first year, then START–CURRENT

## v1.4.1

### Changed

- The copyright line reads Stux.Group instead of Stux Group Ltd

### Fixed

- The footer's Created-with icons are optically sized, so the heart no longer looks bigger than the code and coffee icons

## v1.4.0

### Added

- `/sitemap/`, a page in the site's own layout listing every page with its full URL, and `sitemap.xml` for crawlers, both generated by `scripts/build-sitemap.py` (the page list lives in that script; `<lastmod>` is each page's last git commit date). It covers the home page, `/docs/`, `/demo/`, `/changelogs/` and the legal pages
- `robots.txt` with a `Sitemap:` line, and a **Sitemap** link in every footer next to Boring Legal Stuff
- All three are in `site/`, so the Pages workflow already publishes them

## v1.3.0

### Added

- A **Created with** line in the footer of every page: a heart, code brackets and a coffee mug, by Stux.Group

### Changed

- The dev-mode banner is the shared Stux site banner: a muted strip with a label chip and a faint icon pattern, replacing the yellow hazard stripes. It stays at the top and pushes the page down by its exact height, and the sticky header and the docs' table of contents sit below it, so nothing is covered, including on phones. In dev mode, `?banner=soon,maintenance,site` previews the other banner styles
- The dev banner is switched on by `dev-server.sh`/`.bat` (they write `assets/dev-mode.js` into the local build) instead of by looking at the hostname, so `--no-dev-mode` now hides it; the old `?nodev=1` is gone
- The footer's GitHup logo is muted until hovered or focused, fading in smoothly (the same filter functions in every state), and "A Stux.Group Service" fades the same way
- The footer's copyright sign is an icon, with a hidden "©" for screen readers
- `dev-server.sh` also finds the GitHup checkout at `../../Stux.Group/GitHup`

## v1.2.0

### Added

- A **Docs** section at `/docs/`: GitHup's README, fetched from the `v1` tag and rendered in the page (like the changelogs), so the docs always match the release every `@v1` workflow runs and never need copying; headings get anchors matching GitHub's, code blocks a copy button, relative links point into the repo, and the table of contents is built from the headings, beside the text on wide screens and folded away on phones; linked from the header and the footer
- A **Changelogs** page at `/changelogs/` with a tab for this website and a tab for the GitHup action (the `v1` release), each showing its current version; `/changelogs/#website` and `/changelogs/#githup` open a tab directly, and sections always render as Added, Changed, Fixed, Removed, Security, Deprecated with the standard badge colours
- `/changelog/` redirects to `/changelogs/`, keeping the `#tab`
- A light theme across the whole site: it follows the system setting until the new header toggle picks light or dark, and remembers that choice under the same key GitHup status pages use, so the site and `/demo/` stay in step; the logo, code blocks and changelog badges (darker shades of the standard colours) all switch with it
- Three home page feature cards: **Groups**, **Deploy your way** and **A config that catches typos**
- The demo's status page footer links to `/changelogs/`, labelled with this website's version (`site.changelog`, GitHup v1.4.0)

### Changed

- The footer's Stux.Group logo link is replaced by the website's version number (read from `VERSION.md`), linking to `/changelogs/`; "A Stux.Group Service" stays
- The footer's **Documentation** and **Changelogs** links now open `/docs/` and `/changelogs/` instead of GitHub, and the quick start's "README" link points at the docs
- The demo groups its monitors (GitHup v1.4.0 `groups`): GitHup Website ungrouped, then **Stux.Group**, **Brands**, **Streaming** and a collapsed **Outage demo** group, which opens itself because its monitor is always down
- The site build and `dev-server.sh`/`.bat` publish `CHANGELOG.md` and `VERSION.md` with the site, and pushes that change either file redeploy it
- The Privacy Policy mentions that the changelogs page loads GitHup's changelog, and the docs load GitHup's README, from `raw.githubusercontent.com`

## v1.1.0

### Added

- An "Always Down (on purpose)" demo monitor for `thispagedoesnotexist.stuxgroup.net`, which only redirects to stux.group; with `follow_redirects: false` and `expected: [200]` its 302 counts as down, so the demo always shows what an outage and its incident Issue look like
- Demo monitors for more Stux.Group services and companies: Stux.Dev, Stux.Music, Ream.st, Multi.st Twitch and Multi.st YouTube

### Changed

- The home page's live preview lists down and degraded monitors first, so an outage is always visible in it

### Removed

- The GitHub monitor from the demo, which now only checks Stux.Group services

## v1.0.2

### Changed

- The home page's quick-start workflow snippet uses `actions/checkout@v7`, matching GitHup v1.2.1's template

## v1.0.1

### Changed

- The site workflow now uses `actions/checkout@v7`, `actions/configure-pages@v6`, `actions/upload-pages-artifact@v5` and `actions/deploy-pages@v5`, which run on Node 24, clearing GitHub's Node 20 deprecation warnings

### Fixed

- `commit.sh` and `dev-server.sh` are now committed as executable, so `./commit.sh` and `./dev-server.sh` run straight from a fresh clone on macOS and Linux

## v1.0.0

### Added

- The GitHup website for `githup.stux.group`, styled after GitHup's social preview (dark background, purple-to-blue gradient): a home page with a hero, a live preview of the demo's current status, features, how it works, a quick start with copyable config and workflow snippets, and a demo call-to-action
- A live GitHup demo at `/demo/`: a real GitHup status page for a few Stux.Group services and GitHub, checked every 5 minutes from this repository (`.githup.yml`), with real incident Issues
- `.github/workflows/site.yml`: a GitHup `check` every 5 minutes, then a build that copies `site/` and builds the demo into `/demo` with GitHup's `site-dir` input, deployed with `actions/deploy-pages` when a status changes, hourly and on pushes
- The **Boring Legal Stuff** hub at `/legal/` with Privacy Policy, Terms and Ethics, Cookies Policy, Imprint, Disclaimer and Opt-Out Preferences, linked from every footer
- "A Stux.Group Service" branding on the home page and in every footer, the README and CONTRIBUTING, a custom 404 page, Open Graph tags using GitHup's social preview, and favicons
- `dev-server.sh`/`dev-server.bat` that build the site and a demo from generated example data into `.dev/public` and serve it locally with `DEV_MODE` on by default (`--no-dev-mode` to opt out)
- `commit.sh`/`commit.bat` release scripts that read `VERSION.md` and tag `vX.Y.Z`
