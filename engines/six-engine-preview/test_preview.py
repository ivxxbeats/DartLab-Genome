import unittest, math
from regret_matching import regret
from push_sum import push_sum
from ramsey import ramsey
from connectivity import graph
from queue_mm1 import queue
from causal import estimate
class Preview(unittest.TestCase):
 def test_regret(self):
  r=regret(dict(payoffs=[[3,0],[0,1]],steps=10000)); self.assertLess(r['duality_gap'],.06); self.assertAlmostEqual(r['lower_value'],.75,delta=.06)
 def test_consensus(self):
  r=push_sum(dict(initial=[0,1,8],edges=[[0,1],[1,2],[2,0],[0,2]],steps=100)); self.assertLess(r['max_error'],1e-8)
 def test_disconnected(self):
  self.assertGreater(push_sum(dict(initial=[0,1,8],edges=[],steps=10))['max_error'],1)
 def test_ramsey(self):
  self.assertEqual(ramsey(dict(nodes=5))['status'],'COUNTEREXAMPLE'); self.assertEqual(ramsey(dict(nodes=6))['colourings_examined'],16384)
 def test_graph(self):
  self.assertEqual(graph(dict(nodes=4,edges=[[0,1],[1,2],[2,3]],removed=[1]))['component_sizes'],[2,1])
 def test_queue(self):
  r=queue(dict(arrival_rate=3,service_rate=5));self.assertAlmostEqual(r['mean_wait_queue'],.3);self.assertAlmostEqual(r['mean_system_time'],.5);self.assertIsNone(queue(dict(arrival_rate=5,service_rate=5))['mean_system_time'])
 def test_causal(self):
  p=dict(treatment='t',outcome='y',estimand='ATE',selection='unselected',confounders=[],mediators=[],colliders=[],adjust=[],observed=['t','y'],edges=[['t','y']]);p.update(dict.fromkeys(['consistency','exchangeability','measurement','temporal_order','no_interference','positivity'],True));self.assertEqual(estimate(p,[{'t':0,'y':1},{'t':1,'y':4}])['estimate'],3);self.assertEqual(estimate(p,[{'t':1,'y':4}])['status'],'ABSTAIN')
if __name__=='__main__':unittest.main()
