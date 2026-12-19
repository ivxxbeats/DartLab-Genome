import unittest
from fractions import Fraction as F
from continuous_solvers import game,consensus
from engine_improvements import queue_mmc
class ContinuousTests(unittest.TestCase):
    def test_game(self):
        for m in ([[1,-1],[-1,1]],[[999999999,999999998.9999999],[999999998.9999998,999999999]]):
            r=game(m,63);p,q=([F(x) for x in r[k]] for k in ("row_policy_exact","column_policy_exact"))
            gap=max(sum(F(x)*y for x,y in zip(row,q)) for row in m)-min(sum(F(x)*y for x,y in zip(col,p)) for col in zip(*m))
            self.assertEqual(gap,F(r["gap_exact"]))
            self.assertLessEqual(r["iterations"],63)
    def test_consensus(self):
        self.assertEqual(consensus([1,1],[])["status"],"ABSTAIN")
        r=consensus([1,3],[[0,1],[1,0]])
        self.assertEqual(r["status"],"converged")
        self.assertEqual(r["normalized_error_exact"],"0")
    def test_multiserver(self):
        self.assertEqual(queue_mmc(2,2,2)["W"],"2/3")
        self.assertEqual(queue_mmc("3999999/1000000",2,2)["status"],"reference")
