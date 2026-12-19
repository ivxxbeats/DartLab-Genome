import unittest
from fractions import Fraction
from certified_solvers import certified_rmplus,adaptive_consensus

class SolverTests(unittest.TestCase):
    def test_gap(self):
        a=[[999999999.,999999999.0000001],[999999999.,999999999.]]
        r=certified_rmplus(a,300)
        p=list(map(Fraction,r["row_policy_exact"]))
        q=list(map(Fraction,r["column_policy_exact"]))
        self.assertEqual(sum(p),1)
        self.assertEqual(sum(q),1)
        lo=min(sum(p[i]*Fraction(a[i][j]) for i in range(2)) for j in range(2))
        hi=max(sum(q[j]*Fraction(a[i][j]) for j in range(2)) for i in range(2))
        self.assertEqual(Fraction(r["gap_exact"]),hi-lo)
    def test_ring(self):
        r=adaptive_consensus(list(range(8)),[[i,(i+1)%8] for i in range(8)])
        self.assertEqual(r["status"],"converged")
        self.assertLessEqual(Fraction(r["normalized_error_exact"]),Fraction(1e-6))
    def test_disconnected(self):
        self.assertEqual(adaptive_consensus([0,1],[],10)["status"],"budget_exhausted")
