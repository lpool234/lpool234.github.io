#!/usr/bin/env python3
"""Lokaler Entwicklungsserver ohne Browser-Caching.

Ausführen:  python serve.py [port]     (Standard: 8471)

Dient dasselbe wie `python -m http.server`, sendet aber Cache-Control-
Header, damit Änderungen im Vibe-Browser sofort sichtbar sind.
"""

import http.server
import os
import posixpath
import socketserver
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8471

ROOT = os.path.dirname(os.path.abspath(__file__))
# Schwestern-Repos (siehe README «Related repositories»): lokal über
# /malinezimmermann.ch/ bzw. /jglu27.ch/ erreichbar, damit die Galerie-Karten
# auf sie verlinken können, ohne dass der Server im Parent-Verzeichnis laufen muss.
SIBLING_REPOS = ("malinezimmermann.ch", "jglu27.ch")


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        path = urllib.parse.unquote(urllib.parse.urlsplit(path).path)
        parts = [p for p in posixpath.normpath(path).split("/") if p and p not in (os.curdir, os.pardir)]
        if parts and parts[0] in SIBLING_REPOS:
            return os.path.join(ROOT, os.pardir, parts[0], *parts[1:])
        return super().translate_path(path)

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
