#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
শব্দকোষ — Install Helper
=========================
Chrome থেকে সরাসরি ইনস্টল করার জন্য অ্যাপটি লোকাল ঠিকানায় (http://localhost:8081)
চালু করে নিজে থেকেই Chrome খুলে দেয়। তারপর Chrome-এর ⋮ (তিন ডট) → Install।

ব্যবহার:
    python3 INSTALL-ME.py           # নিজে থেকে সব করে
    python3 INSTALL-ME.py 9000      # অন্য পোর্টে

কোনো ইন্টারনেট বা Netlify লাগে না। পুরোটাই আপনার কম্পিউটারে।
"""
import http.server, functools, socketserver, os, sys, threading, webbrowser, socket

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8081

# ---------- port খালি কি না দেখি ----------
def port_free(p):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.4)
        return s.connect_ex(('127.0.0.1', p)) != 0

while not port_free(PORT) and PORT < 8090:
    print(f'  পোর্ট {PORT} ব্যস্ত, {PORT+1} চেষ্টা করছি…')
    PORT += 1

class Handler(http.server.SimpleHTTPRequestHandler):
    def guess_type(self, path):
        if path.endswith('.webmanifest'): return 'application/manifest+json'
        if path.endswith('.js'): return 'text/javascript'
        if path.endswith('.html'): return 'text/html; charset=utf-8'
        return super().guess_type(path)
    def end_headers(self):
        # service worker ও manifest সবসময় তাজা থাকুক
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()
    def log_message(self, *a):
        pass

Handler = functools.partial(Handler, directory=ROOT)
socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT), Handler)

url = f'http://localhost:{PORT}/index.html'
print()
print('  ┌──────────────────────────────────────────────────────┐')
print('  │  শব্দকোষ — বাংলা  ·  ইনস্টল হেল্পার চালু হয়েছে       │')
print('  └──────────────────────────────────────────────────────┘')
print(f'  অ্যাপের ঠিকানা : {url}')
print()
print('  ⬇  Chrome-এ ইনস্টল করার ধাপ:')
print('     ১) Chrome খুলুন (নিজে থেকেই খুলবে)')
print('     ২) উপরে ডান দিকে ⋮ (তিন ডট) ক্লিক করুন')
print('     ৩) "Cast, save and share" → "Install page as app…"')
print('        অথবা ঠিকানা বারের ডান পাশের ⊕ / ⬇ আইকনে ক্লিক করুন')
print('     ৪) "Install" চাপুন → ডেস্কটপ/হোম স্ক্রিনে আইকন তৈরি হবে')
print()
print('  ✓ ইন্টারনেট বা Netlify কিছুই লাগবে না — পুরোটাই আপনার কম্পিউটারে।')
print('  ⏹  বন্ধ করতে: এই উইন্ডোতে Ctrl+C চাপুন (অফলাইন ক্যাশ তৈরি হলে অ্যাপ চলতে পারে; প্রয়োজন হলে আবার চালু করুন)।')
print()

threading.Timer(1.2, lambda: webbrowser.open(url)).start()
try:
    httpd.serve_forever()
except KeyboardInterrupt:
    print('\n  সার্ভার বন্ধ হলো। প্রয়োজন হলে অ্যাপ ব্যবহারের আগে এই হেল্পার আবার চালু করুন।')
