# UPSC Intelligence System

A source-first research and preparation workspace for UPSC Civil Services Examination.

## Coverage
- Prelims GS-I and CSAT
- Mains GS-I, GS-II, GS-III and GS-IV
- Essay and Interview
- Political Science and International Relations (PSIR), Papers I and II
- Target PYQ window: 2017–2026

## Run
Requires Python 3.11+.

```bash
pip install -r requirements.txt
python scripts/init_db.py
python -m unittest discover -s tests -v
streamlit run dashboard/app.py --server.address 0.0.0.0 --server.port 8501
```

Open the forwarded port in your cloud workspace. GitHub stores the source code; it does not itself host the Streamlit app. On an Android tablet, use a browser-based cloud Python workspace such as Codespaces if available.

## First-use workflow
1. Register official notifications, syllabus PDFs and question-paper PDFs in Sources.
2. Download the PDFs and extract selectable text. Scanned pages require OCR and manual review.
3. Prepare a reviewed CSV using `templates/questions.csv`.
4. Import questions with `python scripts/import_questions.py path/to/questions.csv`.
5. Add syllabus nodes and map questions to the relevant nodes.
6. Mark mappings verified only after checking the original paper.
7. Use Trends only after adequate source coverage and verified mappings exist.
8. Record learning items, revisions and attempts as those modules are populated.

## Evidence and data integrity
- No unverified historical PYQs are bundled.
- The 2017–2026 range is a target collection window, not a claim that all papers have been imported.
- Original question text, official answer keys, coaching explanations and AI suggestions must remain distinct.
- Only mappings marked `verified` are included in trend calculations.
- Frequency describes historical data; it does not predict future UPSC questions.
- PSIR starter headings are provisional taxonomy labels. Import and verify exact syllabus wording from the applicable official UPSC notification.

## Private data
Do not commit API keys, personal notes, mock results, downloaded copyrighted books or the local SQLite database. Keep downloaded PDFs and your working database in private storage.

## Current implementation status
The repository contains a runnable starter dashboard, SQLite schema, source/syllabus/question views, CSV import utility and schema test. Automated PDF ingestion, OCR, complete syllabus seeding, AI classification, bulk mapping UI and full performance workflows remain future implementation tasks. See `docs/IMPLEMENTATION_STATUS.md`.
