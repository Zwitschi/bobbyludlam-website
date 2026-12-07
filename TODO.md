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

- [x] W1: decided to restyle the admin to the same rules (user instruction) — it is the screen used most, so a second visual language is not worth keeping.
- [x] W2: applied — `admin.css` has no gradient, shadow, keyframe, or pill left; 21 mixed radii became `var(--radius-sm)`; the five tokens it referenced that no longer exist were mapped to their replacements, so nothing falls back to an undefined value; `test_admin_stylesheet_is_flat_and_uses_site_tokens` holds it. 54 tests green and every admin route still renders.

## T11 - the sitemap lists 54 raw thumbnails

Goal: `sitemap.xml` tells crawlers which pages exist, without 54 image files alongside them.

The sitemap lists every public file under `app/static/`, which was three files before the video work and is 57
now: 54 thumbnails, two photos, and `site.css`. The page count is 60, so the file reads as 117 entries.

- [x] W1: decided pages only (recommended option chosen) — the sitemap lists pages and video pages, nothing from `app/static/`.
- [x] W2: implement the decision in `sitemap_urls()`/`static_files()` — `grep -c '<loc>' build/sitemap.xml` matches the page count (60 today) and every listed URL returns 200.
- [x] W3: update the `sitemap.xml` rows in `AGENTS.md` and `docs/deployment.md` — the documented count and the file agree.

## Deferred and blocked

- [B] T16/W6: paste the six live URLs into the Facebook Sharing Debugger, the LinkedIn Post Inspector, and the X card validator, and record what each reports; blocked by all three being browser-only; unblocks when someone runs them and posts the output. The crawler-side equivalent already passed: fetched as `facebookexternalhit/1.1`, every page returns 200 with `og:image` at 1200×630 (or 1280×720 on watch pages), served as `image/jpeg`, 77–171 KB, and each `og:url` is canonical.
