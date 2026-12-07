# TODO

Current focus: `T10/W2` — the pages are built and verified on `feat/multi-page-split`; the next move is the
browser review. Netlify only builds `main`, so nothing here can reach production before the merge in `T10`.

Markers in use: `[ ]` open, `[A]` active, `[B]` blocked, `[C]` decision needed, `[D]` deferred,
`[x]` done with the proving command.

## T10 - local review of the multi-page branch

Goal: the pages are reviewed in a browser on this branch before anything is merged or deployed. Branch
`feat/multi-page-split`, commit `5c51d09`.

- [x] W1: the branch serves everything — `.venv/bin/python run.py` on loopback answers 200 for `/`,
      `/biography/`, `/portfolio/`, `/videos/`, `/videos/he-forgot-he-got-shot/`, and `/contact/`, and
      `.venv/bin/python build_static_site.py` writes six pages plus assets without errors.
- [C] W2: the user reviews the local pages — a dev server on this branch is running at
      `http://127.0.0.1:8131/` (ports 5000 and 5001 are held by other projects on this machine). Open `/`, then
      each page, at desktop and mobile widths, and report problems. The admin preview is at
      `/admin/preview` behind `admin`/`admin`. Question: is the split, the landing-page summary, and the video
      page approved as built? Recommended: review the video page against a real Google Rich Results Test run
      before approving.
- [ ] W3: fix whatever the review found — each finding becomes its own work item under `T8`, `T9`, or `T10`,
      fixed and verified, never patched silently in the review commit.
- [C] W4: approve the merge — question: merge `feat/multi-page-split` into `main` now, which deploys on
      push? Recommended: merge only after `W2` and `W3` are clear, then run the live checks from
      `docs/deployment.md` and record them in `DONE.md`.

## Deferred and blocked

- [B] T9/W8: run the watch page through Google's Rich Results Test and record the result; blocked by the tool being browser-only on this machine; unblocks when someone pastes `build/videos/he-forgot-he-got-shot/index.html` into the *Code* tab of <https://search.google.com/test/rich-results>. The page's own test already asserts the required properties parse, so this is confirmation against Google's validator, not diagnosis.
- [B] T10/W2, T10/W4: the browser review and the merge decision; blocked by the user being at the keyboard; unblocks when the pages have been looked at.
