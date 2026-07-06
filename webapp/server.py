# -*- coding: utf-8 -*-
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.engine import analyze, products, origins, cities

STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_GET(self):
        p = urlparse(self.path)
        if p.path == "/api/meta":
            self._json({"products": products(), "origins": origins(), "cities": cities()})
        elif p.path == "/api/analyze":
            q = parse_qs(p.query)
            try:
                product = q.get("product", ["西瓜"])[0]
                origin  = q.get("origin",  [origins()[0]])[0]
                city    = q.get("city",    [cities()[0]])[0]
                self._json(analyze(product, origin, city))
            except Exception as e:
                self._json({"error": str(e)}, 400)
        else:
            fname = "index.html" if p.path in ("/", "") else p.path.lstrip("/")
            fpath = os.path.join(STATIC, fname)
            if os.path.isfile(fpath):
                ct = ("text/css" if fname.endswith(".css") else
                      "application/javascript" if fname.endswith(".js") else "text/html")
                with open(fpath, "rb") as f:
                    data = f.read()
                self.send_response(200)
                self.send_header("Content-Type", ct + "; charset=utf-8")
                self.end_headers()
                self.wfile.write(data)
            else:
                self.send_response(404); self.end_headers()

    def _json(self, obj, code=200):
        data = json.dumps(obj, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8080)
    args = ap.parse_args()
    print(f"produce-chain webapp → http://localhost:{args.port}")
    HTTPServer(("", args.port), Handler).serve_forever()
