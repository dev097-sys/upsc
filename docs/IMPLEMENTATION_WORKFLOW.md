# Implementation workflow

1. Register each official source and record its exact URL, document year and verification status.
2. Download the source PDF into private storage; do not commit bulk copyrighted PDFs.
3. Run `python scripts/extract_pdf.py path/to/paper.pdf`. Review page boundaries and OCR any scanned pages separately.
4. Prepare `templates/questions.csv` with one row per question, preserving original wording and page references.
5. Run `python scripts/import_questions.py path/to/reviewed.csv`.
6. Create syllabus nodes from the official notification and record the source reference.
7. Map questions to primary and secondary topics; only human-verified mappings should affect trend analytics.
8. Keep a coverage report showing expected papers, downloaded papers, extracted papers, imported questions and verified mappings.
9. Back up the SQLite database regularly and keep the backup outside the public repository.
