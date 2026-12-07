# TODO

Current focus: `T8` — split the single page into pages. Working branch `feat/multi-page-split` (created
2026-12-07); Netlify only builds `main`, so nothing here can reach production before the merge in `T10`.

Markers in use: `[ ]` open, `[A]` active, `[B]` blocked, `[C]` decision needed, `[D]` deferred,
`[x]` done with the proving command.

## T8 - split the single page into pages

Goal: `/` becomes a landing page (hero, one summary per section, links), and every content section gets its
own page. The exporter, sitemap, and navigation are driven by one page list instead of three hand-kept copies.

Today `app/templates/index.html` renders every key in `siteContent.json` as a section on one page, and
`build_static_site.py` hardcodes the route-to-filename map. Adding a page currently means editing four
places by hand.

- [C] W1: pick the URL shape — directory URLs (`/biography/`, `/videos/`, served from `biography/index.html`) or flat files (`/biography.html`). Recommended: directories, and pay the exporter cost in `T8/W6`. The exporter rewrites `"/static/` to `"static/`, which only works at the site root; a one-level page needs `../static/`.
- [ ] W2: put the page list in one place — a `PAGES` tuple in `app/pages.py` holding slug, template, `siteContent.json` key, and navigation label; routes, landing cards, sitemap, and the exporter all read it.
- [ ] W3: add the section routes — `/biography/`, `/portfolio/`, `/contact/` render from `siteContent.json` through one `page.html` template; `/` keeps `index.html`.
- [ ] W4: reserve slugs — a page slug that collides with `admin`, `robots.txt`, `sitemap.xml`, `static`, or an existing route fails loudly at import time instead of at deploy time.
- [ ] W5: rebuild the landing page — hero as today, then one summary card per page with its title, a short summary, and a link; remove the in-page section nav.
- [ ] W6: make the exporter depth-aware — `_relativize_static_urls` takes the page's depth (`""` at root, `"../"` one level down), writes `<slug>/index.html`, and iterates `PAGES` instead of the hardcoded dict.
- [ ] W7: add `summary` to each page in `siteContent.json` — the landing cards read it, so the landing copy is not duplicated in a template.
- [ ] W8: per-page metadata — extend `siteMeta.json` with `pages.<slug>.{title, description, image}`, fall back to `common` when a page has no entry, and emit per-page `canonical` and `og:url` from the page URL.
- [ ] W9: list every page in `sitemap.xml` — `grep -c '<loc>' build/sitemap.xml` equals the page count plus the public assets.
- [ ] W10: keep internal links relative between pages (`../portfolio/`, `../../` from a nested page) so the export works on any host — `grep -c 'href="/' build/**/*.html` returns 0 except for external links.
- [ ] W11: tests — every page route returns 200 with its own `<title>`, the landing page links to every page, and the export writes each page with the correct static prefix (`.venv/bin/python -m pytest -q`).
- [ ] W12: update `README.md`, `AGENTS.md` (route list, repository map, page recipe), and `docs/deployment.md` if the publish tree changes shape.

## T9 - the video page meets Google's video guidelines

Goal: a video page built as a real watch page, with `VideoObject` structured data that satisfies Google's
required properties and the discoverability rules for embeds. Source: Google Search Central, *Video SEO best
practices* and *Video (`VideoObject`) structured data*, read 2026-12-07.

What Google actually requires, so the work items can be checked against it: required `name`, `thumbnailUrl`,
`uploadDate`; recommended `contentUrl`/`embedUrl`, `description`, `duration`, `creator`; the watch page must
be indexed, the video must be embedded and not hidden behind other elements, the embed must load without a
user action, URLs must be stable, and a page that merely lists several videos of equal prominence is a
category page, not a watch page.

- [ ] W1: add `app/content/videos.json` — one entry per video with `slug`, `youtube_id`, `title`, `description`, `upload_date` (ISO 8601 with offset), `duration` (ISO 8601, e.g. `PT4M32S`), `thumbnail`, and `transcript`. Seed it with the video already on the portfolio section (`KZcnEGG-WDw`).
- [C] W2: pick the page shape — one watch page per video (`/videos/<slug>/`) plus a `/videos/` listing, or one `/videos/` page for the single clip. Recommended: watch page per video with a listing index, because Google explicitly does not treat a multi-video listing as a watch page; with one clip today the listing is cheap to build and correct later.
- [ ] W3: give each video a stable thumbnail — 1280×720 JPEG under `app/static/images/videos/<slug>.jpg`, committed, and referenced by an absolute URL in the markup.
- [ ] W4: emit `VideoObject` JSON-LD on the watch page — `name`, `thumbnailUrl`, `uploadDate`, `description`, `duration`, `embedUrl` (`https://www.youtube.com/embed/<id>`), `creator`; unique `name` and `description` per video; a test asserts the block parses, has the three required properties, and that `uploadDate`/`duration` match ISO 8601.
- [ ] W5: player markup that Google can find — the `<iframe>` is in the server-rendered HTML (no click-to-load facade, no JavaScript-injected player), with `title`, `allowfullscreen`, `referrerpolicy`, no `#fragment` in `src`, and a responsive wrapper so it does not overflow on mobile.
- [ ] W6: watch-page content — the video title as the single `<h1>`, the visible description and upload date, and a transcript or caption notes below the player; nothing behind tabs or accordions.
- [ ] W7: per-page metadata for watch pages — unique `<title>` and description, `og:type=video.other`, and a `canonical` on the watch page URL.
- [ ] W8: validate, and record what was run — `python3 -m http.server` over `build/`, paste the watch page's HTML into the Rich Results Test *Code* tab (a branch URL cannot be fetched by Google), and note the result on this item. Add the video page to the sitemap.
- [ ] W9: document the constraints in `AGENTS.md` traps — embeds must stay server-rendered, thumbnails stay at stable URLs, and one watch page per video.

## T10 - local review of the multi-page branch

Goal: the pages are reviewed in a browser on this branch before anything is merged or deployed.

- [ ] W1: the branch serves everything — `.venv/bin/python run.py` from `feat/multi-page-split`, and `/`, `/biography/`, `/portfolio/`, `/videos/`, `/contact/` each return 200 with their own HTML, plus `python build_static_site.py` reporting no errors.
- [C] W2: the user reviews the local pages — open `http://127.0.0.1:5000/`, then each page, at desktop and mobile widths, and report problems. Question: is the split, the landing-page summary, and the video page approved as built? Recommended: review the video page against a real Google Rich Results Test run before approving.
- [ ] W3: fix whatever the review found — each finding becomes its own work item under `T8` or `T9`, fixed and verified, never patched silently in the review commit.
- [C] W4: approve the merge — question: merge `feat/multi-page-split` into `main` now, which deploys on push? Recommended: merge only after `W2` and `W3` are clear, then run the live checks from `docs/deployment.md` and record them in `DONE.md`.

## Deferred and blocked

- [B] Landing-page summary length and voice: deferred: the copy depends on `T8/W7` existing first; revisit when the landing page is built and the user can read the four summaries together.
