# TODO

Current focus: nothing open. The only remaining item is `T16/W6` in the register: the browser-only social-card
debugger pass.

Markers in use: `[ ]` open, `[A]` active, `[B]` blocked, `[C]` decision needed, `[D]` deferred,
`[x]` done with the proving command.

## Deferred and blocked

- [B] T16/W6: paste the six live URLs into the Facebook Sharing Debugger, the LinkedIn Post Inspector, and the X card validator, and record what each reports; blocked by all three being browser-only; unblocks when someone runs them and posts the output. The crawler-side equivalent already passed: fetched as `facebookexternalhit/1.1`, every page returns 200 with `og:image` at 1200×630 (or 1280×720 on watch pages), served as `image/jpeg`, 77–171 KB, and each `og:url` is canonical.
