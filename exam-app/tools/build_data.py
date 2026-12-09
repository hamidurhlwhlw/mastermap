#!/usr/bin/env python3
"""Assemble the offline app's data bundle from research artefacts.

Rules enforced here:
* machine OCR, reviewed text and verified text stay separate;
* source-reported exam claims are never presented as verified appearances;
* recruitment advertisements are shown as institution/post evidence only;
* counts in the app are generated, never hand-typed.
"""
import json, sqlite3, subprocess, sys, hashlib, re, time
from pathlib import Path
import openpyxl

ROOT = Path('/home/user')
DB = ROOT/'book-transcription/book-work-in-progress.sqlite'
OUT = ROOT/'exam-app/app/src/main/assets/data'
OUT.mkdir(parents=True, exist_ok=True)

# Refresh the working database from the latest page JSON files first.
subprocess.run([sys.executable, str(ROOT/'research/ocr/sync_ocr_database.py')], check=True,
               stdout=subprocess.DEVNULL)

con = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
con.row_factory = sqlite3.Row


def bn_number(n):
    return str(n).translate(str.maketrans('0123456789', '০১২৩৪৫৬৭৮৯'))


BN_LETTER = re.compile(r'[\u0980-\u09FF]')
LATIN_LETTER = re.compile(r'[A-Za-z]')
GARBAGE = re.compile(r'(?:[|1]{3,}|ii{2,}|[^\u0980-\u09FF\s]{6,})')
QNUM = re.compile(r'(?m)^\s*[০-৯]{1,3}\s*[.।]')


def ocr_confidence(book_id, page):
    p = ROOT/f'book-transcription/{book_id}/{page:04d}.json'
    try:
        d = json.loads(p.read_text('utf-8'))
        return d.get('engineConfidence'), d.get('orientationDecision')
    except Exception:
        return None, None


def quality(text, confidence=None):
    """Rough, explicitly non-authoritative health estimate for a page's machine text.

    It only measures how much of the text looks like Bengali letters versus Latin junk,
    repeated strokes or long symbol runs. It cannot detect a wrong but plausible word.
    """
    if not text:
        return {'score': 0, 'label': 'none', 'questionLike': 0}
    t = text.strip()
    bn = len(BN_LETTER.findall(t))
    la = len(LATIN_LETTER.findall(t))
    charscore = round(100 * bn / max(1, bn + la))
    # The engine's own confidence is the closest available signal; character mix is secondary.
    # Neither proves the words are right, so the app labels this as an estimate.
    score = round(confidence) if isinstance(confidence, (int, float)) else charscore
    label = 'low' if score < 50 else ('mid' if score < 68 else 'high')
    return {'score': score, 'label': label, 'charMix': charscore,
            'questionLike': len(QNUM.findall(t))}


books = []
for b in con.execute('SELECT id,title,pages,sha256 FROM books ORDER BY id'):
    pages = []
    for p in con.execute('SELECT pdf_page,printed_page,raw_ocr,reviewed_text,status FROM pages '
                         'WHERE book_id=? ORDER BY pdf_page', (b['id'],)):
        text = p['reviewed_text'] or p['raw_ocr']
        conf, orient = ocr_confidence(b['id'], p['pdf_page'])
        pages.append({
            'page': p['pdf_page'],
            'printed': p['printed_page'],
            'status': p['status'],
            'raw': p['raw_ocr'],
            'reviewed': p['reviewed_text'],
            'q': quality(text, conf),
            'ocrConfidence': conf,
            'orientation': orient,
        })
    books.append({
        'id': b['id'], 'title': b['title'], 'pages': b['pages'], 'sha256': b['sha256'],
        'pageRecords': pages,
    })

# ---------------------------------------------------------------- questions
questions = []
for q in con.execute('SELECT * FROM questions ORDER BY book_id,pdf_page,book_question_number'):
    opts = [dict(label=r['label'], text=r['option_text']) for r in
            con.execute('SELECT label,option_text FROM options WHERE question_id=? ORDER BY label', (q['id'],))]
    appearances = [dict(exam=r['exam_name'], date=r['exam_date'], evidence=r['evidence_status'],
                        note=r['note'], source=r['name'], sourceUrl=r['url'], sourceType=r['source_type'])
                   for r in con.execute(
                       'SELECT e.*,s.name,s.url,s.source_type FROM exam_appearances e JOIN sources s ON s.id=e.source_id '
                       'WHERE e.question_id=?', (q['id'],))]
    questions.append(dict(id=q['id'], bookId=q['book_id'], page=q['pdf_page'],
                          number=q['book_question_number'], text=q['question_text'],
                          explanation=q['explanation_text'], bookAnswer=q['book_answer_label'],
                          transcription=q['transcription_status'], answerVerification=q['answer_verification'],
                          options=opts, appearances=appearances))

# ---------------------------------------------------------------- word review
wb = openpyxl.load_workbook(ROOT/'shobdokosh-research-v2/শব্দকোষ-গবেষণা-ও-যাচাই.xlsx', read_only=True)


def nk(k):
    """Bengali headers differ in nukta composition between tools; normalise keys."""
    if k is None:
        return k
    return str(k).replace('\u09bc', '').replace('\u09df', '\u09af').strip()


def rows(sheet):
    it = wb[sheet].iter_rows(values_only=True)
    head = [nk(h) for h in next(it)]
    for r in it:
        if any(v is not None for v in r):
            yield dict(zip(head, r))


words = []
for r in rows('শব্দার্থ পর্যালোচনা'):
    words.append({
        'category': r[nk('বিভাগ')], 'question': r[nk('প্রশ্ন/বিষয়')], 'answer': r[nk('উৎসের উত্তর')],
        'exam': r[nk('পরীক্ষার নাম (উৎসে)')], 'date': r[nk('উৎসে উল্লিখিত তারিখ')], 'url': r['উৎস URL'],
        'review': r[nk('উত্তর পর্যালোচনার অবস্থা')], 'dateCheck': r[nk('তারিখ যাচাই')],
        'status': r['Final app status'],
    })
flags = []
for r in rows('ভুল ও দ্বন্দ্ব'):
    flags.append({'key': r[nk('Review key')], 'question': r[nk('প্রশ্ন')], 'reason': r[nk('কারণ')], 'url': r['উৎস URL']})
source_inventory = []
for r in rows('উৎস তালিকা'):
    source_inventory.append({'exam': r[nk('পরীক্ষার নাম (উৎসে)')], 'date': r[nk('উৎসে তারিখ')],
                             'questions': r[nk('প্রশ্ন সংখ্যা')], 'vocab': r[nk('শব্দভিত্তিক candidate')],
                             'meta': r['Metadata status'], 'url': r['উৎস URL']})

# ---------------------------------------------------------------- recruitment posts
posts_raw = json.loads((ROOT/'research/official/official-post-catalogue.json').read_text())
posts = [dict(org=p['issuing_organization'], orgEn=p['organization_name_en'], orgId=p['organization_source_id'],
              postBn=p['post_title_bn'], postEn=p['post_title_en'], memo=(p['circular_memo'] or '').strip(),
              circularDate=p['circular_date'], start=p['application_start'], deadline=p['application_deadline'],
              portal=p['application_portal'], site=p['organization_website'], pdf=p['circular_pdf_url'],
              source=p['source_url']) for p in posts_raw]

# ---------------------------------------------------------------- source-reported exams
exam_sources = json.loads((ROOT/'research/exam-source-candidates.json').read_text())
def guess_year(e):
    y = e.get('year')
    if isinstance(y, int):
        return y
    m = re.search(r'(20[1-3][0-9])', str(e.get('title', '')) + ' ' + str(e.get('url', '')))
    return int(m.group(1)) if m else None


exams_all = [dict(title=e.get('title') or '(শিরোনাম পাওয়া যায়নি)', date=e.get('date'), year=guess_year(e),
                  url=e.get('url'), questions=e.get('questionCount') or 0,
                  vocab=e.get('vocabularyCount') or 0,
                  status=e.get('status') or 'unknown') for e in exam_sources]
# Only pages where the secondary source actually published questions are listed as exam pages;
# empty pages are counted, not presented as exams.
exams = [e for e in exams_all if e['questions'] > 0]
exams_without_questions = len(exams_all) - len(exams)

# ---------------------------------------------------------------- banking evidence samples
bank_files = list((ROOT/'research/official').glob('*.json'))
bank_examples = []
for f in bank_files:
    try:
        d = json.loads(f.read_text())
    except Exception:
        continue
    if isinstance(d, dict) and d.get('records') and 'bank' in f.name:
        bank_examples = d['records']
        bank_warning = d['coverage_warning']

# ---------------------------------------------------------------- taxonomy (sourced notes)
taxonomy = json.loads((ROOT/'exam-app/content/taxonomy.json').read_text('utf-8'))

qcandidates = json.loads((ROOT/'exam-app/app/src/main/assets/data/question-candidates.json').read_text('utf-8'))

appearances = json.loads((ROOT/'exam-app/app/src/main/assets/data/appearances.json').read_text('utf-8'))

reviewed_pages = con.execute("SELECT COUNT(*) FROM pages WHERE status='fully_verified'").fetchone()[0]
ocr_pages = con.execute("SELECT COUNT(*) FROM pages WHERE raw_ocr IS NOT NULL AND length(trim(raw_ocr))>0").fetchone()[0]
page_total = con.execute("SELECT COUNT(*) FROM pages").fetchone()[0]

meta = {
    'generatedAt': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()),
    'appVersion': json.loads((ROOT/'exam-app/content/version.json').read_text())['version'],
    'counts': {
        'pagesTotal': page_total, 'pagesWithOcr': ocr_pages, 'pagesReviewed': reviewed_pages,
        'questions': len(questions), 'words': len(words), 'flags': len(flags),
        'postRecords': len(posts), 'organizations': len({p['orgId'] for p in posts}),
        'examSourcePages': len(exams),
        'examSourcePagesWithoutQuestions': exams_without_questions, 'bankEvidenceSamples': len(bank_examples),
        'pagesWithQuestionLikeLines': sum(1 for b in books for pg in b['pageRecords'] if pg['q']['questionLike']),
        'pagesLowQuality': sum(1 for b in books for pg in b['pageRecords'] if pg['q']['label'] == 'low'),
        'bookCitations': appearances['totalCandidates'],
        'bookCitationsDistinct': appearances['distinctCitations'],
        'draftQuestions': qcandidates['total'],
        'draftQuestionsWithOptions': qcandidates['withOptionsAndAnswer'],
    },
    'countsBn': {},
    'books': [{'id': b['id'], 'title': b['title'], 'pages': b['pages']} for b in books],
}
meta['countsBn'] = {k: bn_number(v) for k, v in meta['counts'].items()}

# ---------------------------------------------------------------- write
def dump(name, obj):
    p = OUT/name
    p.write_text(json.dumps(obj, ensure_ascii=False, separators=(',', ':')), 'utf-8')
    return p.stat().st_size


sizes = {}
for book in books:
    sizes[f'book-{book["id"]}.json'] = dump(f'book-{book["id"]}.json', book)
sizes['meta.json'] = dump('meta.json', meta)
sizes['questions.json'] = dump('questions.json', questions)
sizes['words.json'] = dump('words.json', dict(records=words, flags=flags, sources=source_inventory,
                                              note='গবেষণা ও প্রাথমিক পর্যালোচনার তালিকা; চূড়ান্ত অনুমোদিত শব্দকোষ নয়'))
sizes['posts.json'] = dump('posts.json', posts)
sizes['exams.json'] = dump('exams.json', exams)
sizes['taxonomy.json'] = dump('taxonomy.json', taxonomy)
sizes['banks.json'] = dump('banks.json', dict(records=bank_examples,
                                              warning=bank_warning if bank_examples else '',
                                              sectorSource='https://www.bb.org.bd/en/index.php/financialactivity/bankfi'))

manifest = {'files': {k: v for k, v in sorted(sizes.items())}, 'totalBytes': sum(sizes.values()),
            'generatedAt': meta['generatedAt']}
dump('manifest.json', manifest)
print(json.dumps({'counts': meta['counts'], 'bytes': sizes, 'total': sum(sizes.values())},
                 ensure_ascii=False, indent=1))
