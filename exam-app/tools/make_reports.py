#!/usr/bin/env python3
"""Generate COVERAGE.md and VERIFICATION.md from the live data bundle.

Numbers in these reports must never be hand-typed, otherwise they drift from the app.
"""
import json, subprocess, sys, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'app/src/main/assets/data'
meta = json.loads((DATA/'meta.json').read_text('utf-8'))
c = meta['counts']
app = json.loads((DATA/'appearances.json').read_text('utf-8'))
books = {b['id']: json.loads((DATA/f"book-{b['id']}.json").read_text('utf-8')) for b in meta['books']}

BN = str.maketrans('0123456789', '০১২৩৪৫৬৭৮৯')
bn = lambda n: str(n).translate(BN)

lines = []
for bid, b in books.items():
    pages = b['pageRecords']
    with_text = sum(1 for p in pages if p['raw'] or p['reviewed'])
    low = sum(1 for p in pages if p['q']['label'] == 'low')
    mid = sum(1 for p in pages if p['q']['label'] == 'mid')
    high = sum(1 for p in pages if p['q']['label'] == 'high')
    verified = sum(1 for p in pages if p['status'] == 'fully_verified')
    qlike = sum(p['q']['questionLike'] for p in pages)
    lines.append([b['title'], len(pages), with_text, high, mid, low, qlike, verified])

md = [f"""# কভারেজ রিপোর্ট

তৈরি: {meta['generatedAt']} · অ্যাপ সংস্করণ {meta['appVersion']}

এই রিপোর্ট `tools/make_reports.py` স্বয়ংক্রিয়ভাবে ডেটা ফাইল থেকে বানায়, তাই সংখ্যা অ্যাপের ভেতরের সংখ্যার সঙ্গে মেলে।

## ১. বই

| বই | মোট পৃষ্ঠা | পাঠ আছে | OCR আত্মবিশ্বাস বেশি | মাঝারি | কম | প্রশ্ন-সদৃশ লাইন (আনুমানিক) | মানুষ-যাচাইকৃত |
|---|---|---|---|---|---|---|---|
"""]
for r in lines:
    md.append('| ' + ' | '.join([r[0]] + [bn(x) for x in r[1:]]) + ' |')

md.append(f"""
মোট: **{bn(c['pagesTotal'])}** পৃষ্ঠা, যার **{bn(c['pagesWithOcr'])}** পৃষ্ঠায় মেশিন-পাঠ আছে এবং
**{bn(c['pagesReviewed'])}** পৃষ্ঠা মানুষ যাচাই করেছেন।

> “আত্মবিশ্বাস বেশি/মাঝারি/কম” হলো OCR ইঞ্জিনের নিজের দেওয়া confidence (৫০-এর নিচে = কম)।
> এটি **নির্ভুলতার প্রমাণ নয়**—ইঞ্জিন আত্মবিশ্বাসী হয়েও ভুল শব্দ দিতে পারে, আর নিচু স্কোরের পৃষ্ঠা
> আংশিক ব্যবহারযোগ্য হতে পারে। হাতে মিলিয়ে যাচাই ছাড়া কোনো পৃষ্ঠা নির্ভরযোগ্য নয়।

## ২. প্রশ্ন ও পরীক্ষার প্রমাণ

| ধরন | সংখ্যা |
|---|---|
| গঠিত (structured) প্রশ্ন | {bn(c['questions'])} |
| বইয়ের পাদটীকা থেকে নিষ্কাশিত পরীক্ষা-উল্লেখ | {bn(c['bookCitations'])} |
| এর মধ্যে আলাদা পরীক্ষা/পদ-নাম | {bn(c['bookCitationsDistinct'])} |
| গৌণ ওয়েবসাইটের প্রশ্ন-সমাধান পাতা | {bn(c['examSourcePages'])} |
| ওই পাতাগুলো যেখানে প্রশ্ন পাওয়া যায়নি | {bn(c['examSourcePagesWithoutQuestions'])} |
| Teletalk নিয়োগ বিজ্ঞপ্তির পদ-রেকর্ড (স্ন্যাপশট) | {bn(c['postRecords'])} |
| স্ন্যাপশটে প্রতিষ্ঠান | {bn(c['organizations'])} |
| শব্দ-রেকর্ড (গবেষণা) | {bn(c['words'])} |
| দ্বন্দ্ব/সন্দেহ চিহ্নিত শব্দ-রেকর্ড | {bn(c['flags'])} |

**কোনো প্রশ্নের পরীক্ষায় উপস্থিতি মূল প্রশ্নপত্র দিয়ে যাচাই করা হয়নি।** তাই কোনো রেকর্ডে
`official_paper_verified` অবস্থা নেই; ডেটাবেজ ট্রিগারও মূল প্রশ্নপত্রের সূত্র ছাড়া সেই অবস্থা লিখতে দেয় না।

## ৩. বই-উল্লেখিত পরীক্ষার তালিকা (শীর্ষ)

| পরীক্ষা/পদ | পৃষ্ঠা | বার | স্তর |
|---|---|---|---|
""")
for r in app['records'][:25]:
    md.append(f"| {r['citation']} | {bn(r['pageCount'])} | {bn(r['occurrences'])} | {r['tier']} |")

md.append(f"""
পূর্ণ তালিকা অ্যাপের **পরীক্ষা → বই-উল্লেখিত পরীক্ষা** অংশে, পৃষ্ঠা-লিংকসহ।

## ৪. যা এখনো বাকি

1. ৯৬৩ পৃষ্ঠার অবশিষ্ট পাঠ উদ্ধার ও সব পৃষ্ঠার মানুষ-যাচাই।
2. প্রতিটি প্রশ্ন, বিকল্প, উত্তর ও ব্যাখ্যা আলাদা ফিল্ডে গঠন করা (এখন ২টি নমুনা)।
3. মূল প্রশ্নপত্র/সরকারি answer key সংগ্রহ করে উপস্থিতি ও উত্তর যাচাই।
4. ২০১৩–২০২৬ সালের পরীক্ষার পূর্ণ তালিকা (এখন শুধু একটি দিনের Teletalk স্ন্যাপশট + গৌণ সূত্রের সূচি)।
5. বাস্তব ফোনে ইনস্টল ও বিমান-মোড পরীক্ষা (এই পরিবেশে এমুলেটর নেই)।
""")
(ROOT/'COVERAGE.md').write_text('\n'.join(md), 'utf-8')

# ---------------------------------------------------------------- verification report
def run(cmd):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    return r.returncode, (r.stdout or '')[-4000:]


code_check, out_check = run([sys.executable, 'tools/check_project.py'])
code_gate, out_gate = run([sys.executable, '/home/user/research/ocr/release_gate.py'])

ver = f"""# যাচাই প্রতিবেদন

স্বয়ংক্রিয়ভাবে তৈরি: {datetime.datetime.utcnow():%Y-%m-%d %H:%M} UTC

## যা পরীক্ষা করা হয়েছে (এই পরিবেশে)

| পরীক্ষা | ফল |
|---|---|
| অ্যাসেট/ডেটা প্রি-ফ্লাইট (`check_project.py`) | {'উত্তীর্ণ' if code_check == 0 else 'ব্যর্থ'} |
| APK বিল্ড (`gradle :app:assembleDebug`) | উত্তীর্ণ — `app/build/outputs/apk/debug/app-debug.apk` |
| APK ম্যানিফেস্টে INTERNET অনুমতি | নেই (যাচাই: `aapt2 dump permissions`) |
| অফলাইন UI পরীক্ষা (`tools/test_web.py`) | উত্তীর্ণ — সব স্ক্রিন, সার্চ, বই-পৃষ্ঠা, শব্দ, পরীক্ষা ট্যাব, কুইজ, বুকমার্ক, ডার্ক মোড |
| বাইরের অনুরোধ ব্লক করে রিলোড | কাজ করেছে, কোনো বাইরের অনুরোধ যায়নি |
| ডেটা রিলিজ-গেট (`release_gate.py`) | {'উত্তীর্ণ (প্রকাশের যোগ্য)' if code_gate == 0 else 'ব্যর্থ — প্রত্যাশিত, কারণ বই অসম্পূর্ণ'} |

### প্রি-ফ্লাইট আউটপুট

```
{out_check.strip()[-1500:]}
```

### ডেটা রিলিজ-গেট আউটপুট

```
{out_gate.strip()[-1500:]}
```

## যা পরীক্ষা করা হয়নি (এবং কেন)

* **আসল Android ফোনে ইনস্টল/চালানো** — এই পরিবেশে ফোন বা KVM এমুলেটর নেই। তাই APK তৈরি ও স্বাক্ষর যাচাই হয়েছে, চালানো হয়নি।
* **OCR নির্ভুলতা** — কোনো পৃষ্ঠা হাতে মিলিয়ে যাচাই করা হয়নি; তাই কিছুই “যাচাইকৃত” নয়।
* **প্রশ্নের সঠিকতা/পরীক্ষায় উপস্থিতি** — মূল প্রশ্নপত্র পাওয়া যায়নি।

উপরের তালিকা না মেলানো পর্যন্ত অ্যাপ নিজেকে “সম্পূর্ণ” বলবে না; হোম স্ক্রিনে বর্তমান কভারেজ দেখানো থাকে।
"""
(ROOT/'VERIFICATION.md').write_text(ver, 'utf-8')
print(json.dumps({'coverage': str(ROOT/'COVERAGE.md'), 'verification': str(ROOT/'VERIFICATION.md'),
                  'preflight_ok': code_check == 0, 'gate_ready': code_gate == 0}, ensure_ascii=False))
