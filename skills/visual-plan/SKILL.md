---
name: visual-plan
description: "Turn plans, design docs, reports into visual HTML pages and share a link. Triggers: visual plan, design doc, give me a link, share via tailscale, 그림계획, 기획서, 설계서, 구조안, 테일스케일로 줘, 링크로 줘, 페이지로 줘"
license: MIT
compatibility: "Needs a browser to view. Optional: Tailscale + Python 3 for https links, Node + Playwright for the phone check."
---

# visual-plan

Give the user a plan, design or report as a page to look at (screenshots side by side, diagrams, number bars, decision cards), not as a wall of text. The page is the approval gate: the user reads it, ticks choices, and answers.

Files of this skill are referenced relative to the skill folder (`${CLAUDE_SKILL_DIR}` in Claude Code): `template/page.html`, `scripts/*`, `references/*`.

**If the user's own rules or the machine's rules already fix how to share (for example "links via Tailscale only"), those come first.**
**Write the page text in the user's language** (a Korean-speaking user gets a Korean page; set `lang` on `<html>` and translate the `STR` object at the bottom of the template).

## 1. When to use

- **Plan** (before building): design docs, proposals, architecture options, work plans, comparing several options. Do not change code or data before the user says yes. The planning phase is read-only.
- **Result report** (after building): what changed, shown as real before/after screens, numbers, and a map of changed files. In the chat itself give only three lines of conclusion plus the link.
- Do not use for: answers that fit in a line or two, yes/no questions, work with a single step.

## 2. Principles

1. **The page is the approval gate.** Do not dump the plan into chat. Give the link; the page's "To decide" block is the question. Do not also ask "shall I proceed?".
2. **Pictures you choose between get their checkbox right under the picture** (pick cards). Never pile all pictures on top and the options at the bottom; people would have to remember every picture. One option = one card (picture or video + checkbox + note). The bottom "To decide" block is only for questions without pictures (scope, order, yes/no).
3. **Hard-to-reverse decisions first.** Storage format, public IDs, data structure, money, accounts, release targets: put them at the top, and split "in this round / deferred".
4. **No filler, no one-step plans.** Cards, tables-as-cards and pictures instead of paragraphs. One idea per card, two lines at most for the explanation.
5. **The page must stand alone.** Describe the current proposal, not the edit history ("changed from last time"). When versions pile up, put the newest on top with one "changed since previous" line and fold the old ones.
6. **Ambiguous words get number examples side by side.** "0.8x" becomes the same screen at 1.0 | 0.8; "font 11 to 8.8" becomes a size sample.
7. **Anything about a screen uses real screenshots**, not hand drawings or descriptions. Show now | after (or mock-up) at the same size. If other device sizes matter, show widths 360, 390 and 412.
8. **"Done" is a number from a tool**, shown as bars or counts. Look at the screenshots yourself before sending.
9. Light background, readable at 390px width with no sideways scroll. Use vertical cards instead of wide tables (tables break on phones).

## 3. Blocks (all in `template/page.html`; keep only what you need)

| Block | Use |
|---|---|
| Header (one-line conclusion + key number chips) | top of every page |
| Decision card | hard-to-reverse decisions and things already decided: number + bold line + grey example |
| Before/after (pair) | now | after, 1.0 | 0.8, option A | option B |
| Diagram | flow, structure, order, state, timeline, quadrant. See `references/diagram.md` |
| Number bars | check results, before/after numbers, cost, time |
| Steps | stages and where we are (done / now / todo) |
| File map | files and folders that change (new / changed / removed) |
| In this round / deferred | scope in two boxes |
| Pick cards | choosing between pictures or videos: a card per option with the checkbox just under the picture, several ticks allowed (mixing), no radio buttons; show one option's scenes stacked inside one card |
| To decide | questions without pictures: 2-4 questions, checkboxes + a note per question + "Copy result" |

## 4. Steps

1. **Research (read only):** read the code, notes, screens. If a screen is involved, take the "now" screenshot first (use that project's own capture tool). For industry practice, give a line or two with the source.
2. **Pick the skeleton.** Plan: header, decision cards, before/after, diagram, steps, in/deferred, to decide. Result report: header, before/after, number bars, file map, not done, next.
3. **Build the page:** copy `template/page.html` to a page folder as `index.html` and fill it in. Pictures go in `img/` next to it. Follow the project's own rules about where pages and captures may be stored.
4. **Record:** keep the same content as plain text in the project's docs if the project keeps such records (for search and history). Do not send that to the user.
5. **Check it yourself:** take a headless screenshot at 390px width and look at it: do all pictures load, is there sideways overflow, are words cut mid-word? If the page has a "Copy result" button run `node scripts/copy-check.mjs <url> [playwright path]` and look for PASS (see `references/share.md`).
6. **Share it** (section 5). The reply in chat is three lines of conclusion plus the link.
7. **Revisions:** when the user returns the copied result or notes, edit the same folder, share it again (same `--name` gives the same prefix), and update the "changed since previous" line. If the user cannot use the copy button, accept their choices in plain words.

## 5. Choosing how to share

Decide by what you can actually do, in this order. Details and commands are in `references/share.md`.

0. A rule from the user or machine that fixes the method wins.
1. **Tailscale link**: run `scripts/share-https --can` (use `python` on Windows). Exit 0 means ready: run `scripts/share-https <page folder> --name <name> --min 240` and give the printed https address.
2. **Artifact / page viewer**: if exit code is 3 (not available) and this conversation has a tool that displays an HTML page to the user, build one file with `scripts/onefile.py <page folder>` and show that file with the tool.
3. **Plain file**: if neither exists, hand over the single html file and say "download it and open it in a browser".

**First use on a machine needs consent.** The first Tailscale share turns things on that stay on: a local web server (127.0.0.1) and a `tailscale serve` entry that publishes it over https to the user's tailnet (every device in that tailnet can open a page whose address it knows). Before the first share on a machine, tell the user this in one or two lines, including how to turn it off (`scripts/share-https --off`), and get a yes. If the machine already serves something else on https port 443, the script stops with exit code 4 and changes nothing; report that and ask, do not work around it. If it is already set up by this script, just continue.

**Hand over a page folder only** (an `index.html` plus its `img/`), never a repository root or a home folder; the script refuses those.

Keep "not available" and "installed but broken" apart: when `--can` exits 1 (Tailscale present but failing) do not silently fall to option 2; tell the user what failed and ask. Do not call tools that are not in your tool list.

## 6. Handing the work to another worker (sub-agent)

When delegating a design doc or plan, put this in the instructions:

```
The result is two things: a visual page (HTML) and a plain-text record.
- Template: copy <skill folder>/template/page.html and fill only the blocks you need.
- If a screen is involved, put in real screenshots side by side (no hand drawings). For ambiguous words, show number examples side by side.
- No paragraphs; one idea per card, two lines max; hard-to-reverse decisions at the top.
- No sideways scroll at 390px width; light background; text in the user's language.
- Do not publish or send the page; the main agent checks it and shares it.
```

## 7. Do not

- Give a plan as chat text or as a link to a markdown file.
- Say "the screen changes like this" without a screenshot, or "passed" without a number.
- Send a link without opening the page yourself first.
- Replace the pick cards with numbered lists in chat, popup question tools, or markdown checklists.
- Put the pictures on top and the checkboxes in a block at the bottom.
- Publish a page outside the user's own network or accounts (for example public funnels or public hosting) unless the user asks for exactly that.
