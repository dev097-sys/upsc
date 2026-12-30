from pathlib import Path
import sqlite3
ROOT=Path(__file__).resolve().parents[1]
DB_PATH=ROOT/"data"/"database"/"upsc.db"
def connect():
    DB_PATH.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(DB_PATH)
    c.row_factory=sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c
def init_db():
    with connect() as c:
        c.executescript((ROOT/"engine"/"schema.sql").read_text(encoding="utf-8"))
        defaults={"schema_version":"1","target_year_start":"2017","target_year_end":"2026","optional_subject":"Political Science and International Relations"}
        for k,v in defaults.items():
            c.execute("INSERT OR IGNORE INTO app_meta(key,value) VALUES(?,?)",(k,v))
