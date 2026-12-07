# DONE

## 2026-12-07 - Bing verification, pages-only sitemap, admin CSS

Merged `chore/t17-t11-t13` (`501ab51..23fc714`) plus a restore commit (`21823ed`) and deployed. 54 tests green.

### T17 - Bing verification

- [x] The `<meta name="msvalidate.01" content="7141B043C1C90CDF97C9FF69F0080B25" />` tag sits in `_base.html`
      after the viewport tag, so it ships on every page. `test_bing_site_verification_tag_is_on_every_page`
      asserts it on five routes; the live homepage serves it verbatim.

### T11 - pages-only sitemap

- [x] `sitemap.xml` lists pages and video pages only: 117 → 59 `<loc>`, zero `/static/` paths.
      `static_files()`, `get_static_file_url()`, `_is_sitemap_public()` and the `SITEMAP_EXCLUDED_*` constants
      were removed with it, and `test_sitemap_lists_pages_only` replaces the old admin-exclusion test.

### T13 - admin stylesheet on the flat rules

- [x] Five gradients, three shadows and the `pulse-save` keyframe are gone; the selected nav item uses a 3px
      left border and the unsaved save button a static amber outline. Twenty-one mixed radii became
      `var(--radius-sm)`.
- [x] Five tokens that stopped existing in the public restyle — `--surface`, `--surface-strong`,
      `--radius-md`, `--accent-warm`, `--accent-lime` — were mapped to their replacements. Every declaration
      using them had been falling back to nothing, which is why parts of the editor looked unstyled.
      `test_admin_stylesheet_is_flat_and_uses_site_tokens` fails on a banned declaration or an undefined token.

Live checks: the homepage carries the Bing tag, `sitemap.xml` returns 59 entries with no `/static/`,
`admin.css` serves 15 KB with no gradient, shadow, keyframe, or pill, and the public pages return 200.

### Restored artifact

- [x] `app/static/BingSiteAuth.xml` had been swept into a `git add -A` commit and then dropped; it is back as
      `21823ed`. Note that it lives under `app/static/`, so it exports to `/static/BingSiteAuth.xml` rather
      than the site root that Bing's XML method expects — the meta tag is the verification path in use.

## 2026-12-07 - OpenGraph cards and a page-level graph

Merged `feat/opengraph` (`7bb8a52..9e44599`) plus a follow-up fix (`71d2249`) and deployed. 52 tests green.

### T16 - OpenGraph and structured data audit

- [x] W1: five 1200×630 JPEG cards in `app/static/images/social/` (756 KB total), each cut from its page's
      background art; `default.jpg` blends a duotone portrait into the stage illustration with a feathered
      mask. Watch pages keep their 1280×720 thumbnail.
- [x] W2: `_page_meta()` resolves `image`, `image_width`, `image_height`, and `image_alt` from `siteMeta.json`
      (`common` values plus `pages.<slug>` overrides); `_video_meta()` declares 1280×720 for thumbnails and
      clips titles to 60 characters and descriptions to 160 at word boundaries (the longest YouTube title is
      100 characters, 115 with the site suffix).
- [x] W3: every page emits `og:title`, `og:description`, `og:type`, `og:site_name`, `og:locale`, `og:url`,
      `og:image`, `og:image:secure_url`, `og:image:type`, `og:image:width`, `og:image:height`,
      `og:image:alt`, `twitter:card/title/description/image/image:alt`, and `canonical`.
- [x] W4: the graph is one `@graph` from `app/seo.py` — `Person` (`#person`), `WebSite` (`#website`), and a
      per-page `WebPage` with `isPartOf`, `about`, `primaryImageOfPage`, and `inLanguage`. No `SearchAction`,
      because the site has no search. Watch pages add `VideoObject` (`#video`) with `isPartOf` pointing at the
      page node; every node in every graph carries an `@id`.
- [x] W5: `test_every_page_ships_a_complete_social_card` runs over all six routes — required properties,
      absolute URLs, canonical equal to `og:url`, title ≤ 60, description 50–160, and each declared image
      present on disk at exactly the declared size, read from the JPEG header. `test_video_page_metadata_fits_a_card`
      covers all 54 videos.
- [x] W7: `AGENTS.md` records the 1200×630 rule, the graph shape, the "no invented Twitter handle" rule, and
      the trap that multi-line meta tags defeat a single-line grep. `README.md` gained a "Metadata and
      sharing" section.

Crawler-side verification after the deploy: fetched with `facebookexternalhit/1.1`, all six routes returned 200
with the expected card (1200×630, or 1280×720 on the watch page), the images served as `image/jpeg` at 77–171 KB,
`og:url` equal to the canonical, and the live `@graph` reproducing the node ids above.

Remaining: `T16/W6` (the browser-only debugger pass) is in the `TODO.md` register.

## 2026-12-07 - Brand icons

Merged `feat/brand-icons` (`d184e3e..8f702a7`) and deployed. 45 tests green.

### T15 - brand icons for outbound links

- [x] W1: `app/icons.py` holds the Simple Icons path data (CC0) for Instagram and YouTube, a host map
      (`instagram.com`, `youtube.com`, `youtu.be`), and `icon_svg(url)` returning `aria-hidden` inline SVG or
      empty markup. Committed rather than fetched at build time.
- [x] W2/W3: the marks appear in the header social row, the footer, the `/videos/` channel headings, and the
      watch-page creator credit.
- [x] W6: Instagram moved out of the landing hero into the site navigation as the last item, after Contact,
      icon only — `aria-label` and `title` carry the name, and a social link without a known mark still falls
      back to a text label in the nav.
- [x] W7: brand links inside JSON content are decorated in `_content_segment_markdown`, so the contact page's
      Instagram link shows its mark without hand-written markup anywhere.
- [x] W8: the footer links row is a wrapping flexbox with the separators as elements, so the icon and its label
      share one baseline.
- [x] W9: the `.icon` rule had been deleted along with the old `.social-nav` block, leaving every SVG at its
      default size in solid black. Restored with `width/height: 1em` and `fill: currentColor`, and
      `test_icon_style_is_defined_in_the_stylesheet` now fails if the class loses its paint or size.
- [x] W4: `test_brand_icons_sit_on_brand_links_only`, `test_youtube_icon_on_channel_links`,
      `test_instagram_rides_in_the_nav_after_contact`, and `test_contact_page_shows_the_instagram_mark` cover the
      placements; 45 tests green.

Live checks after the deploy: all six pages 200; the landing carries two icons (nav + footer), the contact page
three (nav, inline link, footer), `/videos/` four channel marks, the footer is a flex row, `site.css` serves
`.icon { width: 1em; height: 1em; fill: currentColor }`, and the four background WebPs still return 200.

## 2026-12-07 - Visual direction: flat base, generated artwork, translucent panels

Merged `feat/de-ai-ui` into `main` (`10b3203..3d5d983`) and deployed. 40 tests green throughout.

### T12 - remove the AI-default visual patterns

- [x] W1-W7: glass, neon glow, purple and radial gradients, pill navigation, uppercase kickers and the
      30/20/14 radius ladder were removed; the portfolio figure was un-nested.
- [x] W8: reviewed in the browser across three rounds and approved with `merge`. No headless browser exists on
      this machine, so the visual check was the user's; the automated part was tests, the rebuilt export, and a
      class audit showing every class in `build/` is styled.
- [x] W9: `AGENTS.md` carries the visual rule.

### T14 - revise the visual direction

- [x] W1: light radii — `--radius: 10px` for panels and the player, `--radius-sm: 6px` for nav links and images.
- [x] W2: palette — slate panels, warm amber accent `#e6b880`, muted teal `#86bcc7`.
- [x] W3/W7: four ComfyUI backgrounds in the Grand Theft Auto loading-screen idiom, themed as requested —
      stand-up stage (body and `/videos/`), Texas honky-tonk skyline (`/biography/`), California palm boulevard
      (`/portfolio/`), psychedelic desert (`/contact/`). Bands are cropped to drop generated signage and
      selected through `body[data-page]`.
- [x] W4: gradients allowed for washes and bands; glow still banned.
- [x] W5: hero rebuilt with flex — `.hero-text` (`flex: 1 1 22rem; min-width: 0`) beside `.hero-image`
      (`flex: 0 0 auto; width: clamp(7.5rem, 15vw, 12rem)`), so the portrait shrinks instead of squeezing copy.
- [x] W8: artwork less dimmed — body wash `0.42 → 0.78`, bands `0.88 → 0.22` across the width, panels
      `rgba(18, 23, 28, 0.76)` with `rgba(23, 29, 36, 0.9)` on hover and `0.84` on the busy contact page, all
      without `backdrop-filter`.
- [x] W6: `AGENTS.md` records the radii tokens, gradient allowance, translucency rule, the glow ban, and the
      background theme table.

Live checks after the deploy: `/`, `/biography/`, `/portfolio/`, `/videos/`,
`/videos/he-forgot-he-got-shot/`, and `/contact/` all 200; the four background WebPs 200 (70-246 KB);
`site.css` serves `--panel: rgba(18, 23, 28, 0.76)`, the lighter body wash, and the contact-page raise; no
`backdrop-filter`, `text-shadow`, `box-shadow`, `@keyframes`, or `999px` declaration is live.

## 2026-12-07 - Multi-page site live, video pages live

Merged `feat/multi-page-split` into `main` as a fast-forward (`60419c0..1d80794`) and deployed through Netlify.
Verified against both hosts, 2026-12-07.

### T10 - local review of the multi-page branch

- [x] W1: the branch served every page — six routes answered 200 on loopback, and the export wrote 59 HTML
      files.
- [x] W2: reviewed in the browser over three rounds (`W5`-`W9`) — approved by the user with `merge`, after the
      Rich Results Test validation recorded under `T9/W8`.
- [x] W3: findings became their own items and were fixed one at a time: hero image (`W5`, `W9`), the full video
      inventory (`W6`), retained channel links (`W7`), channel ordering (`W8`).
- [x] W4: merge approved and executed — `git merge --ff-only feat/multi-page-split` then
      `git push bobbyludlam-website main`, and the Netlify build published within one poll (~20 s).

Live checks after the deploy:

| Check | Result |
| --- | --- |
| `/`, `/biography/`, `/portfolio/`, `/videos/`, `/contact/` | 200 on `bobbyludlam.com` |
| `/videos/he-forgot-he-got-shot/` | 200; `og:type=video.other`, canonical on the watch URL, `VideoObject` with `uploadDate` `2026-06-12T08:31:33-07:00` |
| Landing cards | four links: `biography/`, `portfolio/`, `videos/`, `contact/`; hero uses `hero-portrait.jpg` |
| `/videos/` | 54 unique watch-page links; channel order ShobbyComedy → BobbyLudlam-ql9ed → blu301 → bobbyludlam2475 |
| Assets | `hero-portrait.jpg`, `he-forgot-he-got-shot.jpg`, a sample inventory thumbnail, `site.css` — all 200 |
| `bobbyludlam.netlify.app/videos/` | 200, same deploy without the proxy |
| `sitemap.xml` | 117 `<loc>`: 60 pages plus 57 static files — the static-file count is logged as `T11` |

### T9/W8 - Google Rich Results validation

Already recorded above: the watch page passed Google's Rich Results Test (user, 2026-12-07).

## 2026-12-07 - Review round 1: hero portrait, all videos, channel links

Branch `feat/multi-page-split`. 39 tests green; the export writes 59 HTML pages from 54 video records.

### T9/W8 - Google Rich Results validation

- [x] W8: the watch page was validated in Google's Rich Results Test and reported clean by the user on
      2026-12-07; the automated test still guards the required `VideoObject` properties, so a regression fails
      the suite before it reaches the tool.

### T10 - local review, round 1

- [x] W5: the portrait moved from the biography page to the landing hero — `siteContent.json` `hero` gained
      `image` and `image_alt`, the biography's image-only section was removed, and
      `test_landing_hero_shows_the_portrait` asserts the image on `/` and its absence on `/biography/`.
- [x] W6: every inventoried video is on the video page — 53 records from
      `research/content/youtube_video_inventory.csv` plus the featured Kill Tony clip, each with real
      `upload_date` and `duration` read from the video, a committed 1280×720 thumbnail, and its own watch
      page. `/videos/` shows the featured clip as a card and the rest grouped by channel.
      `test_videos_index_lists_every_video` counts one link per record.
- [x] W7: the four comedy channel links on `/portfolio/` were left intact —
      `curl /portfolio/ | grep -c 'youtube.com/@<channel>'` returns 1 for each of `@ShobbyComedy`,
      `@BobbyLudlam-ql9ed`, `@bobbyludlam2475`, and `@blu301`.

### T10 - local review, round 2

- [x] W8: the channel groups sort by their newest video — ShobbyComedy (20 September 2024),
      BobbyLudlam-ql9ed (9 September 2023), blu301 (20 February 2023), bobbyludlam2475 (20 February 2021);
      `test_video_groups_put_the_newest_channel_first` asserts the descending order.
- [x] W9: the hero shows a face-and-mohawk crop at a readable size — `hero-portrait.jpg` is a 320×400 crop at
      +600+330 of the source photo, scaled 3×, and `.hero-image` grew from 30rem to 32rem. The full photo
      stays committed for the social-share metadata.

Data notes worth keeping: 17 of the 54 thumbnails came from YouTube's 4:3 `sddefault`/`hqdefault` variants and
were cropped and extended to 1280×720 with ImageMagick, because Google's guidance is 16:9 and at least
1200 px wide. Titles come from YouTube's oEmbed endpoint, not from the inventory labels.

## 2026-12-07 - Multi-page split and the video watch page

`feat/multi-page-split`, commit `5c51d09`. 36 tests green, export writes six pages.

### T8 - split the single page into pages

- [x] W1: directory URLs chosen (recommended option accepted) — pages live at `/biography/` and are written
      to `biography/index.html`.
- [x] W2: `PAGES` in `app/pages.py` is the only page registry — routes, `nav_links()`, `landing_cards()`,
      `sitemap_urls()`, and `exportable_pages()` all read it; `grep -rn "Page(slug=" app/pages.py` lists the
      four content pages.
- [x] W3: `/biography/`, `/portfolio/`, `/contact/` render through one `page.html`; `/` keeps `index.html` —
      the route test walks all five URLs and gets 200 with distinct titles.
- [x] W4: reserved and duplicate slugs fail at import — `test_page_registry_rejects_reserved_and_duplicate_slugs`
      raises `RuntimeError` for both cases.
- [x] W5: the landing page renders hero, social links, and four cards
      (`biography/`, `portfolio/`, `videos/`, `contact/`) and no section bodies —
      `test_homepage_renders_landing_page`.
- [x] W6: the exporter derives the asset prefix from each page's depth — `build/portfolio/index.html` links
      `../static/css/site.css` and the watch page links `../../static/...`; both asserted in the export test.
- [x] W7: `summary` added to every page in `siteContent.json` and read by the landing cards — the landing
      page shows four summaries without duplicating copy in a template.
- [x] W8: per-page metadata in `siteMeta.json` under `pages.<slug>` with a `common` fallback, plus per-page
      `canonical` and `og:url` — `test_pages_have_unique_titles_and_canonical_urls` checks one distinct title
      and one correct canonical per page.
- [x] W9: `sitemap.xml` lists every page — `grep -c '<loc>' build/sitemap.xml` returns 10 (six pages, four
      public assets).
- [x] W10: internal links are relative everywhere — `grep -o 'href="/[^"]*' build/index.html build/*/index.html`
      returns nothing; nav on the watch page resolves `../../portfolio/`.
- [x] W11: tests cover routes, titles, canonicals, relative nav, the registry guard, and the depth-aware
      export — `.venv/bin/python -m pytest -q` reports 36 passed.
- [x] W12: `README.md`, `AGENTS.md`, and `docs/deployment.md` describe the page registry, the published tree,
      and the new page recipe.

### T9 - the video page meets Google's video guidelines

- [x] W1: `app/content/videos.json` holds the record for `KZcnEGG-WDw` with slug, YouTube id, title,
      description, `upload_date` (`2026-06-12T08:31:33-07:00`), `duration` (`PT1M11S`), thumbnail, creator,
      and notes. Values were read from the video, not invented.
- [x] W2: watch page per video plus a `/videos/` index (recommended option accepted) — `videos/index.html`
      carries no `VideoObject`, so it stays a category page by Google's definition.
- [x] W3: thumbnail committed at `app/static/images/videos/he-forgot-he-got-shot.jpg`, 1280×720, 79 KB,
      referenced by absolute URL in the structured data (`test_video_thumbnail_is_committed`).
- [x] W4: `VideoObject` emitted on the watch page with `name`, `thumbnailUrl`, `uploadDate`, `description`,
      `duration`, `embedUrl`, `creator`, `url` —
      `test_video_watch_page_has_videoobject_structured_data` parses the block, requires the three required
      properties, parses `uploadDate` with `datetime.fromisoformat`, and matches `duration` against `PT…`.
- [x] W5: the player is a plain server-rendered `<iframe>` with `title` and `allowfullscreen`, no fragment in
      `src`, and no autoplay — `test_video_watch_page_embeds_player_without_a_facade` asserts the iframe is in
      the raw HTML, which is what a click-to-load facade would break.
- [x] W6: the watch page shows the video title as its only `<h1>`, the description, the upload date, the
      runtime, and caption notes above the fold — no tabs, no accordions; the player is the first block.
- [x] W7: unique title, description, canonical, and `og:type=video.other` on the watch page, plus a
      `/videos/` entry in `siteMeta.json` so the index has its own metadata.
- [x] W9: `AGENTS.md` records the rules as traps: server-rendered embed only, stable thumbnail URLs, one
      watch page per video, ISO 8601 values from the real video.

`T9/W8` (Rich Results Test confirmation) needs a browser and is registered as blocked in `TODO.md`.

## 2026-12-07 - Sitemap excludes the admin surface

### T7 - keep admin assets out of the sitemap

- [x] W1: `static_files()` filters `css/admin.css` and `js/admin/*` through `SITEMAP_EXCLUDED_FILES` and
      `SITEMAP_EXCLUDED_PREFIXES` — `.venv/bin/python build_static_site.py` writes a sitemap with 4 `<loc>`
      entries, down from 9.
- [x] W2: `test_sitemap_excludes_admin_assets` added — `.venv/bin/python -m pytest -q` reports 26 passed;
      clearing both constants in a scratch run restores 5 admin entries, so the assertion fails against the
      pre-change behaviour.
- [x] W3: deployed — `curl -s https://bobbyludlam.com/sitemap.xml | grep -c '<loc>'` returns 4, listing `/`,
      `/static/css/site.css`, and the two images, and each of those URLs returns 200. The admin CSS and
      scripts are still served for the local admin pages, they are just no longer advertised.

## 2026-12-07 - First file-driven deploy

Pushed `main` (`190618c..a5b908d`) and confirmed the pipeline that `netlify.toml` describes. The published
tree switched to the exporter's `build/` output within about 30 seconds of the push, which is only possible
if the file's `publish = "build"` won: the repository no longer contains a `docs/` tree to publish.

### T6 - confirm the file-driven deploy

- [x] W1: the build ran the new configuration — the live tree changed to the new export: `sitemap.xml`
      dropped from 11 to 9 `<loc>` entries, `static/js/admin.js` and `static/js/gallery.js` now return 404
      while `static/js/admin/gallery.js` returns 200. The build log was read afterwards (`T6/W3`).
- [x] W2: both hosts serve the deploy — `curl -sI https://bobbyludlam.com/static/css/site.css` returns
      `200 text/css` behind Cloudflare (`cf-ray`), `https://bobbyludlam.netlify.app/static/css/site.css`
      returns `200`, the homepage carries exactly one `static/css/site.css` reference, `robots.txt` reads
      `User-agent: *` / `Allow: /`, and the live page still renders `#biography`, `#portfolio`, `#contact`,
      the hero `<h1>`, and the `youtube.com/embed/KZcnEGG-WDw` iframe.
- [x] W3: the dashboard now reads the `netlify.toml` values and the build log proves each one:
      `Custom publish path detected. Proceeding with the specified path: 'build'`,
      `Custom build command detected. Proceeding with the specified command: 'python -m pip install -r requirements.txt && python -m pytest -q && python build_static_site.py'`,
      `❯ Config file /opt/build/repo/netlify.toml`, `build.command from netlify.toml`,
      `Python version set to 3.13` (`mise python@3.13.18`), `26 passed in 0.29s`,
      `Starting to deploy site from 'build'`, `Secrets scanning complete. 45 file(s) scanned. No secrets detected`,
      `Netlify Build completed in 2s`, `Site is live`.
- [x] W4: the publish folder was reset in the Netlify project settings — the next build detects `build`,
      uploads `0 new file(s)` because the published tree was already current, and the site stays live.

The raw log was pasted into `TODO.md` for the check and removed again once these items were closed; the
lines above are the evidence worth keeping.

## 2026-12-07 - Deployment configuration and repository conventions

The pipeline moved from "settings live in the Netlify dashboard" to "settings live in the repository",
the environment contract was corrected, dead files were removed, and `AGENTS.md` was written.

### T1 - the test suite runs from a fresh clone

- [x] W1: venv created and `requirements.txt` installed — `.venv/bin/python -m pytest -q` reports
      `25 passed in 0.18s` with Flask 3.1.3, Markdown 3.11.4, pytest 9.0.3.
- [x] W2: `README.md` carries the interpreter path and install command — it names `.venv/bin/python`,
      the Windows equivalent, and the `No module named 'markdown'` failure the system interpreter hits.
- [x] W3: decided to gate the deploy on tests (recommended option accepted) — `netlify.toml` runs
      `python -m pytest -q` before the export; the suite takes 0.13–0.18 s locally.

### T2 - Netlify build settings live in the repository

- [x] W1: decided to move the publish directory to `build` (recommended option accepted) — `docs/` is
      gitignored no longer and holds prose again.
- [x] W2: `netlify.toml` added with the install, test, and export command, `publish = "build"`, and
      `PYTHON_VERSION = "3.13"` — `cat netlify.toml` shows all three; the build-log confirmation is `T6/W1`
      because it needs a push.
- [x] W3: script default and `.gitignore` aligned — a bare `.venv/bin/python build_static_site.py` wrote
      `build/index.html`, `build/robots.txt`, `build/sitemap.xml`, `build/.nojekyll`, and `build/static/`,
      and `git status` no longer mentions `docs/`.
- [x] W4: `docs/deployment.md` added — `git status --short docs/` reports `?? docs/`, so the guide is
      tracked and survives an export.
- [x] W5: the Netlify settings table in `README.md` matches `netlify.toml` — same command, same `build`
      publish directory, same `PYTHON_VERSION`.

### T3 - the environment contract matches the code

- [x] W1: decided against `python-dotenv` (recommended option accepted) — `.env.example` now states that
      nothing loads `.env`, and `create_app()` still reads the process environment only.
- [x] W2: `ADMIN_USERNAME` and `ADMIN_PASSWORD` documented — `.env.example` names both with the
      loopback-only warning.
- [x] W3: the `SECRET_KEY` comment corrected — it no longer points at a `config.py` this repository does
      not have, and says no code path reads the value.
- [x] W4: `NETLIFY_SITE_ID` and the Cloudflare pair are labelled as manual-deploy and domain-work values —
      the header states that the Netlify build needs no secrets.

### T4 - remove the unreferenced admin scripts

- [x] W1: `app/static/js/admin.js` and `app/static/js/gallery.js` deleted — `grep -rn "js/admin.js\|js/gallery.js" app/templates` returns nothing, and `.venv/bin/python -m pytest -q` still reports 25 passed.
- [x] W2: admin pages still load their modules — a test-client request returned 200 for `/admin/content`,
      `/admin/gallery`, and `/admin/meta` with `common.js` plus `content.js`, `gallery.js`, and `meta.js`
      respectively.

### T5 - retire the unused markdown content sources

- [x] W1: confirmed the three markdown files were unreferenced —
      `grep -rn "biography.md\|portfolio.md\|contact.md" --include=*.py --include=*.html --include=*.json .`
      returns nothing outside `research/`.
- [x] W2: moved to `research/content/` — `app/content/` now holds only `siteContent.json`,
      `siteMeta.json`, and `gallery.json`, and the export still renders the biography, portfolio, and
      contact sections from JSON.

### Conventions captured

- [x] `AGENTS.md` written: local-only Flask, the export as the only production code path, the tracker
      rules, commands, repository map, deployment, verification, traps, and prohibitions.

## 2026-12-07 - Admin metadata consolidation and layout

Moved out of `TODO.md` when the tracker adopted the `AGENTS.md` convention. The work below is done and was
verified by `python -m pytest -q` at the time; the suite currently cannot collect on the bare interpreter
(`TODO.md` `T1`).

### Combine common metadata fields

- [x] `admin_meta` gained a common panel for title, description, and image URL, reused by the Open Graph,
      Twitter, and JSON-LD sections.
- [x] `app/utils.py` loads and saves the common fields in `siteMeta.json` and drops the superseded
      per-section copies on read.
- [x] `_base.html` builds `og:*`, `twitter:*`, and the JSON-LD `Person` block from the common values.
- [x] Orphaned code and CSS for the old per-section fields were removed.

### admin.css tweaks

- [x] The `admin_meta` panels sit in a flex grid: common half width, meta and the three metadata sections
      quarter width, with a media query that stacks them on narrow screens.

### Social media links in the header

- [x] Header links come from `common.social_links`, styled and marked up as a labelled `<nav>`.

### Structured data JSON-LD

- [x] JSON-LD is emitted in `<head>` from the common fields, including `sameAs` from `common.social_links`.

### General cleanup

- [x] Remaining references to the old metadata fields, unused CSS classes, and mobile layout issues were
      cleared, and the README was updated to describe the new metadata handling.

## Flask scaffold

- [x] Create a Flask scaffold for the project.
- [x] Set up index route, a basic HTML template, and static files.
- [x] Create a gitignore file to exclude unnecessary files from version control.
- [x] Create a `tests` directory for future unit tests.
- [x] Set up a virtual environment and install necessary dependencies (e.g., Flask, pytest).
- [x] Extend README.md with current project status and instructions for running the Flask app.
- [x] Commit the initial scaffold to the repository with a clear commit message.
- [x] Push the changes to the remote repository on GitHub.

## Content Creation

- [x] Create a new branch for content creation (e.g., `content-creation`).
- [x] Develop content sections for Bobby Ludlam's website, including:
  - [x] A biography section with information about Bobby's background and achievements.
  - [x] A portfolio section showcasing Bobby's work, projects, or videos.
  - [x] A contact section with links to social media profiles or email to reach out to Bobby.
- [x] Research Bobby Ludlam in a new markdown document on root level (e.g., `bobby_research.md`) to gather accurate information for the biography section.
- [x] Create a content outline in a markdown document on root level (e.g., `content_outline.md`) to organize the structure of the website's content.
- [x] Read all files in `instructions/content/` to gather information and inspiration for writing the content sections.
- [x] Write the content for each section in separate markdown files (e.g., `biography.md`, `portfolio.md`, `contact.md`) to keep the content organized and easily manageable.
- [x] Wire the content from the markdown files into the single-page Flask template to display on the website.
- [x] Wire routes for each section if needed (e.g. `#biography`, `#portfolio`, `#contact`) to allow for easy navigation within the single-page layout.
- [x] Commit the content creation changes to the `content-creation` branch with clear commit messages.
- [x] Push the `content-creation` branch to the remote repository on GitHub.
- [x] Create a pull request to merge the `content-creation` branch into the main branch, and review the content for accuracy and completeness before merging.

## Application Testing

- [x] Set up unit tests for the Flask application to ensure that routes are working correctly and content is rendering as expected.
- [x] Use pytest to run the tests and ensure that all tests pass successfully.

## Content Completion

- [x] Finalize the content in the biography, portfolio, and contact sections based on the research and outlines created.
- [x] Ensure every text section is free of references to the content creation process and reads as polished, final copy.
- [x] Mark where image assets should be added in the content sections, and source appropriate images if needed.

## Markdown Content Rendering

- [x] Add conversion of markdown links to current application
- [x] Add support for image links in markdown content, with a placeholder image if the link is not valid or missing.
- [x] Add support for markdown comments (e.g., `<!-- comment -->`) to be ignored in the content rendering.

## CSS Styling

- [x] Create a color scheme and typography style for the website that fits Bobby's brand and comedy style.
- [x] Design a responsive layout for the single-page website that works well on both desktop and mobile devices.
- [x] Add styling for the biography, portfolio, and contact sections to make them visually appealing and easy to read.
- [x] Include hover effects and interactive elements where appropriate to enhance user engagement.

## Milkdrop JavaScript Integration

- [x] Research how to integrate Milkdrop visualizations in Javascript and determine the best way to include them in the Flask app HTML template.

## CSS Rework

- [x] Switch the site to a dark background with light text.
- [x] Rebuild the color palette around bold neon and electric highlight colors.
- [x] Add trippy visual treatment using layered gradients, glow, and motion.
- [x] Restyle the hero, cards, navigation, and footer to match the new visual direction.
- [x] Verify the layout remains readable and responsive on desktop and mobile.

## Image Assets

- [x] Ensure that images used in content markdown are sourced from /static/images/ and update the markdown links accordingly.

## Youtube Links

- [x] Create a list of all videos available on these youtube channels:
  - [x] <https://www.youtube.com/@ShobbyComedy> (latest, but inactive)
  - [x] <https://www.youtube.com/@BobbyLudlam-ql9ed> (inactive)
  - [x] <https://www.youtube.com/@bobbyludlam2475> (inactive)
  - [x] <https://www.youtube.com/@blu301> (inactive)
- [x] Save the list of video URLs and titles in a CSV spreadsheet for reference when selecting media to feature on the site.

## Static Site Generator

- [x] Create a Python script to generate a static version of the website from the Flask app to `build/` directory.
- [x] Ensure that the script correctly processes markdown content, images, and links, and outputs a fully functional static website.
- [x] Add instructions in the README for how to run the static site generator and deploy the static site if needed.
- [x] Update README with the current status of the repository.
- [x] Create a new branch for the static site generator work (e.g., `static-site-generator`) and commit the script and README updates to that branch with clear commit messages.
- [x] Push the `static-site-generator` branch to the remote repository on GitHub and create a pull request to merge it into the main branch after review.

## Deployment

- [x] Plan a deployment workflow for GitHub Actions to generate static content and deploy it to GitHub Pages.

## Dedicated Content Directory

- [x] Create a `app/content/` directory to store all markdown files related to the website's content.
- [x] Move the content markdown files (e.g., `biography.md`, `portfolio.md`, `contact.md`) into the new `app/content/` directory to keep the project organized and maintain a clear separation between application code and content.
- [x] Update the Flask app code to read the markdown files from the new `app/content/` directory when rendering the content sections on the website.
- [x] Update the static site export script to ensure that it correctly references the new location of the content markdown files when generating the static site.
- [x] Use the current branch for the content creation work to make these changes, and ensure that all updates are committed with clear messages indicating the restructuring of the content directory.
- [x] Test the Flask app locally to verify that the content is still rendering correctly from the new directory structure before pushing the changes to GitHub.
- [x] Push the changes to the remote repository on GitHub.
- [x] Review the changes to ensure that the Flask app and static site generation still function correctly with the new content directory structure.

## Video embed

- [x] Embed YouTube video with ID `lcNPESVxiHs` on the portfolio page under the comedy section, with a caption "Killing it @ the #comedyvault 🤣 Last comic of the night /#slaying."
- [x] Remove link to the video in the comedy section of the portfolio page after embedding it.

## Static test fix

- [x] Update static-site generator test to assert copied image that actually exists in app static assets.
- [x] Run static-site generator test and confirm pass.

## Mobile spacing and borders

- [x] Remove mobile borders/shadows on major containers.
- [x] Reduce mobile paddings and margins across sections/cards/navigation.
- [x] Ensure `.content-image` never overflows viewport and scales cleanly on small screens.
- [x] Verify responsive behavior by rebuilding static output.

## Profile image

- [x] Align profile image on wide screens next to the intro text, and make it larger
- [x] On mobile, keep the image above the intro text but make it larger and centered

## Content to javascript

- [x] Move all content markdown into a JavaScript file that exports the content as a structured object, and import that into the Flask app to render the content sections.

## Content to json

- [x] Create JSON content file from current structured site content.
- [x] Update Flask app loader to read only JSON content source.
- [x] Remove dependency on JS parsing/export pattern for content loading.
- [x] Run tests and static build to verify JSON-backed rendering.

## Admin page

- [x] Create a route for `/admin`
- [x] Complete template for admin page with form to edit content sections
- [x] Implement backend logic to update JSON content file based on form submissions
- [x] Add authentication to protect admin page
- [x] Test admin page functionality locally before deploying

## Templating

- [x] Use `_base.html` template for all pages, not just homepage
- [x] Refactor templates to extend `_base.html` and fill in content blocks accordingly
- [x] Test all pages to ensure they render correctly with the new templating structure

## Editor workflow implementation

- [x] Ensure raw JSON content is loaded into memory on admin page load.
- [x] Display sections list with add, drag‑reorder, rename, delete capabilities.
- [x] Load selected section's text, images, links into rich‑text editor.
- [x] Live preview updates as user edits content.
- [x] Save button writes updated JSON file and refreshes site view.

## Editor workflow tests

- [x] Write unit tests for editor workflow to ensure reliability and ease of maintenance.
- [x] Run all tests.

## Image management

- [x] Add image upload endpoint to `/admin/upload`.
- [x] Add image gallery view in admin to show `/static/images`.
- [x] Add image selection dialog to insert images into editor.
- [x] Add small image preview in editor for inserted images.

## Dynamic Content Loading

- [x] move meta data from `/app/templates/_base.html` to `/app/content/siteMeta.json`
- [x] write function to load meta data from `siteMeta.json` and use it to populate the `<head>` section of the page
- [x] move static hero content from `/app/templates/index.html` to `/app/content/siteContent.json`
- [x] adjust content loading function to also load hero content from `siteContent.json`
- [x] adjust `index.html` to use the loaded hero content instead of hardcoded values
- [x] adjust existing template logic for content to accommodate the new structure of `siteContent.json` if necessary
- [x] move footer content to `siteMeta.json`

## Admin Interface for Content Management

- [x] wire admin page to allow editing of `siteMeta.json` and `siteContent.json` content
- [x] extend meta data admin form to allow editing of Open Graph, Twitter Card, and JSON-LD meta data individually, rather than as a single JSON blob
- [x] Add sidebar nav to admin page

## Admin Sidebar Navigation Enhancements

- [x] highlight active sidebar section while scrolling admin page
- [x] separate sections for meta data and footer content in admin page and sidebar nav
- [x] make navigation sticky so it remains visible as the user scrolls through the admin page
- [x] wider layout for admin page to accommodate sidebar and content editing side by side, collapse on smaller screens
- [x] split meta data into separate sections
- [x] on small screens, make textbox smaller and scrollable, or use a different input method for editing JSON content (e.g. separate fields for each meta property)
- [x] split live preview to new third column on the right on larger screens, move below content editor and save button on smaller screens
- [x] make textareas a bit smaller, ensure they are scrollable when content exceeds the visible area

## Admin Split Meta from Content

### Flask Routes & Save Logic

- [x] 1.1 Add `/admin/content` route — render content-only template (hero + sections editor)
- [x] 1.2 Add `/admin/meta` route — render meta-only template (all metadata panels)
- [x] 1.3 Add `/admin/save/content` POST endpoint — save only `siteContent.json`
- [x] 1.4 Add `/admin/save/meta` POST endpoint — save only `siteMeta.json`
- [x] 1.5 Update `/admin` to redirect to `/admin/content` (or show overview with links)
- [x] 1.6 Keep `/admin/save` as legacy fallback that saves both (backward compat)

### Admin Nav & UI Split

- [x] 2.1 Update sidebar nav: replace single long list with two top-level links "Content" and "Meta"
- [x] 2.2 Content nav shows: Overview, Live Preview, Hero Content, Image Gallery, Content Sections, Save
- [x] 2.3 Meta nav shows: Overview, Live Preview, Basic Metadata, Open Graph, Twitter Card, JSON-LD, Footer Content, Save
- [x] 2.4 Add "Save Content" button at top and bottom of content page
- [x] 2.5 Add "Save Metadata" button at top and bottom of meta page
- [x] 2.6 Implement unsaved-changes highlight on save buttons (CSS class toggle on input change)

### Independent Save Behavior

- [x] 3.1 Update `admin.js` to track content dirty state separately from meta dirty state
- [x] 3.2 Content page save → POST to `/admin/save/content` with only content payload
- [x] 3.3 Meta page save → POST to `/admin/save/meta` with only meta payload
- [x] 3.4 Saving one does not reset dirty state of the other

## Admin Template Page Split

### Template Extraction

- [x] 4.1 Create `app/templates/admin/admin_base.html` — shared shell (doctype, head, body wrapper, sidebar + main layout, script includes)
- [x] 4.2 Create `app/templates/admin/admin_navigation.html` — sidebar nav partial, accepts `active_section` param
- [x] 4.3 Create `app/templates/admin/admin_content.html` — extends `admin_base.html`, contains hero + image gallery + sections editor
- [x] 4.4 Create `app/templates/admin/admin_meta.html` — extends `admin_base.html`, contains all metadata panels
- [x] 4.5 Create `app/templates/admin/admin_preview.html` — extends `admin_base.html`, full-page live preview
- [x] 4.6 Update Flask views to render new templates with `active_section` context

### Metadata Partials

- [x] 5.1 Create `app/templates/admin/partials/_meta_basic.html` — title, description, keywords
- [x] 5.2 Create `app/templates/admin/partials/_meta_og.html` — open graph fields
- [x] 5.3 Create `app/templates/admin/partials/_meta_twitter.html` — twitter card fields
- [x] 5.4 Create `app/templates/admin/partials/_meta_jsonld.html` — JSON-LD fields
- [x] 5.5 Create `app/templates/admin/partials/_meta_footer.html` — footer fields
- [x] 5.6 Create `app/templates/admin/partials/_field_title.html` — reusable title input
- [x] 5.7 Create `app/templates/admin/partials/_field_description.html` — reusable description textarea
- [x] 5.8 Update `admin_meta.html` to include partials
- [x] 5.9 Verify all field IDs match existing `admin.js` selectors (no JS breakage)

### Sticky Layout & Preview

- [x] 6.1 Update `admin.css`: make `admin-sidebar` sticky top
- [x] 6.2 Update `admin.css`: make `admin-preview` panel sticky top
- [x] 6.3 Ensure preview iframe stays visible in shared base template on each admin page
- [x] 6.4 Replace placeholder `/admin/<page_name>` responses with real section rendering

## Content Management Documentation

### README Updates

- [x] 7.1 Update project structure section in `README.md` for split admin templates
- [x] 7.2 Add admin interface overview: section routes (`/admin/content`, `/admin/meta`), persistent live preview
- [x] 7.3 Document content vs metadata editing flow and save/preview behavior
- [x] 7.4 Document JSON-backed content management through admin UI (no hand-editing source templates)

## Split Gallery

### Phase 1: Gallery Route & Template

- [x] 1.1 Add `/admin/gallery` GET route — render gallery-only template
- [x] 1.2 Add `/admin/gallery/upload` POST endpoint — handle image upload with caption
- [x] 1.3 Add `/admin/gallery/delete/<filename>` DELETE endpoint — remove image
- [x] 1.4 Add `/admin/gallery/captions` POST endpoint — save image captions to JSON
- [x] 1.5 Create `app/templates/admin/admin_gallery.html` — extends `admin_base.html`, gallery UI
- [x] 1.6 Create `app/templates/admin/partials/_gallery_upload.html` — upload form partial
- [x] 1.7 Create `app/templates/admin/partials/_gallery_grid.html` — image grid with captions partial
- [x] 1.8 Update sidebar nav to include "Gallery" link
- [x] 1.9 Update `/admin` redirect to show overview with Gallery link

### Phase 2: Gallery Data Model

- [x] 2.1 Create `app/content/gallery.json` — store image metadata (filename, caption, upload date)
- [x] 2.2 Add `_load_gallery_data()` helper in `__init__.py`
- [x] 2.3 Add `_save_gallery_data()` helper in `__init__.py`
- [x] 2.4 Add `_default_gallery_data()` helper with empty structure
- [x] 2.5 Update gallery route to pass gallery data to template

### Phase 3: Gallery JavaScript

- [x] 3.1 Create `app/static/js/gallery.js` — gallery-specific interactions
- [x] 3.2 Implement image upload handler with progress indicator
- [x] 3.3 Implement caption edit/save per image
- [x] 3.4 Implement image delete with confirmation
- [x] 3.5 Implement drag-to-reorder gallery images
- [x] 3.6 Implement unsaved changes tracking for gallery
- [x] 3.7 Wire gallery save button to POST `/admin/gallery/captions`
- [x] 3.8 Include `gallery.js` in `admin_gallery.html` template

### Phase 4: Decouple from admin.js

- [x] 4.1 Remove `refreshImageGallery()` from `admin.js`
- [x] 4.2 Remove `imageUploadInput` handler from `admin.js`
- [x] 4.3 Remove `openImageDialog()` from `admin.js`
- [x] 4.4 Remove `imageButton` click handler from `admin.js`
- [x] 4.5 Remove `image_gallery` element references from `admin.js`
- [x] 4.6 Keep image insert-to-editor functionality via cross-page communication (postMessage or shared state)
- [x] 4.7 Update `admin_content.html` to remove gallery section (now on separate page)
- [x] 4.8 Update content nav to remove "Image Gallery" link

### Phase 5: Integration & Testing

- [x] 5.1 Test gallery page loads with existing images
- [x] 5.2 Test image upload saves to filesystem and gallery.json
- [x] 5.3 Test caption edit and save
- [x] 5.4 Test image delete removes from filesystem and gallery.json
- [x] 5.5 Test gallery save button works independently
- [x] 5.6 Test content page still works without gallery section
- [x] 5.7 Test image insert-to-editor from gallery page (if needed)
- [x] 5.8 Update README with gallery section documentation

## Javascript

### Decouple admin.js

- [x] 1.1 Create `app/static/js/admin/common.js` — shared utilities (serialize, parse, preview, save status, sidebar tracking)
- [x] 1.2 Create `app/static/js/admin/content.js` — content page logic (hero, sections, rich editor, page selector)
- [x] 1.3 Create `app/static/js/admin/meta.js` — meta page logic (meta fields, sync, serialize)
- [x] 1.4 Create `app/static/js/admin/gallery.js` — gallery logic (upload, grid, captions, delete)
- [x] 1.5 Update `admin_content.html` to include `admin/common.js` + `admin/content.js`
- [x] 1.6 Update `admin_meta.html` to include `admin/common.js` + `admin/meta.js`
- [x] 1.7 Create `admin_gallery.html` and include `admin/common.js` + `admin/gallery.js`
- [x] 1.8 Remove gallery code from `admin.js` (upload handler, refreshImageGallery, openImageDialog)
- [x] 1.9 Remove meta code from `admin.js` (renderMetaFields, syncMetaFromFields, metaInputs)
- [x] 1.10 Remove content code from `admin.js` (hero, sections, rich editor, page selector)
- [x] 1.11 Keep `admin.js` as thin entry point or remove entirely
- [x] 1.12 Verify no JS errors on content, meta, gallery pages
