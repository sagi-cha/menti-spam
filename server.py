import http.server, json, urllib.request, urllib.error, os
from urllib.parse import urlparse, parse_qs

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path == "/proxy":
            q = urlparse(self.path); params = parse_qs(q.query)
            target = params.get("u", [""])[0]
            if not target.startswith("https://www.menti.com/"):
                self.send_response(403); self.end_headers(); return
            req = urllib.request.Request(target, headers={
                "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
                "Accept": "application/json",
            })
            try:
                with urllib.request.urlopen(req, timeout=20) as r:
                    data = r.read()
                    self.send_response(r.status)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.end_headers(); self.wfile.write(data)
            except urllib.error.HTTPError as e:
                data = e.read()
                self.send_response(e.code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers(); self.wfile.write(data)
            except Exception as e:
                body = json.dumps({"error": str(e)}).encode()
                self.send_response(502); self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*"); self.end_headers(); self.wfile.write(body)
            return
        if self.path == "/" or self.path == "/index.html":
            with open(os.path.join(os.path.dirname(__file__), "index.html"), "rb") as f:
                data = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers(); self.wfile.write(data)
            return
        self.send_response(404); self.end_headers()
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.end_headers()
    def do_POST(self):
        if self.path == "/proxy":
            length = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(length) if length else b"{}"
            try: payload = json.loads(raw.decode())
            except: payload = {}
            target = payload.get("url", "")
            if not target.startswith("https://www.menti.com/"):
                self.send_response(403); self.end_headers(); return
            method = payload.get("method", "POST")
            headers = payload.get("headers", {})
            body = payload.get("body")
            data = json.dumps(body).encode() if body is not None else None
            req_headers = {
                "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
                "Content-Type": "application/json",
                "Accept": "application/json",
            }
            for k, v in headers.items():
                if k.lower() in ("x-identifier", "mmjs-build-version"):
                    req_headers[k] = v
            req = urllib.request.Request(target, data=data, method=method, headers=req_headers)
            cookie = payload.get("cookie", "")
            if cookie:
                req.add_header("Cookie", cookie)
            def get_cookies(hdrs):
                if not hdrs: return []
                try: return hdrs.get_all("Set-Cookie") or []
                except Exception:
                    v = hdrs.get("Set-Cookie")
                    return [v] if v else []
            try:
                with urllib.request.urlopen(req, timeout=20) as r:
                    resp_data = r.read()
                    cookies = get_cookies(r.headers)
                    out = {"status": r.status, "body": resp_data.decode(errors="replace"), "cookies": cookies}
            except urllib.error.HTTPError as e:
                resp_data = e.read()
                cookies = get_cookies(e.headers)
                out = {"status": e.code, "body": resp_data.decode(errors="replace"), "cookies": cookies}
            except Exception as e:
                out = {"status": 502, "body": str(e), "cookies": []}
            body_bytes = json.dumps(out).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", str(len(body_bytes)))
            self.end_headers(); self.wfile.write(body_bytes)
            return
        self.send_response(404); self.end_headers()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    http.server.ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()
