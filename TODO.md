# TODO

Current focus: `T11` — the sitemap still lists 54 thumbnails. `T13` (the admin stylesheet) is the next decision.

Markers in use: `[ ]` open, `[A]` active, `[B]` blocked, `[C]` decision needed, `[D]` deferred,
`[x]` done with the proving command.

## T17 - bing verification

- [ ] add `<meta name="msvalidate.01" content="7141B043C1C90CDF97C9FF69F0080B25" />` to the `<head>` of the main HTML template.

## T13 - the admin stylesheet still carries the old look

Goal: the local admin matches the flat visual rules, or the difference is a recorded decision.

`app/static/css/admin.css` was out of scope for `T12` and still contains 5 gradient declarations, 3
box-shadows, a keyframe animation, and 21 `border-radius` rules. The admin is local-only, which is why it was
not bundled into the public restyle.

- [C] W1: decide whether the admin needs the same pass — question: restyle `admin.css` to the same flat rules, or accept a themed admin? Recommended: restyle it, because the editor is the one screen used daily and a second visual language costs more than it saves.
- [ ] W2: apply the decision and record the outcome — `.venv/bin/python -m pytest -q` still green and the admin pages load with no console errors.

## T11 - the sitemap lists 54 raw thumbnails

Goal: `sitemap.xml` tells crawlers which pages exist, without 54 image files alongside them.

The sitemap lists every public file under `app/static/`, which was three files before the video work and is 57
now: 54 thumbnails, two photos, and `site.css`. The page count is 60, so the file reads as 117 entries.

- [x] W1: decided pages only (recommended option chosen) — — pages only, pages plus a curated asset list, or the current every-public-file behaviour. Recommended: pages only, because a sitemap exists to get URLs indexed, and a crawlable JPEG adds nothing.
- [x] W2: implement the decision in `sitemap_urls()`/`static_files()` — `grep -c '<loc>' build/sitemap.xml` matches the page count (60 today) and every listed URL returns 200.
- [x] W3: update the `sitemap.xml` rows in `AGENTS.md` and `docs/deployment.md` — the documented count and the file agree.

## Deferred and blocked

- [B] T16/W6: paste the six live URLs into the Facebook Sharing Debugger, the LinkedIn Post Inspector, and the X card validator, and record what each reports; blocked by all three being browser-only; unblocks when someone runs them and posts the output. The crawler-side equivalent already passed: fetched as `facebookexternalhit/1.1`, every page returns 200 with `og:image` at 1200×630 (or 1280×720 on watch pages), served as `image/jpeg`, 77–171 KB, and each `og:url` is canonical.
