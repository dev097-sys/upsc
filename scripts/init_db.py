from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine.db import init_db,DB_PATH
init_db()
print("Database ready:",DB_PATH)
