import unittest
from scientific_knowledge import *

class KnowledgeTests(unittest.TestCase):
    def test_screen(self):
        self.assertEqual(screen({"overlap":False})["status"],"ABSTAIN")
    def test_reference(self):
        self.assertEqual(queue_reference(2,4)["W"],"1/2")
        self.assertEqual(queue_reference(4,4)["status"],"ABSTAIN")
        self.assertEqual(model_analysis(2,4)["reference"]["L"],"1")
    def test_dimensions(self):
        self.assertFalse(dimensions([[1,0,0,0,0,0,0],[0,1,0,0,0,0,0]])["compatible"])
    def test_theorem(self):
        self.assertEqual(theorem_search([1],0,[0,1])["witness"],(1,))
        self.assertEqual(theorem_search([0],0,[0,1])["status"],"finite_domain_verified")
    def test_knowledge(self):
        self.assertEqual(retrieve(["queue"])[0]["status"],"quarantined")
        self.assertEqual(invalidated({"b":["a"],"c":["b"]},["a"]),["a","b","c"])
        self.assertEqual(strategy_summary([dict(strategy="s",success=False,evidence_id="x")])["strategies"]["s"]["successes"],0)
