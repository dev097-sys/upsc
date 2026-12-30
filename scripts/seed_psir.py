import csv,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine.db import init_db,connect
ROOT=Path(__file__).resolve().parents[1]
init_db()
path=ROOT/"data"/"seed"/"psir_topic_starter.csv"
with path.open(encoding="utf-8-sig",newline="") as f, connect() as c:
    rows=csv.DictReader(f); count=0
    for r in rows:
        cur=c.execute("INSERT OR IGNORE INTO syllabus_nodes(node_id,parent_id,exam_stage,paper_code,subject,level,title,official_text,status) VALUES(?,?,?,?,?,?,?,?, 'draft')",(r["node_id"],r["parent_id"] or None,r["exam_stage"],r["paper_code"],r["subject"],int(r["level"]),r["title"],r["official_text"] or None))
        count+=cur.rowcount
print(f"Inserted {count} provisional PSIR topic headings. Verify all exact syllabus wording against the official notification.")
