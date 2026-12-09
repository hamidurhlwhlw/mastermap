#!/usr/bin/env python3
"""দিবস মাস্টার — লোকাল সার্ভার। চালান: python3 start-server.py
তারপর Chrome-এ http://localhost:8000 খুলুন → ⊕ ইনস্টল বাটন আসবে।"""
import http.server, functools, socketserver, os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))

class Handler(http.server.SimpleHTTPRequestHandler):
    def guess_type(self, path):
        if path.endswith('.webmanifest'): return 'application/manifest+json'
        if path.endswith('.js'): return 'text/javascript'
        return super().guess_type(path)
    def log_message(self, *a): pass

Handler = functools.partial(Handler, directory=ROOT)
socketserver.TCPServer.allow_reuse_address = True
port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
print(f'দিবস মাস্টার চলছে: http://localhost:{port}  (বন্ধ করতে Ctrl+C)')
socketserver.TCPServer(('127.0.0.1', port), Handler).serve_forever()
