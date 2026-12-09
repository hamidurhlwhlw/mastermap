"""Fail closed: a partial OCR work database is not a completed book release.
Run with the path to a candidate SQLite database. Does not test APK installation.
"""
import sqlite3,sys,json
from pathlib import Path
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/home/user/book-transcription/book-work-in-progress.sqlite')
con=sqlite3.connect(f'file:{p}?mode=ro',uri=True);issues=[]
if con.execute('PRAGMA integrity_check').fetchone()[0]!='ok':issues.append('SQLite integrity failure')
if con.execute('PRAGMA foreign_key_check').fetchall():issues.append('Foreign key failures')
books={r[0]:r[1] for r in con.execute('SELECT id,pages FROM books')};expected={'shekor':420,'mp3':543}
if books!=expected:issues.append(f'Wrong book inventory: {books}')
for bid,n in expected.items():
 pages=con.execute('SELECT COUNT(*),MIN(pdf_page),MAX(pdf_page),SUM(status="fully_verified"),SUM(CASE WHEN status="fully_verified" AND (reviewed_text IS NULL OR length(trim(reviewed_text))=0) THEN 1 ELSE 0 END) FROM pages WHERE book_id=?',(bid,)).fetchone()
 if pages[:3]!=(n,1,n):issues.append(f'{bid}: incomplete or incorrect page inventory: {pages}')
 if pages[3]!=n:issues.append(f'{bid}: only {pages[3] or 0}/{n} pages fully verified')
 if pages[4]:issues.append(f'{bid}: {pages[4]} verified pages lack reviewed text (blank pages need explicit review record)')
q=con.execute('SELECT COUNT(*) FROM questions').fetchone()[0]
if not q:issues.append('No structured questions')
checks=[('unreviewed question transcription',"SELECT COUNT(*) FROM questions WHERE transcription_status!='reviewed'"),('answers not independently verified',"SELECT COUNT(*) FROM questions WHERE answer_verification!='verified'"),('questions without options',"SELECT COUNT(*) FROM questions q WHERE NOT EXISTS (SELECT 1 FROM options o WHERE o.question_id=q.id)"),('question answer label missing or inconsistent',"SELECT COUNT(*) FROM questions q WHERE q.book_answer_label IS NULL OR NOT EXISTS (SELECT 1 FROM options o WHERE o.question_id=q.id AND o.label=q.book_answer_label)"),('questions with no exam-evidence record',"SELECT COUNT(*) FROM questions q WHERE NOT EXISTS (SELECT 1 FROM exam_appearances e WHERE e.question_id=q.id)"),('invalid official appearance claims',"SELECT COUNT(*) FROM exam_appearances e JOIN sources s ON s.id=e.source_id WHERE e.evidence_status='official_paper_verified' AND s.source_type!='official_question_paper'")]
for label,sql in checks:
 n=con.execute(sql).fetchone()[0]
 if n:issues.append(f'{label}: {n}')
# Exam name can be genuinely unknown; entries remain honest, no fabricated provenance.
print(json.dumps({'release_ready':not issues,'database':str(p),'total_pages':sum(books.values()),'structured_questions':q,'blocking_issues':issues,'note':'Data completeness only; APK build, offline operation, UI, safety and device installation require separate tests.'},ensure_ascii=False,indent=2));con.close();sys.exit(1 if issues else 0)
