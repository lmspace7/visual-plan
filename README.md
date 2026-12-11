# visual-plan

[한국어](README.ko.md)

A skill that turns plans, design docs and result reports into visual HTML pages (screenshots side by side, diagrams, number bars, decision cards, pick cards) and hands them over as a link. The reader ticks choices on the page and copies the result back into the chat.

This is a different project from the `visual-plan` skill by Builder.io (see Credits below); only the idea is shared.

It is written to work in several places with the same page-making part and a different "share" step at the end:

1. Tailscale https link (when Tailscale is available)
2. A page viewer / artifact (when the chat tool has one)
3. A single html file

## Use it

**Claude Code**: copy or link the folder `skills/visual-plan` to `~/.claude/skills/visual-plan` (or a project's `.claude/skills/`). Ask for a "visual plan", a "design doc", or "give me a link / share via tailscale".

**claude.ai / other apps with skill upload**: run `tools/pack.sh`, then upload `dist/visual-plan.zip` (the zip has the folder `visual-plan/` at its top, as the upload format requires). Code execution must be on if you want the scripts. Re-upload after every change; nothing syncs automatically.

**Just the template**: open `skills/visual-plan/template/page.html`, copy it, fill in the blocks. Everything is plain HTML and CSS; the "Copy result" button is built in.

## What is inside

```
skills/visual-plan/        the skill (folder name = skill name = zip root)
  SKILL.md                 when to use, principles, blocks, steps, how to choose the share method
  template/page.html       the page template with the copy button
  references/share.md      the three sharing ways in detail
  references/diagram.md    diagrams with or without a diagram skill
  scripts/share-https      share a folder as a Tailscale https link (Python standard library only)
  scripts/share_server.py  its static server (127.0.0.1 only, no folder listing, no dotfiles)
  scripts/onefile.py       page folder to one self-contained html file
  scripts/copy-check.mjs   phone-width check of the copy button (Playwright)
tools/pack.sh              build dist/visual-plan.zip
tools/leak-check.sh        scan for personal traces before committing or publishing
```

## share-https in short

```
python3 skills/visual-plan/scripts/share-https --can            # 0 ok, 3 not available, 1 installed but broken
python3 skills/visual-plan/scripts/share-https ./page --name plan --min 240
python3 skills/visual-plan/scripts/share-https --rm plan-1a2b3c4d5e6f
```

Defaults: share root `~/share`, port 8890, at most 240 minutes. Change them with `VP_SHARE_ROOT`, `VP_SHARE_PORT`, `VP_SHARE_MAX_MIN`, `VP_SHARE_MARK`, `VP_SHARE_LOG`, `VP_TAILSCALE`. Details are in `skills/visual-plan/references/share.md`.

## Things to know

- This is a personal tool. Issues and requests may not get an answer.
- `share-https` creates addresses that open only inside your tailnet. **Do not open them to the internet with `tailscale funnel`** (the script refuses when funnel is on). Anyone in the tailnet who knows a page's address can read it; the random part of the folder name is the only secret, and folder listings are turned off.
- The first share turns on a local server and a `tailscale serve` entry (https port 443) that stay on until `share-https --off`. The script stops without changing anything if 443 is already used by another service.
- Pages delete themselves after the time you set (a background process). If the machine reboots, the sweep runs the next time the server is started; there is no other cleaner, so on a machine you do not maintain, remove old pages yourself with `--rm`.
- Tailscale is a separate product you install and log in to yourself; it has no relation to this repository.

## Credits

- Idea: the `visual-plan` and `visual-recap` skills by Builder.io (https://github.com/BuilderIO/skills, MIT, Copyright (c) 2026 Builder.io). The thought "show the plan as a page to look at instead of text" comes from there. This repository was written from scratch and contains none of their code, text or hosting.
- Optional companion: `diagram-design` (https://github.com/cathrynlavery/diagram-design, MIT, Copyright (c) 2025 Cathryn Lavery). If it is installed, the skill uses it for diagrams. It is not included here; get it from the original repository.
- Tailscale `serve` is used for sharing. See `THIRD_PARTY.md`.

## License

MIT, see `LICENSE`.
