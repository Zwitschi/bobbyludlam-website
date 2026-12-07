# TODO

Current focus: `T6` — the file-driven pipeline is configured and reproducible locally; the first deploy
that proves it is one push away.

Conventions for identifiers, status markers, and the closeout sweep are in [`AGENTS.md`](AGENTS.md).
Markers in use: `[ ]` open, `[A]` active, `[B]` blocked, `[C]` decision needed, `[D]` deferred,
`[x]` done with the proving command.

## T6 - confirm the file-driven deploy

Goal: the first build after `netlify.toml` lands proves the command, the interpreter, the test gate, and the
publish directory.

- [ ] W1: push `main` and read the build log for `build.command from netlify.toml`, `Python version: 3.13`, `25 passed`, and `Starting to deploy site from 'build'` — all four lines appear in the same build.
- [ ] W2: check both hosts after that build — `curl -sI https://bobbyludlam.com/static/css/site.css` returns `200 text/css`, `https://bobbyludlam.netlify.app/` serves the same deploy, and `grep -c 'static/css/site.css'` on the homepage is 1.
- [ ] W3: open the Netlify dashboard and confirm the build settings display the values from `netlify.toml` — the UI mirrors the file instead of disagreeing with it.
- [ ] W4: remove the stale `docs` publish-directory entry if the dashboard still lists it, then redeploy — the log still reads `build`.

## Deferred and blocked

Nothing deferred yet. Items that cannot proceed belong here with their identifier and an unblock
condition, never as an unannotated line inside a task.
