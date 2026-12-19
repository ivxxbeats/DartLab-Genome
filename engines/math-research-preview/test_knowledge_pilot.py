import unittest,tempfile
from pathlib import Path
from knowledge_pilot import Pilot
class PilotTests(unittest.TestCase):
    def test_scope_restart_and_abstention(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"pilot.sqlite"
            p=Pilot(path)
            key,a=p.plan("queue_mm1",["queue"])
            self.assertEqual(a["action"],"human_review")
            self.assertFalse(a["execution_allowed"])
            self.assertEqual(p.plan("ramsey",["queue"])[1]["action"],"ABSTAIN")
            with self.assertRaises(ValueError):p.plan("causal",["queue"])
            p.close();p=Pilot(path)
            self.assertEqual(p.plan("queue_mm1",["queue"])[0],key)
            self.assertEqual(p.db.execute("SELECT count(*) FROM plans").fetchone()[0],2)
            p.close()
