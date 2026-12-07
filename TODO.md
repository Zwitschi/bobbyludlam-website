# TODO

Current focus: `T16/W6` — the metadata and graph work is built on `feat/opengraph`; only the live debugger pass
remains, after the merge. `T11` and `T13` stay open behind it.

Markers in use: `[ ]` open, `[A]` active, `[B]` blocked, `[C]` decision needed, `[D]` deferred,
`[x]` done with the proving command.

## T12 - remove the AI-default visual patterns

Goal: the site stops reading as a generated dark-neon template: no glass, no glow, no gradients, no pills, no
uppercase kickers, no radius on everything. Same content, same pages, plainer presentation.

Audit against the `de-ai-ui` list, with where each one lives:

| Banned pattern | Present | Evidence |
| --- | --- | --- |
| Pill buttons/tags on more than a third of interactive elements | yes | `.section-nav a { border-radius: 999px }` (`site.css:176`) styles the site nav, five links on every page |
| Glass panels | yes | `--surface: rgba(10, 12, 24, 0.84)` plus `backdrop-filter: blur(10px)` on `.hero`, `.content-section`, `.site-footer` (`site.css:135-138`) |
| Neon glow | yes | `.hero h1` text-shadow + `animation: glow` (`site.css:243-244`, keyframes at 612), blurred `body::before/::after` blobs with `mix-blend-mode: screen` and `pulse`, nav hover `0 0 18px` cyan, card hover outer glow |
| Purple gradients | yes | `--accent: #7c3aed` inside `linear-gradient(135deg, var(--accent), var(--accent-strong))` (`site.css:186`, `630`), 21 gradient declarations overall incl. the body's four radial washes |
| Small uppercase kicker above headings | yes | `.eyebrow` uppercase + `0.22em` tracking on every page above the `<h1>`; `.section-label` uppercase above the video-group `<h2>` (`site.css:221`, `355`) |
| Rounded corners everywhere | yes | `--radius-lg: 30px`, `--radius-md: 20px`, `--radius-sm: 14px` applied to hero, sections, cards, figures, images, nav |
| Cards inside cards | borderline | `.content-figure` is a bordered, padded, shadowed box inside `.content-section` on `/portfolio/` |
| Emoji as icons, arrow on every link, three cards with icons on top | no | markup uses text CTAs; the only emoji are inside YouTube titles, which is content |

The neon mood is deliberate brand, not an accident. This pass removes it because the skill bans glow and
gradients; the alternative, if you want to keep some of it, is a single accent border or a flat accent colour
with no glow, which I would note in the CSS as an intentional exception.

- [x] W1: flatten the surfaces — `--surface` becomes an opaque colour, `backdrop-filter` is removed everywhere, and sections carry a 1px border instead of a translucent blur.
- [x] W2: remove the glow — delete `@keyframes glow`, `pulse`, and `drift`, the `text-shadow` on headings, the `body::before/::after` blobs, and every outer-glow `box-shadow`; hover and focus states change border or background only.
- [x] W3: remove the gradients — replace all 21 `linear-gradient`/`radial-gradient` backgrounds with solid colours, including the body, `.content-section`, `.site-footer`, nav hover, and the current-page nav state; drop `--accent: #7c3aed` so nothing purple remains.
- [x] W4: retire the pills — nav links become rectangles with a bottom border for the current page, keeping a 44px minimum height on mobile.
- [x] W5: drop the uppercase kickers — remove the `.eyebrow` styling from the hero and page headers (keep the copy as a normal lead sentence where it carries meaning), and render the video-group count as ordinary text next to the heading.
- [x] W6: one radius, not a ladder — a single small radius for cards and the player, square images and figures; delete `--radius-lg`/`--radius-md`/`--radius-sm`.
- [x] W7: un-nest the framed figure on `/portfolio/` — image plus caption, no inner panel, so nothing is a card inside a card.
- [A] W8: verify and review — automated part done: `.venv/bin/python -m pytest -q` reports 40 passed, the export rebuilt, and a class audit shows every class in `build/` is styled and no banned declaration survives. Browser screenshots are not possible on this machine (no headless browser), so the visual check is the user's review on `feat/de-ai-ui`; still open until that happens.
- [x] W9: write the rule into `AGENTS.md` conventions — flat opaque surfaces, 1px borders, no glow/gradient/glass/pill/kicker — so the next edit does not bring it back.

## T16 - OpenGraph and structured data audit

Goal: a shared link renders a proper card — correct title, a real description, and a 1.91:1 image — and the
JSON-LD describes the page rather than one generic Person.

Audit run 2026-12-07 against the live site. Two things to know before reading it: `og:image` is emitted on
several lines, so a single-line regex reports it missing when it is there (my first pass did exactly that);
and the export builds absolute URLs from `--site-url`, so local renders show `http://localhost`.

| Property | `/` | `/biography/` | `/portfolio/` | `/videos/` | watch page | `/contact/` |
| --- | --- | --- | --- | --- | --- | --- |
| `<title>` | 47 ch | 24 ch | 24 ch | 21 ch | unique | 22 ch |
| `meta description` | 117 ch | 140 ch | 131 ch | 99 ch | video copy | 86 ch |
| `og:title` / `og:description` | yes | yes | yes | yes | yes | yes |
| `og:url` + canonical | yes | yes | yes | yes | yes | yes |
| `og:type` | `website` | `website` | `website` | `website` | `video.other` | `website` |
| `og:image` | 1254×1254 | same | same | same | 1280×720 thumb | same |
| `og:image:width/height/alt` | no | no | no | no | no | no |
| `og:locale` | no | no | no | no | no | no |
| `twitter:card` | `summary_large_image` | yes | yes | yes | yes | yes |
| `twitter:image` / `:alt` | yes / no | yes / no | yes / no | yes / no | yes / no | yes / no |
| JSON-LD | `Person` | `Person` | `Person` | `Person` | `Person` + `VideoObject` | `Person` |

Gaps that matter, in order of how a share looks:

1. **Image shape.** Every page except watch pages shares one square 1254×1254 photo. Card renderers crop to 1.91:1, so the subject gets cut somewhere unpredictable. 1200×630 is the size to ship.
2. **No declared image dimensions or alt.** Without `og:image:width/height` a slow fetcher may render an empty card; without `og:image:alt` the card has no description for screen readers.
3. **No `og:locale`**, no `twitter:image:alt`.
4. **The graph is one `Person` per page**, built from the sitewide `common` values, with no `@id`, no `WebSite`, no `WebPage`/`ProfilePage` node and no `isPartOf`. Nothing is *wrong*, but a page is not described as a page.
5. **The video index has no video-flavoured card** — it shares the site photo even though the stage art exists.
6. **No `twitter:site`/`twitter:creator`** because no handle is known; leave absent rather than invent one.

- [x] W1: build 1200×630 social cards from existing art with ImageMagick, committed under `app/static/images/social/` — one generic card plus one per page (`biography`, `portfolio`, `videos`, `contact`), and a crop of the video thumbnail for watch pages. Proof: `identify` reports 1200×630 for every file and `du -sh` stays under 1 MB.
- [x] W2: carry the card path, width, height, and alt text through `_page_meta()` and `siteMeta.json` (`common` plus `pages.<slug>`), so the template never guesses.
- [x] W3: complete the head — `og:image:width`, `og:image:height`, `og:image:alt`, `og:image:secure_url`, `og:locale`, `twitter:image:alt`; keep `og:type`, `og:url`, canonical, and `twitter:card` as they are.
- [x] W4: decide the graph shape and record the decision: `@graph` with `Person` (`@id` `#person`), `WebSite` (`#website`), and a per-page `WebPage`/`ProfilePage` node with `isPartOf`, `about`, `primaryImageOfPage`; keep `VideoObject` on watch pages with `isPartOf` pointing at the page. Recommended: yes, and no `SearchAction`, because the site has no search.
- [x] W5: metadata test — for every route in `PAGES`, assert the required OpenGraph and Twitter properties exist, that URLs are absolute, that `<title>` and description are non-empty and under 60/160 characters, and that each declared image file exists with the declared dimensions.
- [ ] W6: validation runbook in `docs/` — waits for the deploy, since the debuggers cannot see a branch. Blocked by the merge; unblocks after `main` publishes. — after the deploy, run the live URLs through the Facebook Sharing Debugger, LinkedIn Post Inspector, and the Twitter/X card validator, and record what each reported in `DONE.md`. These tools cannot see a branch, so this step waits for the merge.
- [x] W7: document the rules in `AGENTS.md` — 1200×630, absolute URLs, dimensions declared, no invented Twitter handle — and the trap that multi-line meta tags break naive grep.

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

- [C] W1: decide what the sitemap should contain — pages only, pages plus a curated asset list, or the current every-public-file behaviour. Recommended: pages only, because a sitemap exists to get URLs indexed, and a crawlable JPEG adds nothing.
- [ ] W2: implement the decision in `sitemap_urls()`/`static_files()` — `grep -c '<loc>' build/sitemap.xml` matches the page count (60 today) and every listed URL returns 200.
- [ ] W3: update the `sitemap.xml` rows in `AGENTS.md` and `docs/deployment.md` — the documented count and the file agree.
