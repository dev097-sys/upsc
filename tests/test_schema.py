import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine.db import init_db,connect
class SchemaTests(unittest.TestCase):
    def test_tables(self):
        init_db()
        with connect() as c:
            names={r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        for n in ["sources","syllabus_nodes","questions","question_topic_map","learner_attempts","learning_items"]:
            self.assertIn(n,names)
if __name__=="__main__": unittest.main()
