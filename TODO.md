# TODO

Current focus: `T11` — the sitemap lists every video thumbnail as a URL.

Markers in use: `[ ]` open, `[A]` active, `[B]` blocked, `[C]` decision needed, `[D]` deferred,
`[x]` done with the proving command.

## T11 - the sitemap lists 54 raw thumbnails

Goal: `sitemap.xml` tells crawlers which pages exist, without 54 image files alongside them.

The sitemap lists every public file under `app/static/`, which was three files before the video work and is 57
now: 54 thumbnails, two photos, and `site.css`. The page count is 60, so the file reads as 117 entries.

- [C] W1: decide what the sitemap should contain — pages only, pages plus a curated asset list, or the current every-public-file behaviour. Recommended: pages only, because a sitemap exists to get URLs indexed, and a crawlable JPEG adds nothing.
- [ ] W2: implement the decision in `sitemap_urls()`/`static_files()` — `grep -c '<loc>' build/sitemap.xml` matches the page count (60 today) and every listed URL returns 200.
- [ ] W3: update the `sitemap.xml` rows in `AGENTS.md` and `docs/deployment.md` — the documented count and the file agree.
