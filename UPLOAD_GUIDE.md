# UPSC Intelligence System

The initial application bundle is prepared separately as `upsc-intelligence-complete.zip`.

## Install
1. Download the ZIP bundle from the ChatGPT conversation.
2. Extract its `upsc-intelligence/` directory.
3. Upload the extracted directory contents to this repository root, preserving paths.
4. In a Python 3.11+ environment run:

```bash
pip install -r requirements.txt
python scripts/init_db.py
python scripts/seed_psir.py
python -m unittest discover -s tests -v
streamlit run dashboard/app.py --server.address 0.0.0.0 --server.port 8501
```

The application is source-first and does not include unverified PYQ text. Populate it with official UPSC documents and review extracted text and syllabus mappings before analysing trends. Never commit API keys, private notes, downloaded copyrighted books, or the local SQLite database.
