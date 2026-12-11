# Static file server used by share-https:  python share_server.py <port> <root folder> [marker file name, default .shared-at]
# Binds to 127.0.0.1 only; `tailscale serve` is what makes it reachable (inside your tailnet).
# What it does:
#   1. text files (js, css, html, json, svg, ...) are gzip-compressed when the browser accepts it (memory cache keyed by size+mtime)
#   2. files whose name carries a content hash (assets/...-ABCD1234.js) get a 1-year cache, everything else is no-cache with 304 support
#   3. HTTP/1.1 keep-alive; listen backlog 128 (dozens of images at once would otherwise give 502 behind tailscale serve)
#   4. a PNG with a sibling <file>.png.webp (made by share-https) is served as that lossless WebP
# Hardening: no directory listings (a folder without index.html is a 404), no dotfiles/dot-folders,
# nothing that resolves (symlinks) outside the root, and only sub-folders of the root that carry the share marker
# file (.shared-at) and are not expired (.expires-at) are served; loose files in the root are a 404.
import sys, os, re, gzip, shutil, time, functools, threading, http.server as h, email.utils, urllib.parse

COMPRESS = {'.js', '.mjs', '.css', '.html', '.htm', '.json', '.svg', '.txt', '.map', '.wasm', '.xml', '.webmanifest'}
HASHED = re.compile(r'[-.][A-Za-z0-9_]{8,}\.[a-z0-9]+$')
_cache, _lock = {}, threading.Lock()
MARK = sys.argv[3] if len(sys.argv) > 3 else '.shared-at'


class Handler(h.SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):  # keep the log file small
        pass

    def _forbidden(self):
        p = urllib.parse.unquote(self.path.partition('?')[0].partition('#')[0])
        if any(seg.startswith('.') for seg in p.split('/') if seg):
            return True
        real = os.path.realpath(self.translate_path(self.path))
        root = os.path.realpath(self.directory)
        first = next((seg for seg in p.split('/') if seg), None)
        if first is None:
            return True
        top = os.path.join(root, first)
        if os.path.islink(top) or not os.path.isfile(os.path.join(top, MARK)):
            return True
        try:
            if time.time() > float(open(os.path.join(top, '.expires-at')).read().strip()):
                return True
        except OSError:
            pass
        except ValueError:
            return True
        return not (real == root or real.startswith(root + os.sep))

    def list_directory(self, path):  # never list folders: the random folder name is the only secret
        self.send_error(404, 'Not found')
        return None

    def end_headers(self):
        p, _, q = self.path.partition('?')
        if (HASHED.search(p) and '/assets/' in p) or re.search(r'(^|&)v=', q):
            self.send_header('Cache-Control', 'public, max-age=31536000, immutable')  # hashed name or ?v= tag: URL changes when content changes
        else:
            self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def send_webp(self, path):
        st = os.stat(path + '.webp')
        self.send_response(200)
        self.send_header('Content-Type', 'image/webp')
        self.send_header('Vary', 'Accept')
        self.send_header('Content-Length', str(st.st_size))
        self.send_header('Last-Modified', self.date_time_string(st.st_mtime))
        self.end_headers()
        with open(path + '.webp', 'rb') as f:
            shutil.copyfileobj(f, self.wfile)

    def do_HEAD(self):
        if self._forbidden():
            return self.send_error(404, 'Not found')
        return super().do_HEAD()

    def do_GET(self):
        if self._forbidden():
            return self.send_error(404, 'Not found')
        path = self.translate_path(self.path)
        ext = os.path.splitext(path)[1].lower()
        acc = self.headers.get('Accept', '*/*')
        if ext == '.png' and os.path.isfile(path + '.webp') and ('image/webp' in acc or acc.strip() in ('*/*', '')):  # <img> sends image/webp, XHR sends */*
            return self.send_webp(path)
        if os.path.isdir(path) or ext not in COMPRESS or 'gzip' not in self.headers.get('Accept-Encoding', '') or not os.path.isfile(path):
            return super().do_GET()
        st = os.stat(path)
        ims = self.headers.get('If-Modified-Since')
        if ims:
            try:
                if int(st.st_mtime) <= email.utils.parsedate_to_datetime(ims).timestamp():
                    self.send_response(304); self.send_header('Content-Length', '0'); self.end_headers(); return
            except Exception:
                pass
        key = (path, st.st_size, int(st.st_mtime))
        with _lock:
            body = _cache.get(key)
        if body is None:
            with open(path, 'rb') as f:
                body = gzip.compress(f.read(), 6)
            with _lock:
                if sum(len(v) for v in _cache.values()) > 200_000_000:
                    _cache.clear()
                _cache[key] = body
        self.send_response(200)
        self.send_header('Content-Type', self.guess_type(path))
        self.send_header('Content-Encoding', 'gzip')
        self.send_header('Vary', 'Accept-Encoding')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Last-Modified', self.date_time_string(st.st_mtime))
        self.end_headers()
        self.wfile.write(body)


class Server(h.ThreadingHTTPServer):
    request_queue_size = 128
    daemon_threads = True


if __name__ == '__main__':
    Server(('127.0.0.1', int(sys.argv[1])), functools.partial(Handler, directory=sys.argv[2])).serve_forever()
