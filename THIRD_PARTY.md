# Third-party credits

This repository does not include source code or text from the projects below. They are listed for credit and so you know what else is involved.

| Project | How it relates | License |
|---|---|---|
| visual-plan / visual-recap by Builder.io, https://github.com/BuilderIO/skills | Source of the idea ("show the plan as a page to look at"). This repository was written independently and contains none of their code, text or hosting. | MIT, Copyright (c) 2026 Builder.io |
| diagram-design by Cathryn Lavery, https://github.com/cathrynlavery/diagram-design | Optional companion skill, used for diagrams if the user has installed it. Not copied or bundled here. | MIT, Copyright (c) 2025 Cathryn Lavery |
| Tailscale, https://tailscale.com | `scripts/share-https` calls the user's own `tailscale` command (`serve`, `status`). Installed and logged in separately. No relation to this repository. | Tailscale's own terms |
| Playwright, https://playwright.dev | Optional, used by `scripts/copy-check.mjs` if installed. Not bundled. | Apache-2.0 |
| Pillow, https://python-pillow.org | Optional, used by `share-https` to make WebP twins of big PNGs if installed. Not bundled. | HPND |

If a later review finds text that overlaps with the Builder.io skills closely enough to count as a substantial portion, their MIT license text will be added here in full.
