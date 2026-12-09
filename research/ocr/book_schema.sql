PRAGMA foreign_keys = ON;
-- Text-only source tracking. A page record by itself never implies verification.
CREATE TABLE books (
  id TEXT PRIMARY KEY, title TEXT NOT NULL, pages INTEGER NOT NULL CHECK(pages > 0), sha256 TEXT NOT NULL
);
CREATE TABLE pages (
  book_id TEXT NOT NULL REFERENCES books(id), pdf_page INTEGER NOT NULL CHECK(pdf_page > 0), printed_page TEXT,
  raw_ocr TEXT, reviewed_text TEXT, status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','ocr_unverified','transcription_reviewed','fully_verified')),
  PRIMARY KEY(book_id,pdf_page)
);
CREATE TABLE questions (
  id TEXT PRIMARY KEY, book_id TEXT NOT NULL, pdf_page INTEGER NOT NULL, book_question_number TEXT,
  question_text TEXT NOT NULL, explanation_text TEXT, book_answer_label TEXT,
  transcription_status TEXT NOT NULL CHECK(transcription_status IN ('draft','review_pending','reviewed')),
  answer_verification TEXT NOT NULL CHECK(answer_verification IN ('unverified','verified','disputed')),
  FOREIGN KEY(book_id,pdf_page) REFERENCES pages(book_id,pdf_page)
);
CREATE TABLE options (
  question_id TEXT NOT NULL REFERENCES questions(id) ON DELETE CASCADE, label TEXT NOT NULL, option_text TEXT NOT NULL,
  PRIMARY KEY(question_id,label)
);
CREATE TABLE sources (
  id INTEGER PRIMARY KEY, url TEXT, name TEXT NOT NULL, source_type TEXT NOT NULL CHECK(source_type IN ('book','official_question_paper','official_schedule','official_recruitment_notice','secondary')),
  published_date TEXT, memo TEXT
);
CREATE TABLE exam_appearances (
  id INTEGER PRIMARY KEY, question_id TEXT NOT NULL REFERENCES questions(id) ON DELETE CASCADE, exam_name TEXT NOT NULL,
  exam_date TEXT, source_id INTEGER NOT NULL REFERENCES sources(id), evidence_status TEXT NOT NULL CHECK(evidence_status IN ('book_reported','secondary_reported','official_paper_verified','disputed')),
  note TEXT
);
CREATE TRIGGER exam_appearance_evidence_insert BEFORE INSERT ON exam_appearances
WHEN NEW.evidence_status='official_paper_verified' AND (SELECT source_type FROM sources WHERE id=NEW.source_id) != 'official_question_paper'
BEGIN SELECT RAISE(ABORT,'official question paper required to verify question appearance'); END;
CREATE TRIGGER exam_appearance_evidence_update BEFORE UPDATE ON exam_appearances
WHEN NEW.evidence_status='official_paper_verified' AND (SELECT source_type FROM sources WHERE id=NEW.source_id) != 'official_question_paper'
BEGIN SELECT RAISE(ABORT,'official question paper required to verify question appearance'); END;
CREATE INDEX question_book_page ON questions(book_id,pdf_page);
CREATE INDEX appearance_exam ON exam_appearances(exam_name,exam_date);
