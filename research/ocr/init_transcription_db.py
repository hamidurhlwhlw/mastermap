from pathlib import Path
import hashlib,json,sqlite3
R=Path('/home/user'); out=R/'book-transcription/book-work-in-progress.sqlite'; out.parent.mkdir(exist_ok=True)
if out.exists(): raise SystemExit('Refusing to overwrite existing database')
con=sqlite3.connect(out);con.executescript((R/'research/ocr/book_schema.sql').read_text())
books=[('shekor','শীকর বাংলা প্রশ্ন-পাঠ','শীকর_বাংলা_প্রশ্নপাঠ_compressed.pdf',420),('mp3','MP3 Bangla','MP3 Bangla [boimate.com]_compressed.pdf',543)]
for bid,title,fn,pages in books:
 data=(R/'uploads'/fn).read_bytes();con.execute('INSERT INTO books VALUES (?,?,?,?)',(bid,title,pages,hashlib.sha256(data).hexdigest()))
 for n in range(1,pages+1):
  p=R/f'book-transcription/{bid}/{n:04d}.json'
  if p.exists():
   o=json.loads(p.read_text());con.execute('INSERT INTO pages(book_id,pdf_page,raw_ocr,status) VALUES (?,?,?,?)',(bid,n,o.get('text',''),'ocr_unverified'))
  else:con.execute('INSERT INTO pages(book_id,pdf_page) VALUES (?,?)',(bid,n))
sample=json.loads((R/'book-transcription/shekor-reviewed-sample.json').read_text())
con.execute("INSERT INTO sources(name,source_type) VALUES (?,?)",('শীকর বাংলা প্রশ্ন-পাঠ','book'));book_id=con.execute('SELECT last_insert_rowid()').fetchone()[0]
for q in sample['questions']:
 qid='shekor-p2-q'+q['book_question_number'];con.execute('INSERT INTO questions VALUES(?,?,?,?,?,?,?,?,?)',(qid,'shekor',2,q['book_question_number'],q['question'],q['book_explanation'],q['book_answer_option'],'review_pending','unverified'))
 for label,text in q['options'].items():con.execute('INSERT INTO options VALUES(?,?,?)',(qid,label,text))
 con.execute('INSERT INTO exam_appearances(question_id,exam_name,exam_date,source_id,evidence_status,note) VALUES(?,?,?,?,?,?)',(qid,'৪০তম বিসিএস',None,book_id,'book_reported','বইয়ের দাবি; মূল প্রশ্নপত্র থেকে যাচাই হয়নি'))
con.execute("INSERT INTO sources(name,source_type,url) VALUES ('Biddabari ৪০তম বিসিএস সমাধান','secondary','https://biddabari.com/bcs-question-bank/40th-bcs-question-solution')");sid=con.execute('SELECT last_insert_rowid()').fetchone()[0]
for num in ('৩','৫'):
 con.execute('INSERT INTO exam_appearances(question_id,exam_name,exam_date,source_id,evidence_status,note) VALUES (?,?,?,?,?,?)',('shekor-p2-q'+num,'৪০তম বিসিএস',None,sid,'secondary_reported','সেকেন্ডারি সূত্র একই প্রশ্নের দাবি করে; মূল প্রশ্নপত্র স্বাধীনভাবে পাওয়া যায়নি।'))
con.execute("UPDATE questions SET answer_verification='disputed' WHERE id=?",('shekor-p2-q৩',))
con.commit()
assert con.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
assert con.execute('SELECT COUNT(*) FROM pages').fetchone()[0]==963
try:
 con.execute("INSERT INTO exam_appearances(question_id,exam_name,source_id,evidence_status) VALUES (?,?,?,?)",('shekor-p2-q৩','৪০তম বিসিএস',sid,'official_paper_verified'))
 raise RuntimeError('Source validation trigger did not reject secondary source')
except sqlite3.IntegrityError:pass
print('database created:',out,'pages:',con.execute('SELECT COUNT(*) FROM pages').fetchone()[0], 'OCR at snapshot:',con.execute("SELECT COUNT(*) FROM pages WHERE status='ocr_unverified'").fetchone()[0],'sample questions:',con.execute('SELECT COUNT(*) FROM questions').fetchone()[0]);con.close()
