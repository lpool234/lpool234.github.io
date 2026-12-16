#!/usr/bin/env python3
"""Lokaler Entwicklungsserver ohne Browser-Caching.

Ausführen:  python serve.py [port]     (Standard: 8471)

Dient dasselbe wie `python -m http.server`, sendet aber Cache-Control-
Header, damit Änderungen im Vibe-Browser sofort sichtbar sind.
"""

import http.server
import socketserver
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8471


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True


if __name__ == "__main__":
    with Server(("", PORT), NoCacheHandler) as httpd:
        print(f"Serving on http://localhost:{PORT} (no-cache)")
        httpd.serve_forever()
