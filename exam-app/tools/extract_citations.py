#!/usr/bin/env python3
"""Extract exam citations printed in the books (e.g. [৪০তম বিসিএস], [সমাজসেবা অফিসার-০৬]).

These are *the book's own claims* about where a question appeared. The extraction is machine
output from OCR text, so it inherits OCR errors. Nothing here is evidence that an exam really
asked the question: that needs the original question paper.
"""
import json, re, sqlite3
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path('/home/user')
DB = ROOT/'book-transcription/book-work-in-progress.sqlite'
OUT = ROOT/'exam-app/app/src/main/assets/data/appearances.json'

BN = '০১২৩৪৫৬৭৮৯'
BN2AR = str.maketrans(BN, '0123456789')
LETTERS = re.compile(r'[\u0980-\u09FF\s,.\-–/০-৯]')
BRACKETS = re.compile(r'[\[\(]([^\[\]\(\)\n]{3,70})[\]\)]')
# The scans frequently lose bracket glyphs, so BCS mentions are also read from plain text.
BCS = re.compile(r'([০-৯]{1,3})\s*তম\s*(বিসিএস|বিজেএস|বিসিএস\s*\([^)]{0,20}\))')
POST_YEAR = re.compile(r'([\u0980-\u09FF][\u0980-\u09FF\s]{2,40}?)\s*[-–]\s*([০-৯]{2})(?![০-৯])')


def to_ascii_digits(s):
    return s.translate(BN2AR)


def parse_year(text):
    digits = to_ascii_digits(text)
    m = re.search(r'(?<!\d)(\d{4})(?!\d)', digits)
    if m:
        y = int(m.group(1))
        if 1971 <= y <= 2026:
            return y, None
    m = re.search(r'-\s*(\d{2})\b', digits)
    if m:
        y2 = int(m.group(1))
        # Two digit suffixes in these books refer to 20xx; keep unverified ambiguity explicit.
        if 10 <= y2 <= 26:
            return None, f"২০{y2:02d}?"
    return None, None


def clean(raw):
    t = raw.strip(' .।,;:*')
    t = re.sub(r'\s{2,}', ' ', t)
    return t


def looks_like_exam(t):
    if not t or len(t) < 3:
        return False
    if len(LETTERS.findall(t)) / max(1, len(t)) < 0.75:
        return False
    keys = ('বিসিএস', 'পরীক্ষা', 'নিয়োগ', 'অফিসার', 'সহকারী', 'শ্রেণি', 'প্রকৌশলী',
            'শিক্ষক', 'ব্যাংক', 'কমিশন', 'অধিদপ্তর', 'মন্ত্রণালয়', 'সংসদ', 'কর্পোরেশন', 'বোর্ড')
    if any(k in t for k in keys):
        return True
    return bool(re.search(r'[\u0980-\u09FF]{3,}\s*-\s*\d{2,4}', to_ascii_digits(t)))


con = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
rows = con.execute('SELECT book_id,pdf_page,COALESCE(reviewed_text,raw_ocr) FROM pages').fetchall()

hits = defaultdict(lambda: {'raw': Counter(), 'pages': set(), 'years': set(), 'tier': 'bracket'})
total_candidates = 0


GENERIC = {'নিয়োগ', 'পরীক্ষা', 'পদ', 'শ্রেণি', 'অফিসার', 'সহকারী', 'প্রশ্ন', 'উত্তর'}


def norm_key(key):
    """Bengali and ASCII digits refer to the same exam; merge them."""
    k = re.sub(r'\s+', ' ', key).strip()
    return k.translate(BN2AR)


def add(key, book, page, tier, years=()):
    global total_candidates
    if clean(key) in GENERIC:
        return
    total_candidates += 1
    key = norm_key(key)
    rec = hits[key]
    rec['raw'][book] += 1
    rec['pages'].add(f'{book}:{page}')
    rec['tier'] = 'bcs' if tier == 'bcs' else rec['tier']
    for y in years:
        if y:
            rec['years'].add(y)


for book, page, text in rows:
    if not text:
        continue
    for m in BRACKETS.finditer(text):
        cand = clean(m.group(1))
        if not looks_like_exam(cand):
            continue
        y, approx = parse_year(cand)
        add(cand, book, page, 'bracket', (y, approx) if (y or approx) else ())
    for m in BCS.finditer(text):
        n = m.group(1).translate(BN2AR)
        add(f'{n}তম বিসিএস', book, page, 'bcs')
    for m in POST_YEAR.finditer(text):
        name = clean(m.group(1))
        if len(name) < 4 or not looks_like_exam(name):
            continue
        add(f'{name}-{m.group(2)}', book, page, 'post')

records = []
for text, rec in hits.items():
    records.append({
        'citation': text.translate(str.maketrans('0123456789', BN)),
        'year': sorted(rec['years'], key=str)[0] if rec['years'] else None,
        'yearIsApproximate': any(isinstance(y, str) for y in rec['years']) if rec['years'] else False,
        'occurrences': sum(rec['raw'].values()),
        'pages': sorted(rec['pages'], key=lambda s: (s.split(':')[0], int(s.split(':')[1])))[:40],
        'pageCount': len(rec['pages']),
        'byBook': dict(rec['raw']),
        'tier': rec['tier'],
    })
TIER_ORDER = {'bcs': 0, 'bracket': 1, 'post': 2}
records.sort(key=lambda r: (TIER_ORDER.get(r['tier'], 3), -r['pageCount'], -r['occurrences'], r['citation']))

payload = {
    'note': ('বইয়ের পাদটীকা/বন্ধনীর ভেতরে ছাপা পরীক্ষার উল্লেখ থেকে যন্ত্র-নিষ্কাশিত তালিকা। '
             'এটি বইয়েরই দাবি; মূল প্রশ্নপত্র দিয়ে যাচাই করা হয়নি এবং OCR ভুলে বিকৃত নাম থাকতে পারে।'),
    'method': 'regex over OCR text; Bengali-letter ratio filter; year parsed only when printed',
    'totalCandidates': total_candidates,
    'distinctCitations': len(records),
    'evidenceStatus': 'book_reported',
    'records': records,
}
OUT.write_text(json.dumps(payload, ensure_ascii=False, separators=(',', ':')), 'utf-8')
print(json.dumps({'candidates': total_candidates, 'distinct': len(records),
                  'top': [r['citation'] for r in records[:15]],
                  'bytes': OUT.stat().st_size}, ensure_ascii=False, indent=1))
