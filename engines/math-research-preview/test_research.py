import unittest
import tempfile
from pathlib import Path
from sequence_research import greedy, verify, analyze
from graph_research import planarity, covers, invariants, isomorphic
from evidence import record, verify_record

class ResearchTests(unittest.TestCase):
    def test_sequences(self):
        for rule in ("sum_free","three_ap_free"):
            r=greedy(100,rule)
            self.assertEqual(r,greedy(100,rule))
            self.assertTrue(verify(r["terms"],rule))
            self.assertEqual(analyze(r["terms"],100)["checkpoints"][-1]["density"],r["density"])
        self.assertEqual(greedy(10)["terms"],[1,3,5,7,9])
        self.assertFalse(verify([1,2],"sum_free"))
        self.assertFalse(verify([1,2,3],"three_ap_free"))
    def test_planarity(self):
        self.assertTrue(planarity(3,[(0,1),(1,2),(2,0)])["planar"])
        self.assertFalse(planarity(5,[(i,j) for i in range(5) for j in range(i+1,5)])["planar"])
        self.assertFalse(planarity(6,[(i,j) for i in range(3) for j in range(3,6)])["planar"])
    def test_covers(self):
        rows=list(covers(3,[(0,1),(1,2),(0,2)],2,8))
        self.assertEqual(len(rows),8)
        self.assertEqual(sum(r["connected"] for r in rows),4)
        self.assertTrue(all(r["planar"] for r in rows))
    def test_invariants(self):
        self.assertEqual(invariants(3,[(0,1),(1,2),(2,0)])["triangles"],1)
        self.assertTrue(isomorphic(3,[(0,1)],3,[(1,2)]))
    def test_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"engine.py"
            p.write_text("example")
            r=record(p,{"x":1},{"y":2})
            self.assertTrue(verify_record(r))
            self.assertEqual(r["record"]["status"],"quarantined")
            r["record"]["outputs"]["y"]=3
            self.assertFalse(verify_record(r))

if __name__=="__main__":
    unittest.main()
