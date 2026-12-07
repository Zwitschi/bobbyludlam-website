# TODO

Current focus: `T12/W8` — the flat restyle plus the `T14` revision are on `feat/de-ai-ui`, waiting for a browser
review. `T11` and `T13` stay open behind it.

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

## T14 - revise the visual direction

Goal: the flat pass was too plain. Keep it readable, but give the site a palette, generated texture, light
radii, and a hero that does not crush its own text.

Two of the `de-ai-ui` bans are deliberately overridden here at the user's request: gradients are used again
(body wash, page-header band, footer), and radii are light rather than square. Neon glow, glass, pills, and
kickers stay gone.

- [x] W1: light radii — `--radius: 10px` for panels, cards and the player, `--radius-sm: 6px` for nav links and images; no 30/20/14 ladder.
- [x] W2: a palette instead of one accent — slate panels, warm amber accent (`#e6b880`), muted teal for secondary text, all checked against the background images for contrast.
- [x] W3: generated backgrounds — ComfyUI (`Krea 2 Turbo`, 1920×1080, 8 steps) produced the backstage brick wall and the night venue; committed as `backstage-wall.webp` (95 KB) and `venue-night.webp` (143 KB) under `app/static/images/backgrounds/`.
- [x] W4: gradients allowed, glow still banned — the body uses a dark overlay over the brick; `.page-hero` uses a left-to-right wash over the venue photo; the footer has a subtle vertical gradient. No `text-shadow`, no `@keyframes`, no `box-shadow`.
- [x] W5: hero layout rebuilt with flex — `.hero-text` (`flex: 1 1 22rem; min-width: 0`) and `.hero-image` (`flex: 0 0 auto; width: clamp(7.5rem, 15vw, 12rem)`) are siblings, so the portrait shrinks instead of squeezing the copy; `.page-hero` is a single-column grid.
- [x] W6: documentation — `AGENTS.md` records the radii tokens, the gradient allowance, the glow ban, and how the backgrounds were generated.
- [x] W8: let the artwork through — the body wash dropped from 0.82-0.94 to 0.42-0.78, page bands run 0.88 on the title edge to 0.22 on the open side, and the panels became `rgba(18, 23, 28, 0.76)` / `rgba(23, 29, 36, 0.9)` with no blur.
- [x] W7: themed backgrounds — the first pair was replaced by four Grand Theft Auto-style illustrations on the requested themes: California (palm boulevard, `/portfolio/`), Texas (Austin honky-tonk and skyline, `/biography/`), stand-up comedy (empty stage, body background and `/videos/`), psychedelic (swirling desert, `/contact/`). Bands are cropped to avoid the model's generated signage and selected per page through `body[data-page]`; `grep -o 'data-page="[^"]*"' build/*/index.html` confirms the mapping.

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
