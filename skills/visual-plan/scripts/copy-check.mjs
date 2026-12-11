// Phone check for the "Copy result" button of a visual-plan page. Run it before handing out a link.
// Usage: node copy-check.mjs <url or file:// url> [path to the playwright package]
//   If playwright is not installed globally, pass the folder of any installed playwright package as the 2nd argument.
// Opens the page in a 390px-wide touch viewport (headless, muted), taps the button, then reads the clipboard.
// Passes when the button reported success (data-state="ok" on #pick-copy-msg), the result text box has text,
// and the page does not scroll sideways. Exit code 0 = pass, 1 = fail.
import { createRequire } from 'module';
const [url, pw] = process.argv.slice(2);
if (!url) { console.error('usage: node copy-check.mjs <url> [playwright path]'); process.exit(2); }
const req = createRequire(import.meta.url);
const { chromium } = req(pw || 'playwright');

// If the browser build playwright wants is missing, fall back to any other installed Chromium build.
async function launch() {
  try { return await chromium.launch({ args: ['--mute-audio'] }); }
  catch (e) {
    const { existsSync, readdirSync } = await import('fs');
    const { join } = await import('path');
    const home = process.env.HOME || process.env.USERPROFILE || '';
    const cache = process.env.PLAYWRIGHT_BROWSERS_PATH || (process.platform === 'darwin' ? join(home, 'Library/Caches/ms-playwright') : process.platform === 'win32' ? join(home, 'AppData/Local/ms-playwright') : join(home, '.cache/ms-playwright'));
    const sub = process.platform === 'darwin' ? ['chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing', 'chrome-mac/Chromium.app/Contents/MacOS/Chromium'] : process.platform === 'win32' ? ['chrome-win64/chrome.exe', 'chrome-win/chrome.exe'] : ['chrome-linux64/chrome', 'chrome-linux/chrome'];
    const dirs = existsSync(cache) ? readdirSync(cache).filter(d => /^chromium-\d+$/.test(d)).sort().reverse() : [];
    for (const d of dirs) for (const s of sub) { const exe = join(cache, d, s); if (existsSync(exe)) { console.error(`default browser build missing, using ${d}`); return chromium.launch({ args: ['--mute-audio'], executablePath: exe }); } }
    throw e;
  }
}

const b = await launch();
const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, permissions: ['clipboard-read', 'clipboard-write'] });
const p = await ctx.newPage();
await p.goto(url);
const btn = p.locator('#pick-copy-btn');
await btn.scrollIntoViewIfNeeded();
await btn.tap();
await p.waitForTimeout(500);
const state = await p.locator('#pick-copy-msg').getAttribute('data-state').catch(() => null);
const msg = await p.locator('#pick-copy-msg').textContent().catch(() => '');
let clip = '';
try { clip = await p.evaluate(() => navigator.clipboard ? navigator.clipboard.readText() : ''); } catch (e) { clip = '(clipboard read failed: ' + e.message + ')'; }
const box = await p.locator('#pick-copy-text').inputValue().catch(() => '');
const overflow = await p.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
console.log('message:', msg);
console.log('state:', state);
console.log('text box length:', box.length);
console.log('clipboard starts with:', String(clip).slice(0, 80));
console.log('sideways overflow (px):', overflow);
const ok = state === 'ok' && box.length > 0 && overflow <= 0;
console.log(ok ? 'PASS' : 'FAIL');
await b.close();
process.exit(ok ? 0 : 1);
