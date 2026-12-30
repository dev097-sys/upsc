from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine.db import init_db,connect
init_db()
with connect() as c:
    tables=[r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")]
    print("OK; tables:",", ".join(tables))
