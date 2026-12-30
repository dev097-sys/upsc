import argparse,csv,hashlib,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine.db import init_db,connect
p=argparse.ArgumentParser()
p.add_argument("csv_file")
a=p.parse_args()
init_db()
required={"exam_year","stage","paper_code","question_number","question_text"}
with open(a.csv_file,encoding="utf-8-sig",newline="") as f:
    r=csv.DictReader(f)
    missing=required-set(r.fieldnames or [])
    if missing: raise SystemExit("Missing columns: "+", ".join(sorted(missing)))
    count=0
    with connect() as c:
        for row in r:
            key="|".join(row[k].strip() for k in ("exam_year","stage","paper_code","question_number"))
            qid="Q-"+hashlib.sha256(key.encode()).hexdigest()[:16]
            cur=c.execute("INSERT OR IGNORE INTO questions(question_id,exam_year,stage,paper_code,question_number,question_text,question_language,source_id,page_number) VALUES(?,?,?,?,?,?,?,?,?)",(qid,int(row["exam_year"]),row["stage"],row["paper_code"],row["question_number"],row["question_text"],row.get("question_language") or "English",row.get("source_id") or None,int(row["page_number"]) if row.get("page_number") else None))
            count+=cur.rowcount
print("Imported new questions:",count)
