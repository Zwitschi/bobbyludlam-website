# Deployment — Netlify builds, Cloudflare proxies

How the site reaches production: Netlify clones the repository, runs the tests and the Flask export, and
publishes the result. No GitHub Actions workflow, no deploy token, no CI secrets. The Flask application
itself is never hosted; it exists to render the export locally and to edit the content it reads.

**Status: deployed and live.** Pushes to `main` build and publish at `https://bobbyludlam.com`, verified
2026-12-07 against both the custom domain and `https://bobbyludlam.netlify.app`.

## Target pipeline

```text
push to main ──► Netlify build (Linux image, Python 3.13)
                    │  install: python -m pip install -r requirements.txt
                    │  tests:   python -m pytest -q
                    │  command: python build_static_site.py
                    ▼
                 publish directory: build/  ──► production deploy
pull request  ──► same build ──► deploy preview URL, production untouched

browser ──► Cloudflare (proxied zone) ──► Netlify edge ──► build/ contents
```

Netlify owns the build and the deploy; the repository owns the app and the configuration. The output is
the same `build/` tree the script produces locally:

```text
build/
  index.html              landing page
  biography/index.html    one directory per page, from the PAGES registry
  portfolio/index.html
  contact/index.html
  videos/index.html       video index
  videos/<slug>/index.html  one watch page per video, with VideoObject markup
  static/                 css, js, images (including videos/ thumbnails)
  robots.txt  sitemap.xml  .nojekyll
```

Pages link to each other relatively (`../portfolio/`) and the exporter rewrites asset URLs per page depth,
so the published site does not depend on the host or on a path prefix.

## Build settings

`netlify.toml` is the source of truth. Netlify reads it on every build and **file settings beat the
dashboard** on any conflict, so change the file, not the UI. The dashboard shows the file's values after
the next build.

| Field | Value | Why |
| --- | --- | --- |
| Production branch | `main` | the only branch that publishes |
| Build command | `python -m pip install -r requirements.txt && python -m pytest -q && python build_static_site.py` | explicit install, a test gate, then the export |
| Publish directory | `build` | relative to the base directory, which is the repo root; no leading slash, and only files inside it are uploaded |
| Functions directory | not used | pointing it at `build/` would make Netlify scan the exported site for deployable code |
| `PYTHON_VERSION` | `3.13` | set in `netlify.toml`, so it is versioned with the code |

Details that matter:

- `command` runs in Bash from the base directory. The explicit `pip install` repeats a step Netlify
  already performs when it detects `requirements.txt`; it costs under a second and removes the dependency
  on that detection firing.
- The `pytest` step runs 39 tests in about 0.2 s. It is a gate: a red suite stops the deploy before the
  export.
- `PYTHON_VERSION` takes `x.y` and the build image installs any official CPython release. Local work runs
  3.15.2; the export uses nothing version-specific, so 3.13 is pinned for build-image certainty. Bumping it
  is a one-line change plus one rebuild.
- `runtime.txt` containing only `x.y` with **no trailing newline** is the alternative to the env var. The
  env var is preferred: it is versioned with the config and has no newline trap.
- Nothing secret belongs in this file. A static export has nothing to authenticate, so the build needs no
  environment variables at all.

### The publish directory used to be `docs/`

Until 2026-12-07 the dashboard command was `python build_static_site.py` with publish directory `docs`,
and `docs/` was gitignored. Both values now come from `netlify.toml` with `publish = "build"`, and
`build_static_site.py` defaults to `build/`. Consequences:

- `docs/` is free for prose again, which is why this file lives here. Previously a markdown file in `docs/`
  was both ignored by git and deleted by the next export.
- The dashboard may still display `docs` until the first build after this lands. The file wins regardless;
  read the build log to confirm.
- Deploys are atomic: the first build with `publish = "build"` replaces the whole published tree, so verify
  the live URLs below instead of assuming the switch worked.

## Environment variables

`.env` is gitignored and `.env.example` documents every name. Nothing in the repository loads `.env`:
`os.getenv` sees only real environment variables, so export the values in the shell before running
anything that needs them. The Netlify build needs none of them.

| Name | Used by | Needed for |
| --- | --- | --- |
| `SECRET_KEY` | nothing yet | reserved for Flask sessions if they are ever added |
| `NETLIFY_SITE_ID` | `netlify deploy --site` | manual deploys from this machine only |
| `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` | Cloudflare API | DNS and domain changes, not deploys |
| `ADMIN_USERNAME`, `ADMIN_PASSWORD` | `create_app()` | overriding the `admin`/`admin` default |

Use `netlify login` rather than storing a personal access token: the CLI keeps it in its own config,
outside the repository.

## Custom domain and Cloudflare

`bobbyludlam.com` resolves to Cloudflare addresses and the response carries both Cloudflare and Netlify
headers (`cf-ray`, `cache-status: "Netlify Edge"`, `x-nf-request-id`), so the zone is proxied and Netlify
answers the origin request. `bobbyludlam.netlify.app` serves the same deploy directly.

Why that matters in practice:

- The Netlify hostname is the fastest way to check a deploy without touching DNS or proxy settings.
- Because Cloudflare holds the public DNS, a domain change is a Cloudflare change. The API token and
  account ID in `.env` exist for that work; they are not part of a deploy.
- Neither host serves the Flask app. If a URL returns an admin page, the deploy is wrong, not the proxy.

## Verifying a deploy

```bash
curl -sI https://bobbyludlam.com/static/css/site.css      # 200, text/css
curl -s  https://bobbyludlam.com/robots.txt               # User-agent: * / Allow: /
curl -s  https://bobbyludlam.com/sitemap.xml | grep -c '<loc>'   # 59: pages and videos only
curl -s  https://bobbyludlam.com/ | grep -c 'static/css/site.css'
curl -s  https://bobbyludlam.com/portfolio/ | grep -c '\.\./static/css/site.css'
curl -sI https://bobbyludlam.netlify.app/                 # the same deploy, without the proxy
```

Then check the Netlify build log for the lines that prove the configuration:

```text
build.command from netlify.toml
Python version: 3.13.x
36 passed
Starting to deploy site from 'build'
```

## Local equivalent

The published output is reproducible without Netlify:

```bash
.venv/bin/python build_static_site.py --site-url https://bobbyludlam.com
python3 -m http.server 8000 --directory build
```

A manual deploy is optional and only useful to test something the build cannot:

```bash
netlify deploy --dir=build                 # draft deploy, separate URL
netlify deploy --prod --dir=build          # production
```

Both need a Netlify token or `netlify login`, and `--site` (`NETLIFY_SITE_ID`) if the directory has not
been linked yet. Neither is part of the normal workflow.

## Rollback

Netlify UI → *Deploys* → pick the last good deploy → *Publish deploy*. Two clicks, no rebuild, no token.
The CLI has no rollback command.

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'markdown'` in the build | the install step did not run before the tests | read the pip output above the failure; re-run the build |
| Build fails at `pytest` with a real failure | the suite is red | reproduce with `.venv/bin/python -m pytest -q` locally; the deploy is correctly blocked |
| Build uses a different Python than 3.13 | `PYTHON_VERSION` missing, misspelled, or overridden in the dashboard | the file wins on conflict; read the log's version line |
| `Deploy directory 'build' does not exist` | the command failed, or `publish` does not match the script's output directory | check the command's exit status; the script writes `build/` |
| Site serves the old tree after switching from `docs` | the deploy that carried `netlify.toml` has not published yet, or it stayed a draft | check *Published deploy* in the UI |
| Site shows templates or 404s on `/static/...` | the deploy published the repo root instead of `build/` | check the log's `Starting to deploy site from` line, then the file settings |
| Admin pages appear publicly | the Flask app was deployed instead of the export | remove the runtime/function; only `build/` may be published |
| Images 404 that exist locally | uploads were never committed; the admin writes into `app/static/images/` | `git status app/static/images/`, commit, push |
| A page renders unstyled in production but fine locally | the page sits one directory down and the asset prefix did not apply | check `build/<slug>/index.html` for `../static/`; the exporter derives the prefix from the page slug |
| A new page 404s in production | the route exists but was never added to `PAGES`, or the slug has no `siteContent.json` entry | `app/pages.py` is the registry the exporter reads |
| Deploy preview missing on a PR | PR came from a fork, or branch deploys are disabled | expected for forks; enable branch deploys for same-repo branches if wanted |

## Costs and limits

- Builds consume Netlify build minutes according to the site's plan.
- A build clones the repo, installs three pinned packages, runs 39 tests, and writes one page per record (59 HTML pages today, 9 MB), so it takes
  roughly a minute of wall time and well under that in compute.
- Deploy previews consume build minutes too. If that becomes a problem, add an `ignore` command to
  `[build]` so doc-only pushes skip the build.
