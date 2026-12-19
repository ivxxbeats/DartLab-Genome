import unittest
from pathlib import Path
from evidence import record
from integrity_registry import Registry
from exact_research import solve

class IntegrityTests(unittest.TestCase):
    def test_revocation(self):
        r=Registry()
        a=r.add(record(__file__,1,2))
        b=r.add(record(__file__,2,3),[a])
        c=r.add(record(__file__,3,4),[b])
        self.assertIn("determinism",r.blockers(c))
        r.revoke(a)
        self.assertEqual(r.status(c),"revoked")
        with self.assertRaises(ValueError):
            r.add(record(__file__,4,5),[c])
    def test_duplicate_and_missing(self):
        r=Registry()
        e=record(__file__,1,2)
        r.add(e)
        with self.assertRaises(ValueError):
            r.add(e)
        with self.assertRaises(ValueError):
            r.add(record(__file__,2,3),["missing"])
    def test_exact(self):
        self.assertEqual(solve([[2,1],[1,-1]],[1,0])["solution"],["1/3","1/3"])
        self.assertEqual(solve([[1,2],[2,4]],[1,2])["status"],"no_unique_solution")
        with self.assertRaises(ValueError):
            solve([[0.1]],[1])
