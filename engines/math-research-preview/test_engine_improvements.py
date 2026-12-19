import unittest
from engine_improvements import *
class Improvements(unittest.TestCase):
    def test_game(self):
        r=adaptive_game([[1,-1],[-1,1]],10)
        self.assertEqual(r["status"],"certified_tolerance")
        self.assertLessEqual(r["total_iterations"],10)
    def test_consensus(self):
        self.assertEqual(consensus_diagnostics([1,3],[[0,1],[1,0]])["target_exact"],"2")
    def test_queue(self):
        self.assertEqual(queue_mmc(2,4,1)["W"],"1/2")
        self.assertEqual(queue_mmc(8,4,2)["status"],"ABSTAIN")
        self.assertEqual(queue_mmc(2,2,2)["wait_probability"],"1/3")
    def test_graph(self):
        r=resilience(4,[[0,1],[1,2],[2,3]])
        self.assertEqual(r["articulation_points"],[1,2])
        self.assertEqual(len(r["bridges"]),3)
    def test_causal(self):
        self.assertEqual(stratified_diagnostics([[[1,2],[4,5]]])["ate_exact"],"3")
        self.assertEqual(stratified_diagnostics([[[1],[4]]])["status"],"ABSTAIN")
    def test_ramsey(self):
        self.assertEqual(ramsey_pruned(5)["status"],"COUNTEREXAMPLE")
        self.assertEqual(ramsey_pruned(6)["status"],"EXHAUSTED")
    def test_exact(self):
        self.assertEqual(solve([[3]],[1])["solution"],["1/3"])
