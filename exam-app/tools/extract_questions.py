#!/usr/bin/env python3
"""Draft question index from OCR page text.

This is a *navigation aid*, not a question bank: field boundaries are guessed from layout, and the
source text itself is machine OCR. Every record is written with status 'ocr_draft' and the page it
came from, so a reader can compare it with the scan before trusting it. Nothing here is used for
scoring in the quiz.
"""
import json, re, sqlite3
from pathlib import Path

ROOT = Path('/home/user')
DB = ROOT/'book-transcription/book-work-in-progress.sqlite'
OUT = ROOT/'exam-app/app/src/main/assets/data/question-candidates.json'

QNUM = re.compile(r'^\s*([০-৯]{1,3})\s*[.।]\s*(.{3,})$', re.M)
OPT = re.compile(r'([কখগঘঙ])\s*[.,।]\s*([^কখগঘঙ\n]{1,60})')
ANS = re.compile(r'উত্তর\s*[:：]?\s*([কখগঘঙ])')
EXPL = re.compile(r'(ব্যাখ্যা|ব্যাথ্যা|বাখ্যা)\s*[:：!]')
BN = str.maketrans('০১২৩৪৫৬৭৮৯', '0123456789')


def usable(t):
    """Skip pages whose machine text is mostly junk, but do not demand clean prose."""
    bn = len(re.findall(r'[\u0980-\u09FF]', t))
    latin = len(re.findall(r'[A-Za-z]', t))
    return bn >= 400 and bn / max(1, bn + latin) >= 0.55


con = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
rows = con.execute('SELECT book_id,pdf_page,COALESCE(reviewed_text,raw_ocr) FROM pages').fetchall()

records = []
for book, page, text in rows:
    if not text or not usable(text):
        continue
    starts = list(QNUM.finditer(text))
    for i, m in enumerate(starts):
        end = starts[i+1].start() if i + 1 < len(starts) else min(len(text), m.end() + 900)
        block = text[m.end():end]
        num = m.group(1).translate(BN)
        stem = m.group(2).strip().split('\n')[0][:220]
        opts = []
        for l, o in OPT.findall(block[:600]):
            txt = re.split(r'উত্তর|ব্যাখ্যা|ব্যাথ্যা', o)[0].strip(' .,-–')
            if txt and not any(x['label'] == l for x in opts):
                opts.append({'label': l, 'text': txt[:70]})
        opts = opts[:4]
        a = ANS.search(block[:900])
        expl = EXPL.search(block)
        explanation = ''
        if expl:
            explanation = re.sub(r'\s+', ' ', block[expl.end():expl.end() + 400]).strip()
        complete = len(opts) >= 3 and bool(a)
        records.append({
            'book': book, 'page': page, 'number': num,
            'stem': stem,
            'options': opts,
            'answerLabel': a.group(1) if a else None,
            'answerText': next((o['text'] for o in opts if a and o['label'] == a.group(1)), None),
            'explanationExcerpt': explanation[:300],
            'completeness': 'options+answer' if complete else ('partial' if opts or a else 'stem-only'),
            'status': 'ocr_draft',
        })

complete = sum(1 for r in records if r['completeness'] == 'options+answer')
payload = {
    'note': ('OCR পাঠ থেকে লেআউট-অনুমান করে বানানো খসড়া প্রশ্ন-সূচি। প্রশ্ন, অপশন ও উত্তর '
             'সীমারেখা ভুল হতে পারে; কোনো রেকর্ড যাচাইকৃত প্রশ্নব্যাংকের অংশ নয় এবং অনুশীলনে স্কোরের জন্য ব্যবহৃত হয় না।'),
    'method': 'প্রশ্ন-নম্বর প্যাটার্ন, ক/খ/গ/ঘ অপশন প্যাটার্ন, "উত্তর:" ও "ব্যাখ্যা" চিহ্ন শনাক্তকরণ',
    'total': len(records), 'withOptionsAndAnswer': complete,
    'evidenceStatus': 'ocr_draft',
    'records': records,
}
OUT.write_text(json.dumps(payload, ensure_ascii=False, separators=(',', ':')), 'utf-8')
print(json.dumps({'total': len(records), 'complete': complete,
                  'sample': [(r['book'], r['page'], r['number'], r['stem'][:60], r['completeness']) for r in records[:6]],
                  'bytes': OUT.stat().st_size}, ensure_ascii=False, indent=1))
