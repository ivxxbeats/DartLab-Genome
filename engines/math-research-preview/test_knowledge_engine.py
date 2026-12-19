import tempfile
import unittest
from pathlib import Path
from knowledge_engine import execute_queue,challenge,REQUIRED
from persistent_registry import PersistentRegistry

class EngineKnowledgeTests(unittest.TestCase):
    def test_execution_and_restart(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"evidence.sqlite"
            db=PersistentRegistry(path); flags=dict.fromkeys(REQUIRED,True)
            a=execute_queue(dict(arrival_rate=2,service_rate=4),flags,db)
            self.assertEqual(a["output"]["status"],"quarantined")
            b=execute_queue(dict(arrival_rate=4,service_rate=4),flags,db)
            self.assertEqual(b["output"]["reason"],"unstable")
            c=execute_queue(dict(arrival_rate=2,service_rate=4),dict(flags,stationarity=False),db)
            self.assertEqual(c["output"]["reason"],"assumptions")
            t=challenge([1],0,[0,1],db)
            self.assertEqual(t["result"]["witness"],[1])
            db.close();db=PersistentRegistry(path)
            self.assertEqual(db.status(a["evidence_id"]),"quarantined")
            self.assertFalse(a["release_allowed"]);db.close()

    def test_repeated_observations(self):
        with tempfile.TemporaryDirectory() as d:
            db=PersistentRegistry(Path(d)/"db")
            try:
                flags=dict.fromkeys(REQUIRED,True)
                params=dict(arrival_rate=2,service_rate=4)
                a=execute_queue(params,flags,db,observation_id="trial:1")
                b=execute_queue(params,flags,db,observation_id="trial:2")
                self.assertNotEqual(a["evidence_id"],b["evidence_id"])
                with self.assertRaises(ValueError):
                    execute_queue(params,flags,db,observation_id="trial:1")
            finally:db.close()
