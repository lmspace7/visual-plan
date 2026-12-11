#!/usr/bin/env python3
"""onefile.py: turn a page folder (index.html + img/ ...) into ONE self-contained html file.

For places that cannot carry a folder (an artifact viewer, an email, a plain file hand-off).
  python3 onefile.py <page folder or index.html> [-o out.html] [--limit-mb 5]

Inlines local <img src>, <source src>, <video poster>, <link rel=stylesheet>, <script src> and CSS url(...)
as data: URLs / inline blocks. Remote (http/https) references are left alone and reported.
Prints a summary to stderr; exit code 0 when no local reference is left, 2 when something stayed external or missing.
Warns when the result is larger than the limit (default 5 MB): shrink the pictures and run again.
"""
import argparse, base64, mimetypes, os, re, sys
from urllib.parse import unquote

mimetypes.add_type("image/webp", ".webp")
mimetypes.add_type("image/svg+xml", ".svg")

ATTR = re.compile(r'''(?P<pre>\b(?:src|poster)\s*=\s*)(?P<q>["'])(?P<u>.*?)(?P=q)''', re.I | re.S)
LINK_CSS = re.compile(r'<link\b[^>]*?\brel\s*=\s*["\']?stylesheet["\']?[^>]*?>', re.I | re.S)
HREF = re.compile(r'''\bhref\s*=\s*(["'])(.*?)\1''', re.I | re.S)
SCRIPT_SRC = re.compile(r'<script\b([^>]*?)\bsrc\s*=\s*(["\'])(.*?)\2([^>]*)>\s*</script>', re.I | re.S)
CSS_URL = re.compile(r'url\(\s*(["\']?)(.*?)\1\s*\)', re.I)


def is_remote(u):
    return bool(re.match(r'^(?:[a-z][a-z0-9+.-]*:)?//', u, re.I)) or u.lower().startswith(("http:", "https:"))


def is_skip(u):
    return not u or u.startswith("#") or u.lower().startswith(("data:", "blob:", "about:", "javascript:", "mailto:"))


class Ctx:
    def __init__(self, base):
        self.base = base
        self.inlined = 0
        self.remote = []
        self.missing = []

    def path(self, u):
        u = unquote(u.split("#")[0].split("?")[0])
        p = os.path.realpath(os.path.join(self.base, u))
        if not (p == self.base or p.startswith(self.base + os.sep)):
            return None  # never read outside the page folder
        return p if os.path.isfile(p) else None

    def data_url(self, u):
        if is_skip(u):
            return None
        if is_remote(u):
            self.remote.append(u)
            return None
        p = self.path(u)
        if not p:
            self.missing.append(u)
            return None
        mime = mimetypes.guess_type(p)[0] or "application/octet-stream"
        with open(p, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        self.inlined += 1
        return f"data:{mime};base64,{b64}"

    def text(self, u):
        if is_skip(u) or is_remote(u):
            if is_remote(u):
                self.remote.append(u)
            return None
        p = self.path(u)
        if not p:
            self.missing.append(u)
            return None
        self.inlined += 1
        with open(p, encoding="utf-8") as f:
            return f.read()


def css_inline(css, ctx):
    def rep(m):
        d = ctx.data_url(m.group(2))
        return f"url({m.group(1)}{d}{m.group(1)})" if d else m.group(0)
    return CSS_URL.sub(rep, css)


def convert(html, ctx):
    def link(m):
        h = HREF.search(m.group(0))
        css = ctx.text(h.group(2)) if h else None
        return f"<style>{css_inline(css, ctx)}</style>" if css is not None else m.group(0)
    html = LINK_CSS.sub(link, html)

    def script(m):
        js = ctx.text(m.group(3))
        if js is None:
            return m.group(0)
        attrs = (m.group(1) + m.group(4)).strip()
        return f"<script {attrs}>{js.replace('</script', '<' + chr(92) + '/script')}</script>" if attrs else f"<script>{js.replace('</script', '<' + chr(92) + '/script')}</script>"
    html = SCRIPT_SRC.sub(script, html)

    def attr(m):
        d = ctx.data_url(m.group("u"))
        return f"{m.group('pre')}{m.group('q')}{d}{m.group('q')}" if d else m.group(0)
    html = ATTR.sub(attr, html)
    html = re.sub(r'<style\b[^>]*>.*?</style>', lambda m: css_inline(m.group(0), ctx), html, flags=re.S | re.I)
    html = re.sub(r'\bstyle\s*=\s*"[^"]*"', lambda m: css_inline(m.group(0), ctx), html, flags=re.I)
    return html


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", help="page folder (with index.html) or an html file")
    ap.add_argument("-o", "--out", help="output file (default: <folder>/onefile.html or <name>.onefile.html next to the input)")
    ap.add_argument("--limit-mb", type=float, default=5.0)
    a = ap.parse_args()
    src = os.path.abspath(a.src)
    if os.path.isdir(src):
        base, html_path = src, os.path.join(src, "index.html")
    else:
        base, html_path = os.path.dirname(src), src
    if not os.path.isfile(html_path):
        sys.exit("error: no html file at " + html_path)
    out = a.out or (os.path.join(base, "onefile.html") if os.path.isdir(src) else os.path.splitext(src)[0] + ".onefile.html")
    ctx = Ctx(os.path.realpath(base))
    with open(html_path, encoding="utf-8") as f:
        result = convert(f.read(), ctx)
    with open(out, "w", encoding="utf-8") as f:
        f.write(result)
    mb = os.path.getsize(out) / 1e6
    print(f"wrote {out}  ({mb:.2f} MB, {ctx.inlined} files inlined, {len(ctx.remote)} remote left, {len(ctx.missing)} missing)", file=sys.stderr)
    for u in sorted(set(ctx.remote)):
        print("  remote (kept as is):", u, file=sys.stderr)
    for u in sorted(set(ctx.missing)):
        print("  MISSING:", u, file=sys.stderr)
    if mb > a.limit_mb:
        print(f"  warning: {mb:.1f} MB is over the {a.limit_mb:g} MB limit. Shrink the pictures (smaller size or JPEG/WebP) and run again.", file=sys.stderr)
    sys.exit(0 if not ctx.remote and not ctx.missing else 2)


if __name__ == "__main__":
    main()
