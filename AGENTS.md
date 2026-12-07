---
title: AGENTS.md
description: Instructions for AI agents working in this repository.
# applyTo: 'Use every conversation' # when provided, instructions will automatically be added to the request context when the pattern matches an attached file
---

# AGENTS.md

Instructions for AI agents working in this repository. Read this file before editing code, content, or the task trackers.

## Project

Bobby Ludlam's website: a small Flask app that renders one Jinja page from JSON, plus an exporter that writes that page out as static HTML for Netlify.

- Runtime: `python3` (3.15.2 on this machine), Flask 3.1.3, `python-markdown`, no database, no sessions, no background jobs.
- **The Flask app is local only.** It is never hosted. `build_static_site.py` is the only thing production runs, so anything the site must serve has to survive the export.
- Content source of truth: `app/content/siteContent.json` (hero plus the biography, portfolio, and contact sections), `app/content/siteMeta.json` (shared title/description/image, keywords, Open Graph, Twitter card, JSON-LD, footer), `app/content/gallery.json` (images the admin gallery manages). Templates only render these — do not hardcode copy into `app/templates/`.
- One page: `index.html` renders every key of `siteContent.json` in file order as a section. Adding a top-level key adds a section, not a route.
- Admin: `/admin/content`, `/admin/gallery`, `/admin/meta` edit those JSON files and upload images into `app/static/images/`, behind HTTP Basic Auth. It writes into the working tree and defaults to `admin`/`admin`, which is why it must stay on loopback (see Conventions).
- Static export: `build_static_site.py` renders `/`, `/robots.txt`, `/sitemap.xml` through the Flask test client, rewrites absolute `/static/` links to relative ones, copies `app/static/`, and writes `.nojekyll` into `docs/`. `docs/` is gitignored and deleted on every run.
- Hosting: Netlify builds `main`, runs the exporter, and publishes `docs/` at `bobbyludlam.com`, which Cloudflare proxies in front. The repository is already connected, so a push is the deploy. There is no `netlify.toml` yet, so the dashboard is the only copy of the build settings (`T2`).

## Documents

| File | Purpose | Audience |
| --- | --- | --- |
| `README.md` | Project overview, setup, routes, content model, admin, Netlify settings | humans |
| `AGENTS.md` | This file | agents |
| `TODO.md` | Open tasks and work items, plus the deferred and blocked register | agents |
| `DONE.md` | Completed task sections, newest first | agents and humans |
| `app/content/*.json` | The site's copy and metadata; edit through the admin UI or deliberately in JSON | agents and humans |
| `research/` | Research inputs (bio drafts, outlines, SEO notes, YouTube inventory); gitignored, never published | humans |

There is deliberately no `docs/` for prose: in this repository `docs/` is the Netlify publish directory, it is gitignored, and the exporter deletes it on every run. A markdown file dropped there disappears at the next export (`T2`).

## Task Management

Tracking rules, in the order an agent needs them.

### 1. Get approval before changing files

Reading code, running read-only commands, and answering questions need no approval.

Before any change other than writing the plan into `TODO.md`, present the plan and wait for an explicit approval such as `ok`, `go`, or `yes`; treat any other reply, including `next`, as a request to revise the plan and ask again. On `no`, `stop`, or `cancel`, abandon the change and go back to planning. If the reply changes the request, update the plan in `TODO.md` and ask again. If the reply is neither a listed approval word nor a clear refusal, treat it as a question: answer it, do not change any files, and ask for an explicit approval word.

The closeout sweep in section 7 is the only exception to this rule: it edits `TODO.md` and `DONE.md` without waiting for approval, because it records work that was already approved.

### 2. One place for open work, one place for history

- `TODO.md` holds open work only: every task and every work item stays there until it is finished.
- `DONE.md` holds finished work. A task section moves there whole and keeps its outcome and evidence.
- Plans live in `TODO.md`. Never keep the only copy of a plan in chat, a commit message, or a scratch file.
- Do not maintain a second in-memory task list alongside `TODO.md`. If you use one, sync it from the file before you report progress, and write back before you stop.

### 3. Task and work item identifiers

A task is a `##` heading with a permanent identifier and a short goal:

```markdown
## T2 - file-based Netlify configuration
Goal: the Netlify build settings live in the repository, not only in the dashboard.
```

Work items sit under it, numbered from `W1` inside each task:

```markdown
- [ ] W1: add `netlify.toml` with `command`, `publish`, and `PYTHON_VERSION` — the next build log shows `build.command from netlify.toml`
```

- Reference an item as `T2/W1`. Identifiers are permanent and never reused after a task moves to `DONE.md`.
- One action per line. A line that needs "and" to describe two outcomes is two work items.
- Keep the action in the first clause and the proof in the second, so the line can be checked without reading the code.

### 4. Work item status fields

The marker inside the brackets is the status field. It is the only thing that tells the next agent whether an item can be picked up.

| Marker | Status | Meaning | Required annotation on the line |
| --- | --- | --- | --- |
| `- [ ]` | Open | planned, actionable now | none |
| `- [A]` | Active | being worked in the current session | current step, if the session may end before the item does |
| `- [B]` | Blocked | cannot proceed because something outside the repo is missing | `blocked by <what>; unblocks when <condition>` |
| `- [C]` | Decision needed | cannot proceed without a user answer | the question in one line, plus the recommended option |
| `- [D]` | Deferred | deliberately postponed, not blocked | `deferred: <reason>; revisit when <condition>` |
| `- [x]` | Done | performed **and** verified | the command or check that proved it |

Rules that keep the markers honest:

- Exactly one marker per item. An item carrying two markers is a status change nobody made.
- `[B]`, `[C]`, and `[D]` are meaningless without their annotation. An unannotated one is read as `[ ]` and will be picked up by the next agent.
- `[x]` without a verification command that actually ran is not done. Keep `[A]` and say what is missing.
- Mark `[A]` when work starts and `[x]` in the same change that finishes it, not at the end of the session.
- A defect found while working becomes its own work item, not a sentence in a status report.

### 5. Deferred and blocked register

Open items that cannot be worked stay visible. When a task section would otherwise be complete apart from items that are `[B]`, `[C]`, or `[D]`, move those lines into a `## Deferred and blocked` section at the end of `TODO.md`, keep their identifiers, and move the rest of the section to `DONE.md`.

A task may not stay in `TODO.md` because it is old. Either its work is done or its remainder is a register line with an unblock condition.

### 6. Finishing a task

A section moves to `DONE.md` only when:

1. every item is `[x]`, or the remainder is in the register;
2. the verification commands below passed against the final state;
3. the commit that contains the move is ready to push.

When moving it: delete the section from `TODO.md`, keep its identifiers and its evidence, write the entry at the top of `DONE.md` under `## YYYY-MM-DD - <title>`, and state outcomes rather than intentions. Fix any anchors that pointed at the removed section.

### 7. Closeout sweep

Do this unprompted before ending a work session. This is the exception to the approval rule in section 1, so it needs no approval: it only edits `TODO.md` and `DONE.md` to record work that was already approved.

1. read `TODO.md` top to bottom and list sections whose items are all `[x]`;
2. move date-gated or blocked leftovers into the register with a reason and a revisit condition;
3. move the finished sections into `DONE.md`;
4. update the "Current focus" line at the top of `TODO.md` to the next open task;
5. confirm `git status` shows only intended changes.

### 8. Bookkeeping is part of the commit

A commit that leaves the trackers describing a different repository is unfinished. Changing behaviour updates `TODO.md` statuses; closing the last item of a task also updates `DONE.md`.

### 9. Tracker state

`TODO.md` and `DONE.md` entered version control on 2026-12-07 and were untracked before that. `DONE.md` entries written before that date carry plain section headings, not dates; keep their content as it is and use `## YYYY-MM-DD - <title>` for anything new.

## Task workflow

- Work one work item at a time: mark it `[A]` when you start, `[x]` in the same change that finishes it, with the verification command that proved it.
- Commit often — ideally one commit per work item, and always before starting the next task. A finished task must never sit uncommitted at the end of a session.
- Use Conventional Commits: `<type>: <summary>`, e.g. `feat: add gallery caption editing`, `docs: record the Netlify publish directory`, `fix: keep about anchor after section rename`. Use at least `feat`, `docs`, `fix`; `chore`, `refactor`, `test`, `build`, `ci` are fine when they fit better.
- Use Semantic Versioning (`MAJOR.MINOR.PATCH`) for releases.

## Releases and version tags

- When a task is finished, check whether related tasks should also be finished first; bundle them into one release rather than tagging twice.
- Decide the next version from the change:
  - `patch` — bug fixes, copy/metadata corrections, internal cleanups with no behaviour change.
  - `minor` — new sections, routes, or content areas added backwards-compatibly.
  - `major` — removed routes or sections, restructured JSON contracts, or anything breaking existing URLs, anchors, or data expectations.
- Tag the release commit `vMAJOR.MINOR.PATCH` (annotated: `git tag -a v0.2.0 -m "v0.2.0"`).
- Ask the user for confirmation before pushing the release.
- Push the release: `git push --follow-tags`.

## Commands

| Purpose | Command | Notes |
| --- | --- | --- |
| Install | `python -m venv .venv` then `.venv/Scripts/python -m pip install -r requirements.txt` | PowerShell on this machine; `source .venv/bin/activate` elsewhere |
| Dev server | `python run.py` | Flask debug on `http://127.0.0.1:5000/` |
| Admin | open `http://127.0.0.1:5000/admin/content` | Basic auth, `admin`/`admin` unless `ADMIN_USERNAME`/`ADMIN_PASSWORD` are exported |
| Tests | `python -m pytest -q` | 25 tests; needs `markdown` from `requirements.txt` or collection fails (`T1`) |
| Static export | `python build_static_site.py` | wipes `docs/`, then rewrites the page plus `robots.txt`, `sitemap.xml`, `static/`, `.nojekyll` |
| Export elsewhere | `python build_static_site.py --output build` | keeps `docs/` intact; `--no-clean` keeps existing files |
| Export with another host | `python build_static_site.py --site-url https://example.com` | feeds `sitemap.xml` and every `_external=True` URL, such as `og:image` |
| Serve the export | `python -m http.server 8000 --directory build` | run the export first |
| Check the export | `grep -o 'href="static/css/site.css"' docs/index.html` | proves the `/static/` rewrite landed |
| Inspect the sitemap | `grep '<loc>' docs/sitemap.xml` | every file under `app/static/` is listed |
| Deploy | `git push` | Netlify rebuilds and publishes; no CLI step in the normal flow |
| Manual deploy | `netlify deploy --prod --dir=docs` | needs `netlify login`; `NETLIFY_SITE_ID` names the site, `--dir` must match the publish directory |

## Repository map

| Path | What lives there | How to treat it |
| --- | --- | --- |
| `run.py` | Builds the app for the dev server and for the exporter | the single entry point; keep the `app` name |
| `app/__init__.py` | `create_app()`, admin credentials, the `site_meta` context processor | edit freely |
| `app/pages.py` | Public routes: `/`, `/robots.txt`, `/sitemap.xml` | adding a public route here does not export it until `build_static_site.py` lists it |
| `app/admin.py` | Admin routes: content, gallery, meta, uploads, JSON saves | writes files into the working tree; local only |
| `app/utils.py` | JSON loading and defaults, block-to-markdown conversion, admin auth, sitemap helpers | the parsing and escaping rules live here |
| `app/templates/_base.html` | `<head>` (title, description, keywords, Open Graph, Twitter, JSON-LD) and the footer | all metadata comes from `siteMeta.json`; do not hardcode |
| `app/templates/index.html` | Hero, section nav, social nav, content sections, Matomo snippet | renders `content` and `hero` only |
| `app/templates/admin/` | Admin shell, navigation, three editors, preview, metadata partials | shared layout is `admin_base.html` |
| `app/static/css/site.css`, `app/static/css/admin.css` | Public and admin styling | no build step, edit directly |
| `app/static/js/admin/{common,content,gallery,meta}.js` | Per-editor behaviour: dirty state, preview, saves | loaded directly by the four admin templates |
| `app/static/js/admin.js`, `app/static/js/gallery.js` | Unreferenced legacy scripts — no template loads either | dead code; delete rather than extend (`T4`) |
| `app/static/images/` | Site images and admin uploads | committed; uploading through the admin adds files here, commit them on purpose |
| `app/content/siteContent.json` | Hero and the section list | the source of truth for copy |
| `app/content/siteMeta.json` | Shared meta, keywords, OG, Twitter, JSON-LD, footer | the source of truth for metadata |
| `app/content/gallery.json` | Gallery filenames, captions, upload dates | regenerated by the admin gallery; images it names must exist |
| `app/content/*.md` | Earlier markdown sources (`biography.md`, `portfolio.md`, `contact.md`) | no longer read at render time; the JSON is authoritative |
| `build_static_site.py` | The exporter: renders, rewrites `/static/`, copies assets, writes `.nojekyll` | the only code production runs |
| `tests/test_app.py` | Route, template, metadata, and admin coverage | pytest, 18 tests |
| `tests/test_editor_workflow.py` | Admin save/preview round trips | pytest, 5 tests |
| `tests/test_static_site_generator.py` | Export output and JSON-driven re-rendering | pytest, 2 tests |
| `docs/` | Generated publish directory | gitignored; never edit, never put prose in it |
| `research/` | Bio drafts, outlines, SEO notes, the YouTube inventory | gitignored inputs; nothing here is published |
| `.env`, `.env.example` | Local credentials and the documented variable names | `.env` is gitignored, `.env.example` is not |

## Deployment

Netlify owns the build and the deploy; the repository owns the app. Pushing to `main` is the deploy.

```text
push to main ──► Netlify build (Linux image, Python 3.13)
                    │  install: requirements.txt
                    │  command: python build_static_site.py
                    ▼
                 publish directory: docs/  ──► production deploy
browser ──► Cloudflare (proxied zone) ──► Netlify edge ──► docs/ contents
```

What is verified as of 2026-12-07:

| Piece | State |
| --- | --- |
| Netlify project | connected to this repository, production branch `main`, site name `bobbyludlam` |
| Build command | `python build_static_site.py` (dashboard only) |
| Publish directory | `docs` (dashboard only) |
| `netlify.toml` | absent — the dashboard is the only copy of the settings (`T2`) |
| Custom domain | `https://bobbyludlam.com` answers 200 through Cloudflare; `bobbyludlam.netlify.app` answers the same deploy directly |
| Export contents | live `sitemap.xml`, `robots.txt`, and `href="static/css/site.css"` match a local `python build_static_site.py` |

Because the export renders through the Flask test client, the build needs nothing but `requirements.txt`: no image pipeline, no extra binaries, no Netlify functions, no build-time secrets. Anything that only exists in the running Flask process — the admin, the preview endpoint, uploads — is not part of the deployed site.

Rules for deployment work:

- A page that is not in the `pages` dict in `build_static_site.py` does not ship. Local success proves nothing.
- `.env` is for this machine. Cloudflare (`CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`) and `NETLIFY_SITE_ID` are for domain and manual-deploy work, not for the Netlify build, which never sees this file.
- Do not add build-time secrets to the dashboard for a static export. There is nothing for them to do.
- Changing the publish directory means changing `--output`/`publish` and the dashboard or `netlify.toml` in the same change, or the deploy publishes the wrong tree.
- Verify a deploy from outside: headers from the live host, not the build log alone.

```sh
curl -sI https://bobbyludlam.com/static/css/site.css      # 200, text/css
curl -s  https://bobbyludlam.com/robots.txt               # User-agent: * / Allow: /
curl -s  https://bobbyludlam.com/sitemap.xml | grep -c '<loc>'   # one entry per page plus static files
curl -s  https://bobbyludlam.com/ | grep -c 'static/css/site.css'
```

Rollback is Netlify UI → *Deploys* → pick the last good deploy → *Publish deploy*. No rebuild, no token.

## Conventions

- Python follows PEP 8 with 4-space indentation and single quotes. Jinja templates use 4-space indentation and wrap long attribute lists the way the existing files do. Match the file you are editing instead of reindenting it.
- Content changes go into `app/content/*.json` — usually through the admin UI, which keeps the JSON and the preview in step. Templates only render.
- A content section is `{ "title": ..., "sections": [ { "heading": ..., "blocks": [...] } ] }`. Block types are `paragraph` (with `segments`), `list`, `image`, and `raw_html`. `paragraph` and `link` segments are escaped; `raw_html` is not, so treat it as trusted input and keep the embeds to known providers.
- A new section means a key in `siteContent.json`; a new page means a route in `app/pages.py`, a template, a `pages` entry in `build_static_site.py`, and a `<loc>`-bearing sitemap. All four, or it half-exists.
- Asset URLs in templates use `url_for('static', filename='...')`. The exporter rewrites the literal `"/static/` prefix to a relative `static/`, so an absolute `/static/...` written by hand in a template is the one thing that still breaks under a path prefix.
- The admin writes into the repository. Run it on loopback only, and export `ADMIN_USERNAME`/`ADMIN_PASSWORD` before binding to anything other than `127.0.0.1`; the defaults are `admin`/`admin`.
- Secrets: `.env` is gitignored and `.env.example` is the documented contract. Nothing in the app loads `.env` today — `os.getenv` sees only real environment variables — so export the values in the shell, or add `python-dotenv` before relying on the file (`T3`).
- `requirements.txt` holds runtime *and* test dependencies (`Flask`, `Markdown`, `pytest`); there is no separate dev file.
- Line endings: most files are committed as CRLF (`.gitignore`, `README.md`, `app/*.py`, templates, CSS, JS) and a few as LF (`app/utils.py`, `build_static_site.py`, `run.py`, `tests/`); there is no `.gitattributes`. Editing a CRLF file can turn into a whole-file diff, so check `git diff --stat` before staging and prefer a focused commit over a reformat.

## Verification before marking anything done

Run every option that applies to the change, and record each command you ran on the work item:

1. `python -m pytest -q` for routes, templates, the admin round trips, and the exporter. It needs the venv from `requirements.txt`; on the bare system interpreter collection fails on `markdown` (`T1`).
2. `python build_static_site.py --output build` for template, content, or asset changes, then confirm `build/index.html` contains the changed text and `build/static/` holds the asset you touched.
3. `grep -o 'href="static/css/site.css"' build/index.html` after touching `_base.html` or the exporter's rewrite — a missing relative path means the `/static/` rewrite stopped matching.
4. The JSON is the source: `git diff app/content/` should show the copy change, and the rendered page should show it too. A change that only appears in a template is not a content change.
5. `python -m pytest -q tests/test_static_site_generator.py` when the `pages` dict or the exporter's output changes; it asserts the page, `robots.txt`, `sitemap.xml`, `.nojekyll`, and copied assets together.
6. For a deploy change: push, read the build log, and then the live checks in [Deployment](#deployment). The log line `Starting to deploy site from '<dir>'` is the one that proves the publish directory.
7. For an admin change: save through the UI, confirm the JSON on disk changed, and confirm the public page reflects it after a reload.

If a check cannot run, leave the item `[A]` or `[C]`, write the failing command and its error into `TODO.md`, and say what is missing.

## Known traps

| Trap | Symptom | What to do |
| --- | --- | --- |
| `markdown` missing from the interpreter | `ModuleNotFoundError: No module named 'markdown'` at collection, so all 25 tests error | install from `requirements.txt` into a venv, then rerun (`T1`) |
| System Flask is 3.1.1, `requirements.txt` pins 3.1.3 | the app works while the pinned version is untested | install into the venv and run the tests there |
| `docs/` is the publish directory **and** the name everyone expects for prose | a markdown file placed there vanishes at the next export, and git never tracked it anyway | keep prose out of `docs/`; the rename is `T2` |
| A new route that is not in `build_static_site.py` | works locally, 404 in production | add it to the `pages` dict and to the sitemap |
| Tabs in templates vs spaces | a section renders, then the diff is the whole file | match the file's existing indentation; no reformatting commits |
| `og:image`, `twitter:image`, JSON-LD `image` use `_external=True` | the deployed metadata names `127.0.0.1` | the exporter passes `base_url=site_url`, so check the export with the real `--site-url` before shipping metadata changes |
| Admin uploads land in `app/static/images/` | the image appears locally and never in production | uploads are commits: `git status app/static/images/` before pushing |
| `gallery.json` names a file that no longer exists | broken image in the gallery grid | delete through the admin (it removes file and entry) instead of `rm` |
| `build_static_site.py` imports `run.app` at module load | tests that monkeypatch content paths still hit a constructed app | monkeypatch `app.root_path`-relative helpers the way `test_static_site_generator.py` does |
| `python build_static_site.py` wipes `docs/` before writing | a `--no-clean` habit silently keeps stale pages from an older build | default to the clean run; pass `--output build` while working |
| `sitemap.xml` lists every static file | `/static/css/admin.css` and admin scripts are advertised publicly | expected, `ALLOW_ROBOTS` allows the site; fix in `static_files` if it ever matters |
| `git status` lists every file as modified after a renormalisation | the index keeps the old CRLF size in its stat cache | `git add -u` refreshes it; `git diff` was already empty |

## What not to do

- Do not host or deploy the Flask app. Netlify gets the export, nothing else.
- Do not point Netlify at the application (an ASGI/WSGI runtime, a function, or `--dir` of the repo root); the admin writes files and must not be reachable.
- Do not edit `docs/` or treat it as a source. Regenerate it.
- Do not commit `docs/`, `research/`, `.env`, `__pycache__`, or `.pytest_cache`.
- Do not add page copy to templates while `siteContent.json` is the source.
- Do not change the Netlify build command or publish directory in the dashboard alone; the file-based copy is what `T2` is for, and until it exists record dashboard changes in `README.md` in the same commit.
- Do not mark a work item `[x]` because the code looks right. Run the check.
- Do not put backlog, findings, or TODO pointers into `README.md`; those belong in `TODO.md`.
- Do not reformat unrelated files in a commit, and do not reorder or rewrite entries in `DONE.md`.
- Do not force-push shared branches or rewrite pushed commits.
