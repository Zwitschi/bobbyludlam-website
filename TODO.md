# TODO

Current focus: `T7` — the sitemap still advertises the admin CSS and the four admin scripts.

Markers in use: `[ ]` open, `[A]` active, `[B]` blocked, `[C]` decision needed, `[D]` deferred,
`[x]` done with the proving command.

## T7 - keep admin assets out of the sitemap

Goal: `sitemap.xml` advertises what a visitor or crawler should reach, not the admin surface. `static_files()`
in `app/utils.py` currently lists every file under `app/static/`, which puts `css/admin.css` and the four
`js/admin/*` modules in the published sitemap.

- [x] W1: exclude `css/admin.css` and `js/admin/*` in `static_files()` — `.venv/bin/python build_static_site.py` writes a sitemap whose `grep -c '<loc>'` is 4 (down from 9).
- [x] W2: add a regression test in `tests/test_app.py` asserting `/sitemap.xml` contains no `admin` path — `.venv/bin/python -m pytest -q` reports 26 passed, and resetting the two exclusion constants in a scratch run puts 5 admin entries back, so the test fails against the pre-change behaviour.
- [ ] W3: rebuild, push, and check the live sitemap — `curl -s https://bobbyludlam.com/sitemap.xml | grep -c '<loc>'` returns 4 and every listed URL still answers 200.

## Deferred and blocked

- [B] T6/W3: confirm the Netlify dashboard now displays the values from `netlify.toml`; blocked by dashboard access on this machine; unblocks when someone opens Netlify → *Site configuration → Build & deploy* and reports what the fields show. The published site already proves the file won (see `DONE.md`), so this is confirmation, not diagnosis.
- [B] T6/W4: delete a remaining `docs` publish-directory value in the dashboard, if it is still listed, then redeploy; blocked by dashboard access; unblocks with `T6/W3`. Not urgent: file settings win, and the deploy already publishes `build/`.
