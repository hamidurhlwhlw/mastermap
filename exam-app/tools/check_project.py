#!/usr/bin/env python3
"""Pre-build checks for the offline app. Runs in CI and locally before assembleDebug."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT/'app/src/main/assets'
DATA = ASSETS/'data'
problems, notes = [], []

required = ['index.html', 'app.js', 'app.css', 'fonts/NotoSansBengali.ttf']
for f in required:
    if not (ASSETS/f).exists():
        problems.append(f'অনুপস্থিত অ্যাসেট: {f}')

for f in ['meta', 'questions', 'words', 'posts', 'exams', 'taxonomy', 'banks', 'appearances',
          'book-shekor', 'book-mp3', 'question-candidates']:
    p = DATA/f'{f}.json'
    if not p.exists():
        problems.append(f'অনুপস্থিত ডেটা: {f}.json')
        continue
    try:
        json.loads(p.read_text('utf-8'))
    except Exception as e:
        problems.append(f'ভাঙা JSON {f}.json: {e}')

manifest = (ROOT/'app/src/main/AndroidManifest.xml').read_text('utf-8')
if 'android.permission.INTERNET' in manifest:
    problems.append('ম্যানিফেস্টে INTERNET অনুমতি আছে — অফলাইন শর্ত ভাঙে')
if 'android:usesCleartextTraffic="false"' not in manifest:
    notes.append('cleartext নিষিদ্ধ করা নেই')

js = (ASSETS/'app.js').read_text('utf-8')
for bad in ['http://', 'https://']:
    hits = [l for l in js.splitlines() if bad in l and 'appassets.androidplatform.net' not in l]
    for h in hits:
        # Source links inside data are fine; hard-coded fetches are not.
        if 'fetch(' in h:
            problems.append(f'app.js-এ নেটওয়ার্ক fetch: {h.strip()[:80]}')

meta = json.loads((DATA/'meta.json').read_text('utf-8'))
counts = meta['counts']
if counts['pagesTotal'] != 963:
    problems.append(f'পৃষ্ঠা-সংখ্যা ৯৬৩ নয়: {counts["pagesTotal"]}')
if counts['pagesWithOcr'] > counts['pagesTotal']:
    problems.append('OCR পৃষ্ঠা মোট পৃষ্ঠার চেয়ে বেশি')
if counts['pagesReviewed'] > counts['pagesWithOcr']:
    problems.append('যাচাইকৃত পৃষ্ঠা OCR পৃষ্ঠার চেয়ে বেশি হতে পারে না')

gradle = (ROOT/'app/build.gradle').read_text('utf-8')
if 'minSdk 23' not in gradle:
    notes.append('minSdk ২৩ নয়')

print(json.dumps({'ok': not problems, 'problems': problems, 'notes': notes,
                  'counts': counts,
                  'dataBytes': sum(p.stat().st_size for p in DATA.glob('*.json'))},
                 ensure_ascii=False, indent=1))
sys.exit(1 if problems else 0)
