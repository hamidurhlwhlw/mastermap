from pathlib import Path
import json,re,hashlib,csv,sqlite3,collections
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
ROOT=Path('/home/user/research');OUT=Path('/home/user/shobdokosh-research-v2');OUT.mkdir(exist_ok=True)
rows=json.loads((ROOT/'exam-source-candidates.json').read_text())
# Review decisions: incorrect, ambiguous, falsely categorized or inconsistent metadata.
reject={
 '0:16':'Circular-এর পরিভাষা বিজ্ঞপ্তি/পরিপত্র প্রসঙ্গে যাচাই বাকি',
 '15:13':'গণনার যোগ্য নয়: অগণ্য বনাম নগণ্য অর্থগত সমস্যা',
 '20:24':'ইংরেজি মূল শব্দে সম্ভাব্য ভুল',
 '25:6':'সার্বজনীন/সার্বজনিক অর্থগত দ্বন্দ্ব',
 '25:14':'পূর্ণরূপ শব্দ থাকলেও abbreviation প্রশ্ন নয়',
 '25:80':'CNN expansion ভুল: Cable News Network হওয়া উচিত',
 '39:15':'SDG একবচন/বহুবচন expansion আলাদা করা প্রয়োজন',
 '175:46':'চক্রের প্রান্তভাগের উত্তর সন্দেহজনক; মূল উৎস চাই',
 '209:63':'SOS-এর ঐতিহাসিকভাবে নির্দিষ্ট full form নেই; প্রচলিত backronym',
 '6:71':'গণিতের বিপরীত, শব্দের বিপরীতার্থক নয়',
 '7:99':'শবরী/শর্বরী বানান ও অর্থের দ্বন্দ্ব',
 '16:27':'কূল-এর প্রতিশব্দ হিসেবে উভয় গ্রহণযোগ্য নয়',
 '16:74':'ঐতিহ্য/বিশ্রুতি অর্থগত মিল যাচাই বাকি',
 '16:91':'অর্থ ও মূল বিকল্প যাচাই বাকি',
 '18:19':'প্রশ্নে নির্দিষ্ট মূল শব্দ নেই; পর্যাপ্ত প্রসঙ্গ প্রয়োজন',
 '20:4':'মনীষা/নির্বোধ পদ ও অর্থগত অসামঞ্জস্য',
 '26:62':'পদার্থবিজ্ঞান; শব্দভান্ডার নয়',
 '28:44':'জ্যামিতি; শব্দভান্ডার নয়',
 '32:87':'শবরী/শর্বরী বানান ও অর্থের দ্বন্দ্ব',
 '32:94':'সাধারণ ধারণা; নির্দিষ্ট প্রতিশব্দ নয়',
 '39:48':'গণিত; শব্দভান্ডার নয়',
 '42:6':'সবগুলো উত্তর; প্রতিটি বিকল্প আলাদা যাচাই বাকি',
 '45:45':'মূল শব্দের বানান অস্বর/অম্বর অসামঞ্জস্য',
 '46:50':'গণিত; শব্দভান্ডার নয়',
 '160:64':'স্পষ্ট/গুহ্য antonym প্রসঙ্গ যাচাই বাকি',
 '167:18':'নদী/গঙ্গার বিশেষ নামের প্রসঙ্গ যাচাই বাকি',
 '184:44':'জ্যামিতি; শব্দভান্ডার নয়',
 '186:60':'জ্যামিতি; শব্দভান্ডার নয়',
 '199:90':'জ্যামিতি; শব্দভান্ডার নয়',
 '199:91':'জ্যামিতি; শব্দভান্ডার নয়',
 '201:36':'কোনোটিই নয় উত্তর; মূল বিকল্প পুনঃযাচাই প্রয়োজন',
 '210:0':'মূল বিকল্পের বানানে ত্রুটি আছে',
}
# Two NTRCA titles demonstrably conflict with other levels of the same sequence.
quarantine={14:'১৮তম কলেজের শিরোনাম, কিন্তু তারিখ ১৭তম কলেজের ৩১ ডিসেম্বর ২০২২',21:'১৪তম কলেজের শিরোনাম, কিন্তু তারিখ ১৩তম-এর ১৩ মে ২০১৬'}
selected=[];flagged=[];sources=[]
priority={'এককথায় প্রকাশ','সমার্থক','বিপরীত','পরিভাষা','সংক্ষিপ্ত রূপ'}
for ei,exam in enumerate(rows):
 if not exam['questions']:continue
 eid=hashlib.sha256(exam['url'].encode()).hexdigest()[:12]
 src={'sourceId':eid,'title':exam['title'],'sourceReportedDate':exam['date'],'url':exam['url'],'candidateQuestions':len(exam['questions']),'candidateVocabularyQuestions':sum(q['category']!='অন্যান্য' for q in exam['questions']),'metadataStatus':'conflict' if ei in quarantine else 'source-reported; independent date verification pending'}
 sources.append(src)
 for qi,q in enumerate(exam['questions']):
  if q['category']=='অন্যান্য':continue
  key=f'{ei}:{qi}'
  reason=quarantine.get(ei) or reject.get(key)
  if reason:
   flagged.append(dict(key=key,question=q['sourceQuestion'],sourceUrl=exam['url'],reason=reason));continue
  if q['category'] not in priority:continue
  question=re.sub(r'^[০-৯0-9]+\s*[.।]\s*','',q['sourceQuestion']).strip()
  selected.append({'id':hashlib.sha256((exam['url']+'|'+question).encode()).hexdigest()[:16],'reviewKey':key,'category':q['category'],'question':question,'answer':q['answer'],'options':q['options'],'sourceId':eid,'exam':exam['title'],'sourceReportedDate':exam['date'],'sourceUrl':exam['url'],'answerReview':'প্রাথমিক শব্দার্থ-পর্যালোচনা সম্পন্ন; সরকারি answer key নয়','examDateReview':'উৎসে উল্লিখিত; স্বতন্ত্রভাবে যাচাই বাকি','releaseStatus':'REVIEW DATA ONLY — NOT APPROVED FOR FINAL APP'})
# Dedup across copied pages while preserving all source records (no invented appearances).
seen={};dedup=[]
for row in selected:
 key=(row['sourceId'],re.sub(r'[\W\d০-৯_]+','',row['question']))
 if key not in seen:seen[key]=True;dedup.append(row)
selected=dedup
(OUT/'word-review-dataset.json').write_text(json.dumps(selected,ensure_ascii=False,indent=2))
(OUT/'source-inventory.json').write_text(json.dumps(sources,ensure_ascii=False,indent=2))
(OUT/'quality-flags.json').write_text(json.dumps(flagged,ensure_ascii=False,indent=2))
# Efficient local research store: separate raw candidates, reviewed lexical entries and provenance.
db=sqlite3.connect(OUT/'research.sqlite');db.executescript('DROP TABLE IF EXISTS review_items; DROP TABLE IF EXISTS sources; DROP TABLE IF EXISTS review_fts; CREATE TABLE sources(id TEXT PRIMARY KEY,title TEXT,source_date TEXT,url TEXT,status TEXT); CREATE TABLE review_items(id TEXT PRIMARY KEY,category TEXT,question TEXT,answer TEXT,source_id TEXT,answer_status TEXT,date_status TEXT);')
for s in sources:db.execute('INSERT INTO sources VALUES(?,?,?,?,?)',(s['sourceId'],s['title'],s['sourceReportedDate'],s['url'],s['metadataStatus']))
for r in selected:db.execute('INSERT INTO review_items VALUES(?,?,?,?,?,?,?)',(r['id'],r['category'],r['question'],r['answer'],r['sourceId'],r['answerReview'],r['examDateReview']))
# Trigram avoids default unicode61 splitting Bangla vowel signs as word separators.
db.execute('CREATE VIRTUAL TABLE review_fts USING fts5(id UNINDEXED,question,answer,tokenize="trigram")')
db.executemany('INSERT INTO review_fts VALUES(?,?,?)',[(r['id'],r['question'],r['answer']) for r in selected]);db.commit()
assert db.execute('SELECT count(*) FROM review_items').fetchone()[0]==len(selected)
assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
search_count=db.execute('SELECT count(*) FROM review_fts WHERE review_fts MATCH ?',('"ইচ্ছা"',)).fetchone()[0]
db.close()
# User-readable workbook: never mark source-reported exam metadata as independently verified.
w=Workbook();intro=w.active;intro.title='অবস্থা ও সীমা'
notes=[['বিষয়','বর্তমান অবস্থা'],['এটি কী','বড় অ্যাপ তৈরির গবেষণা ও পর্যালোচনা ডেটা; নতুন final APK নয়'],['অনলাইন পাতা পরীক্ষা',len(rows)],['প্রশ্ন পাওয়া পরীক্ষার পাতা',len(sources)],['কাঁচা সম্ভাব্য প্রশ্ন',sum(len(x['questions']) for x in rows)],['শব্দভিত্তিক সম্ভাব্য প্রশ্ন',sum(q['category']!='অন্যান্য' for x in rows for q in x['questions'])],['প্রাথমিক শব্দার্থ-পর্যালোচিত রেকর্ড',len(selected)],['এসব রেকর্ডের স্বতন্ত্র source page',len({r['sourceId'] for r in selected})],['পরীক্ষার তারিখ','উৎসে পাওয়া তারিখ; স্বতন্ত্র যাচাই বাকি'],['সরকারি চূড়ান্ত উত্তরপত্র','এ ডেটাকে সরকারি final answer key বলা হয়নি'],['PDF: MP3 বাংলা','৫৪৩ পৃষ্ঠার স্ক্যান; বাংলা text layer নেই; low-quality scan'],['OCR নমুনা','PDF পৃষ্ঠা ৩ ও ১১: engine confidence 33 এবং 45; এটি accuracy percentage নয়'],['অন্যান্য PDF','বিদ্যাবাড়ি প্রাথমিক ২০১৫: ২০ পৃষ্ঠা; font/text mapping সমস্যা ও উত্তরগত ত্রুটি পাওয়া গেছে'],['পরবর্তী গেট','তারিখ ও পরীক্ষার পরিচয় corroboration, answer review, তারপর app integration ও Android tests']]
for row in notes:intro.append(row)
ws=w.create_sheet('শব্দার্থ পর্যালোচনা');ws.append(['বিভাগ','প্রশ্ন/বিষয়','উৎসের উত্তর','পরীক্ষার নাম (উৎসে)','উৎসে উল্লিখিত তারিখ','উৎস URL','উত্তর পর্যালোচনার অবস্থা','তারিখ যাচাই','Final app status'])
for r in selected:ws.append([r['category'],r['question'],r['answer'],r['exam'],r['sourceReportedDate'],r['sourceUrl'],r['answerReview'],r['examDateReview'],r['releaseStatus']])
ws=w.create_sheet('উৎস তালিকা');ws.append(['পরীক্ষার নাম (উৎসে)','উৎসে তারিখ','প্রশ্ন সংখ্যা','শব্দভিত্তিক candidate','Metadata status','উৎস URL'])
for r in sources:ws.append([r['title'],r['sourceReportedDate'],r['candidateQuestions'],r['candidateVocabularyQuestions'],r['metadataStatus'],r['url']])
ws=w.create_sheet('ভুল ও দ্বন্দ্ব');ws.append(['Review key','প্রশ্ন','কারণ','উৎস URL'])
for r in flagged:ws.append([r['key'],r['question'],r['reason'],r['sourceUrl']])
for ws in w:
 ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions
 for c in ws[1]:c.font=Font(color='FFFFFF',bold=True);c.fill=PatternFill('solid',fgColor='7A2E0E')
 for col in ws.columns:
  name=col[0].column_letter;ws.column_dimensions[name].width=42 if name!='A' else 25
 for row in ws.iter_rows(min_row=2):
  for c in row:c.alignment=Alignment(vertical='top',wrap_text=True)
  ws.row_dimensions[row[0].row].height=58
w.save(OUT/'শব্দকোষ-গবেষণা-ও-যাচাই.xlsx')
summary={'pagesScanned':len(rows),'sourceExamPages':len(sources),'candidateQuestions':sum(len(x['questions']) for x in rows),'candidateVocabularyQuestions':sum(q['category']!='অন্যান্য' for x in rows for q in x['questions']),'lexicallyScreenedRecords':len(selected),'sourcePagesInScreenedRecords':len({r['sourceId'] for r in selected}),'flaggedRecords':len(flagged),'titleDateConflictPages':len(quarantine),'banglaTrigramSearchTestHits':search_count,'dateStatus':'source-reported, not independently verified','newApkReady':False,'categoryCounts':dict(collections.Counter(r['category'] for r in selected))}
(OUT/'research-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2));print(json.dumps(summary,ensure_ascii=False,indent=2))
