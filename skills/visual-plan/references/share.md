# Sharing a page: three ways

All paths are relative to the skill folder. On Windows call Python scripts with `python`, on macOS/Linux with `python3`.

## Decision order

0. The user's or machine's own rule that fixes the method comes first.
1. Tailscale link: `scripts/share-https --can` exits 0.
2. Page viewer ("artifact"): `--can` exits 3 AND you have a tool that shows an HTML page to the user.
3. Plain html file.

"Not available" (exit 3) is different from "installed but failing" (exit 1). On exit 1, tell the user what failed (the message is printed) instead of quietly switching to another way.

## 1. Tailscale link (https inside your tailnet)

Why https: phone browsers block the clipboard on `http://100.x` addresses, so the "Copy result" button would fail. `tailscale serve` gives a real https address.

```
python3 scripts/share-https --can                       # exit 0 ok · 3 not available · 1 installed but broken (starts nothing)
python3 scripts/share-https <page folder> --name plan --min 240
python3 scripts/share-https --rm plan-1a2b3c4d5e6f      # remove one page (a folder name, never a path)
python3 scripts/share-https --ensure                    # make sure server and tailscale serve are up
python3 scripts/share-https --off                       # undo it: remove our serve entry (only if it is ours) and stop our local server
```

- First use on a machine turns on a local server and a `tailscale serve` entry on https port 443 that stay until `--off`. If port 443 root is already used by something else the script exits with code 4 and touches nothing. If `tailscale serve status` cannot be read, it stops (it cannot rule out funnel).
- Only a page folder is accepted: it must contain `index.html`, must not contain `.git`, and must not be the home folder or above.
- The share root should be a dedicated folder (default `~/share`; created with mode 700 only if it did not exist, an existing folder keeps its permissions and only the shared sub-folders are 700): only sub-folders created by this script (they carry `.shared-at`) and not yet expired (`.expires-at`) are served; loose files in the root are a 404. `--min` takes 1 to 240.
- The page folder is copied into the share root (default `~/share`) under `<name>-<random>`; the random part is the only secret, so do not paste links where strangers can read them.
- Dotfiles and dot-folders (`.git`, `.env`, ...) and symlinks are not copied. The server never lists folders and never serves dotfiles or anything outside the root.
- `--min` is capped at 240 minutes; the page is deleted then (a background process; also swept the next time the server starts). A file `.shared-at` with the creation time is written into each shared folder so an outside cleaner can measure the age.
- Settings by environment variable (defaults in brackets): `VP_SHARE_ROOT` [~/share], `VP_SHARE_PORT` [8890], `VP_SHARE_MAX_MIN` [240], `VP_SHARE_MARK` [.shared-at], `VP_SHARE_LOG` [~/share-server.log], `VP_TAILSCALE` [auto-detected binary].
- The server listens on 127.0.0.1 only. **Never use `tailscale funnel` for these pages**; the script refuses to run if funnel is on.
- Optional: with Pillow installed, big PNGs also get a lossless WebP twin that the server sends instead (smaller on slow links).

Phone check before handing out the link (needs Node and a Playwright install):

```
node scripts/copy-check.mjs <https address> [path to the playwright package]
```

It opens the page at 390px width with touch, taps "Copy result", reads the clipboard and reports PASS or FAIL (also fails on sideways overflow).

## 2. Page viewer / artifact

Pages here cannot carry a folder, so make one self-contained file first:

```
python3 scripts/onefile.py <page folder> -o /path/to/page.onefile.html
```

It writes the images (and local css/js) into the html as data URLs and reports anything it could not inline. Remote references are left as they are and listed. Over 5 MB it warns: shrink the pictures and run again (viewers usually cap a file at around 20 MB, but big pages are slow on phones).

Then show that one file with the viewer tool you actually have. Do not search for tools that are not in your tool list.

The copy button works in the viewer in our headless tests, and if the clipboard is blocked the result stays selected in a text box (long-press to copy). If even that is impossible, tell the user to answer in words.

## 3. Plain file

Give the single html file from `onefile.py` and say: "Download it and open it in a browser."
