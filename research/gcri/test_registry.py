import copy
import sqlite3
import tempfile
import unittest
from pathlib import Path
from registry import ingest,summary

def receipt():
    return dict(schema_version=1,evidence_type="synthetic_regression",knowledge_status="quarantined",revision="test",python="test",platform="test",run_id="1",source_sha256={"test":"0"*64},passed=True,records=[dict(engine="test",inputs=[1],reference="oracle",output=1,passed=True)])

class RegistryTests(unittest.TestCase):
    def test_restart_dedup_failure(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"registry.db"
            r=receipt()
            with sqlite3.connect(path) as db:
                ingest(db,r)
            with sqlite3.connect(path) as db:
                ingest(db,r)
                r["run_id"]="2"
                ingest(db,r)
                self.assertEqual(summary(db)["experiments"],1)
                self.assertEqual(summary(db)["evidence"],1)
                self.assertEqual(summary(db)["runs"],2)
                r["run_id"]="3"
                r["records"][0].update(passed=False,output=0)
                r["passed"]=False
                ingest(db,r)
                self.assertEqual(summary(db)["failed_evidence"],1)
                self.assertEqual(summary(db)["evidence"],2)
    def test_reject_promotion(self):
        with sqlite3.connect(":memory:") as db:
            r=receipt();r["knowledge_status"]="trusted"
            with self.assertRaises(ValueError):ingest(db,r)
    def test_inconsistent(self):
        with sqlite3.connect(":memory:") as db:
            r=receipt();r["passed"]=False
            with self.assertRaises(ValueError):ingest(db,r)
    def test_atomic_rollback(self):
        with sqlite3.connect(":memory:") as db:
            r=receipt();del r["source_sha256"]
            with self.assertRaises(KeyError):ingest(db,r)
            self.assertEqual(summary(db)["runs"],0)
if __name__=="__main__":unittest.main()
