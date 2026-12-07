# TODO

Current focus: `T15/W5` — brand icons are built on `feat/brand-icons` and waiting for review. `T11` and `T13`
stay open behind it.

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

## T15 - brand icons for outbound links

Goal: Instagram and YouTube links carry their mark, inline and paired with text, without turning the site into
an icon set.

Icons come from [Simple Icons](https://github.com/simple-icons/simple-icons) (CC0; the marks are the owners'
trademarks). Path data is committed in `app/icons.py` rather than fetched at build time, so a deploy never
depends on GitHub and the shapes cannot drift under us.

- [x] W1: `app/icons.py` — Instagram and YouTube path data, a host→icon map (`instagram.com`, `youtube.com`, `youtu.be`) and `icon_svg(url)` returning `aria-hidden` inline SVG or empty markup.
- [x] W2: header social links and footer links — the Instagram mark shows in both places; `bobbyludlam.com` and external project links get no glyph.
- [x] W3: channel links — each `/videos/` channel heading and the creator credit on a watch page carries the YouTube mark.
- [x] W4: tests — `test_brand_icons_sit_on_brand_links_only` counts the Instagram glyphs and checks the site's own domain gets none; `test_youtube_icon_on_channel_links` ties one glyph to each channel heading. 42 tests green.
- [x] W6: Instagram moved out of the landing hero and into the site navigation as the last item, after Contact, icon only with `aria-label` and `title`; the old `.social-nav` markup and rules are gone.
- [x] W7: the Contact page's Instagram link now shows the mark — brand links inside JSON content are decorated in `_content_segment_markdown`, so any Instagram or YouTube link in copy carries its glyph without hand-written markup.
- [x] W8: footer alignment fixed — the links row is a wrapping flexbox (`.footer-row`) with the separators as elements, so the icon and the label share one baseline instead of drifting against the pipe characters.
- [x] W9: icons were invisible — the `.icon` rule (`width/height: 1em`, `fill: currentColor`) had been deleted along with the old `.social-nav` block, so every SVG fell back to its default solid black at default size. Restored next to the link-alignment rules, and `test_icon_style_is_defined_in_the_stylesheet` now fails if the class loses its paint or size.
- [C] W5: review and merge — the icons are on `feat/brand-icons`; question: do the placements read right now that Instagram sits in the nav and on the contact page? Recommended: merge, then treat any further icon as a new request.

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
