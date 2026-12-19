import unittest
from fractions import Fraction as F
from itertools import product
import alpha_solvers as new
import continuous_solvers as old
class Tests(unittest.TestCase):
    def test_exact(self):
        for a,b,c,d in product(range(-2,3),repeat=4):
            r=new.exact_game_2x2([[a,b],[c,d]])
            p,z=map(F,r["row_policy_exact"]);q,w=map(F,r["column_policy_exact"])
            self.assertEqual(p+z,1);self.assertEqual(q+w,1)
            self.assertGreaterEqual(min(p,z,q,w),0)
            self.assertEqual(max(a*q+b*w,c*q+d*w),min(a*p+c*z,b*p+d*z))
    def test_retention(self):
        for m in [[[1,0],[0,1]],[[3,-2],[1,4]],[[1,2,3],[4,0,2]]]:
            for b in [3,7,15,31,63]:
                self.assertLessEqual(F(new.game(m,b)["normalized_gap_exact"]),F(old.game(m,b)["normalized_gap_exact"]))
    def test_consensus(self):
        self.assertEqual(new.consensus([1,2],[])["status"],"ABSTAIN")
        self.assertEqual(new.consensus([1,3],[[0,1],[1,0]])["status"],"converged")
if __name__=="__main__":unittest.main()
