"""Sync provisional per-page OCR into the local SQLite working database.
Never overwrite reviewed text, questions, answer/appearance verification or page status.
Run again as OCR progresses. Missing/corrupt/partially written JSON is skipped.
"""
from pathlib import Path
import sqlite3,json
R=Path('/home/user/book-transcription');con=sqlite3.connect(R/'book-work-in-progress.sqlite')
updated=errors=0
for book in ('shekor','mp3'):
 for p in (R/book).glob('[0-9][0-9][0-9][0-9].json'):
  try:
   data=json.loads(p.read_text());page=int(p.stem)
   if data['bookId']!=book or int(data['pdfPage'])!=page or not isinstance(data['text'],str):raise ValueError('wrong page identity')
   existing=con.execute('SELECT status,raw_ocr FROM pages WHERE book_id=? AND pdf_page=?',(book,page)).fetchone()
   if not existing:raise ValueError('unknown page')
   # Raw OCR is machine output: update independently of the separately preserved reviewed text.
   # Never downgrade a reviewed or verified page due to a new OCR run.
   newstatus='ocr_unverified' if existing[0]=='pending' else existing[0]
   if existing[1]!=data['text'] or existing[0]!=newstatus:
    con.execute('UPDATE pages SET raw_ocr=?,status=? WHERE book_id=? AND pdf_page=?',(data['text'],newstatus,book,page));updated+=1
  except (OSError,ValueError,KeyError,json.JSONDecodeError) as ex:
   print('Skipped',p,ex);errors+=1
con.commit();assert con.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
print('OCR page records updated:',updated,'skipped:',errors)
for row in con.execute('SELECT book_id,status,count(*) FROM pages GROUP BY book_id,status ORDER BY book_id,status'):print(*row)
con.close()
