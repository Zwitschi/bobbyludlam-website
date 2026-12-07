# Bobby Website

[![Netlify Status](https://api.netlify.com/api/v1/badges/31419ef6-8bd0-4e94-b145-7c3a896e4394/deploy-status)](https://app.netlify.com/projects/bobbyludlam/deploys)

This repository contains the code for a Flask website, serving as an online portfolio and contact point for Bobby Ludlam, a comedian and creative individual. The website features sections for biography, portfolio, and contact information, with content stored as JSON under `app/content/` and edited through a local admin interface. The project also includes a static site export script, which is the only part of the codebase that runs in production.

The Flask application is local only. Netlify serves a static export of it; see [Deployment](#deployment).

## Table of Contents

- [Bobby Website](#bobby-website)
  - [Table of Contents](#table-of-contents)
  - [Current status](#current-status)
  - [Requirements](#requirements)
  - [Install dependencies](#install-dependencies)
  - [Run the Flask app](#run-the-flask-app)
  - [Run the tests](#run-the-tests)
  - [Generate a static site](#generate-a-static-site)
  - [Project structure](#project-structure)
  - [Admin Interface](#admin-interface)
    - [Content vs Metadata Editing](#content-vs-metadata-editing)
    - [JSON-Backed Content Management](#json-backed-content-management)
  - [Deployment](#deployment)
    - [Netlify build settings](#netlify-build-settings)
    - [Environment variables](#environment-variables)
    - [Verifying a deploy](#verifying-a-deploy)

## Current status

- Flask app factory in `app/__init__.py`, one public page at `/` plus `robots.txt` and `sitemap.xml`
- Content lives in `app/content/` as JSON, editable through `/admin/content`, `/admin/gallery`, and `/admin/meta`
- 25 tests in `tests/`, green in a local virtual environment
- `build_static_site.py` exports the rendered site into `build/`
- Netlify builds and publishes that export from `main`; the Flask app is never hosted

## Requirements

- Python 3.13 or newer (this machine runs 3.15.2, Netlify builds with 3.13)

## Install dependencies

Create the virtual environment once, then install from `requirements.txt`. Do not use the system
interpreter: it has Flask but not `markdown`, so the test suite fails to collect with
`ModuleNotFoundError: No module named 'markdown'`.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

On Windows PowerShell the binary lives at `.\.venv\Scripts\python.exe`; use that path in the commands
below.

## Run the Flask app

From the repository root, with the virtual environment in place:

```bash
.venv/bin/python run.py
```

Then open `http://127.0.0.1:5000/` in your browser. The development server binds to loopback, which is
required by the admin interface.

## Run the tests

```bash
.venv/bin/python -m pytest -q
```

## Generate a static site

To export the rendered site into `build/`:

```bash
.venv/bin/python build_static_site.py --output build
```

The script renders the homepage, `robots.txt`, and `sitemap.xml`, then copies `app/static/` into
`build/static/` and writes `.nojekyll`. It deletes the output directory first unless `--no-clean` is
passed.

To use a different base URL for the sitemap and for the absolute URLs in the page metadata
(`og:image`, `twitter:image`, JSON-LD `image`):

```bash
.venv/bin/python build_static_site.py --output build --site-url https://example.com
```

Serve the export locally:

```bash
python3 -m http.server 8000 --directory build
```

## Project structure

```text
app/
    content/
        siteContent.json      # Hero copy and page sections
        gallery.json          # Gallery image captions and ordering
        siteMeta.json         # Metadata (title, OG, Twitter, JSON-LD, footer)
    static/
        css/
            admin.css         # Admin dashboard styles
            site.css          # Public site styles
        js/
            admin/
                common.js     # Shared admin helpers (dirty state, preview)
                content.js    # Content editor logic
                gallery.js    # Gallery manager logic
                meta.js       # Metadata editor logic
        images/               # Site images and admin uploads
    templates/
        _base.html            # Public site base template
        index.html            # Public site homepage
        admin/
            admin_base.html       # Shared admin shell (sidebar + preview)
            admin_navigation.html # Sidebar nav partial
            admin_content.html    # Content editor page (hero, sections)
            admin_gallery.html    # Image gallery manager
            admin_meta.html       # Metadata editor page (OG, Twitter, etc.)
            admin_preview.html    # Full-page live preview
            partials/             # Reusable metadata field panels
tests/
build_static_site.py
run.py
requirements.txt
AGENTS.md                     # Instructions for AI agents and the task conventions
```

## Admin Interface

The admin dashboard is split into three sections:

| Route            | Purpose                                                          |
| ---------------- | ---------------------------------------------------------------- |
| `/admin`         | Opens the content editor                                         |
| `/admin/content` | Edit hero copy and page sections                                 |
| `/admin/gallery` | Upload images, edit captions, reorder, and delete gallery files  |
| `/admin/meta`    | Edit shared metadata, social links, Open Graph site info, keywords, and footer |

Both pages share a persistent live preview panel and sidebar navigation. Authentication uses HTTP Basic Auth (username/password from `ADMIN_USERNAME`/`ADMIN_PASSWORD` env vars, default: `admin`/`admin`).

The admin writes into the working tree: `app/content/*.json` and `app/static/images/`. It is meant for loopback use on the machine that owns the repository, which is also why the Flask app is never deployed.

### Content vs Metadata Editing

- **Content page** — hero fields and rich text section editor. Changes stored in `siteContent.json`.
- **Gallery page** — image upload, caption editing, ordering, and deletion. Metadata is stored in `gallery.json`; files are stored in `app/static/images/`.
- **Meta page** — shared title, description, image, header social links, Open Graph site info, keywords, and footer copy. Changes are stored in `siteMeta.json`.

Each page has its own save button. Saving content does not affect metadata dirty state and vice versa. The save button highlights amber with a pulse animation when unsaved changes exist.

### JSON-Backed Content Management

All site content and metadata is stored in JSON files under `app/content/`. The admin UI provides a visual editor — no need to hand-edit source templates. Changes are held in-memory until explicitly saved via the save button. The live preview renders the current in-memory state without requiring a page reload.

The `common` object in `siteMeta.json` is the source of shared title, description, image, and social links. Those values feed the page metadata and Person JSON-LD; `common.social_links` also supplies the header links and JSON-LD `sameAs` URLs. Open Graph type/site name and `twitter.card` remain separate values; the Twitter card defaults to `summary_large_image`.

## Deployment

Netlify owns the build and the deploy; the repository owns the app and the configuration.

```text
push to main ──► Netlify build (Linux image, Python 3.13)
                    │  install: requirements.txt
                    │  command: python build_static_site.py
                    ▼
                 publish directory: build/  ──► production deploy
browser ──► Cloudflare (proxied zone) ──► Netlify edge ──► build/ contents
```

`netlify.toml` is the source of truth for the build. File-based settings beat the Netlify dashboard on
any conflict, so change the file, not the UI.

### Netlify build settings

| Field | Value |
| --- | --- |
| Repository | this repository, production branch `main` |
| Build command | `python -m pip install -r requirements.txt && python build_static_site.py` |
| Publish directory | `build` |
| Functions directory | not used |
| Build environment | `PYTHON_VERSION = "3.13"` from `netlify.toml` |

The publish directory is `build`, not `docs`: `docs/` stays free for human-facing documentation.

Custom domain: `https://bobbyludlam.com` is proxied by Cloudflare in front of the Netlify site
`bobbyludlam.netlify.app`. Both hosts serve the same deploy, so a deploy can be checked directly on the
Netlify hostname before DNS or proxy settings are touched.

### Environment variables

`.env` is local and gitignored; `.env.example` documents every name. Nothing in the repository loads
`.env` — the values have to be exported in the shell — and the Netlify build needs no secrets at all,
because a static export has nothing to authenticate.

| Name | Used by | Needed for |
| --- | --- | --- |
| `SECRET_KEY` | nothing yet | reserved for Flask sessions if they are ever added |
| `NETLIFY_SITE_ID` | `netlify deploy --site` | manual deploys from this machine only |
| `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` | Cloudflare API | domain and DNS work, not deploys |
| `ADMIN_USERNAME`, `ADMIN_PASSWORD` | `create_app()` | overriding the `admin`/`admin` defaults |

Use `netlify login` instead of putting a personal access token in a file: the CLI stores it in its own
config, outside the repository.

### Verifying a deploy

```bash
curl -sI https://bobbyludlam.com/static/css/site.css
curl -s  https://bobbyludlam.com/robots.txt
curl -s  https://bobbyludlam.com/sitemap.xml | grep -c '<loc>'
curl -s  https://bobbyludlam.com/ | grep -c 'static/css/site.css'
```

Rollback: Netlify UI → *Deploys* → pick the last good deploy → *Publish deploy*. No rebuild, no token.
