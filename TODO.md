# TODO

Current focus: `T10/W2` — two review rounds are implemented (`W5`-`W9`) and waiting for the next look on
`feat/multi-page-split`. Netlify only builds `main`, so nothing here can reach production before the merge in
`T10`.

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
- [x] W3: review findings logged as their own items (`W5`-`W7`) instead of being patched silently.
- [x] W5: move the portrait from the biography page into the landing hero — `test_landing_hero_shows_the_portrait`
      asserts `class="hero-image"` and the image path on `/` and neither on `/biography/`.
- [x] W6: list every inventoried YouTube video on the video page — `videos.json` now holds 54 records
      (53 from `research/content/youtube_video_inventory.csv` plus the featured Kill Tony clip), `/videos/`
      groups them by channel, and `test_videos_index_lists_every_video` counts one link per record.
- [x] W7: keep the comedy channel links on the `Comedy` section of `/portfolio/` — all four
      (`@ShobbyComedy`, `@BobbyLudlam-ql9ed`, `@bobbyludlam2475`, `@blu301`) still render once each.
- [x] W8: order the video page by channel recency — the channel groups sort by their newest video date,
      so `/videos/` now reads ShobbyComedy (20 Sep 2024), BobbyLudlam-ql9ed (9 Sep 2023), blu301 (20 Feb 2023),
      bobbyludlam2475 (20 Feb 2021); `test_video_groups_put_the_newest_channel_first` holds the order.
- [x] W9: crop the hero image to the face and mohawk and enlarge it — after a second pass the crop is
      220×280 at +635+350, scaled 4× to 880×1120 (`hero-portrait.jpg`), `.hero-image` is 32rem, and
      `test_landing_hero_shows_the_portrait` asserts the crop and its alt text.
- [C] W4: approve the merge — question: merge `feat/multi-page-split` into `main` now, which deploys on
      push? Recommended: merge only after `W2` and `W3` are clear, then run the live checks from
      `docs/deployment.md` and record them in `DONE.md`.

## Deferred and blocked

- [B] T10/W2, T10/W4: the browser review and the merge decision; blocked by the user being at the keyboard; unblocks when the pages have been looked at.
