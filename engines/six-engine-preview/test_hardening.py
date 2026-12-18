import unittest,itertools,math
from regret_matching import regret
from push_sum import push_sum
from ramsey import ramsey
from connectivity import graph
from queue_mm1 import queue
from causal import estimate
class Hardening(unittest.TestCase):
 def test_invalid(self):
  for f,d in [(graph,dict(nodes=4.5,edges=[])),(graph,dict(nodes=4,edges=[[0,True]])),(graph,dict(nodes=4,edges=[[0,1,2]])),(queue,dict(arrival_rate=True,service_rate=5)),(queue,dict(arrival_rate='3',service_rate=5)),(queue,dict(arrival_rate=float('nan'),service_rate=5)),(regret,dict(payoffs=[[1]],steps=True)),(regret,dict(payoffs=[[1]],steps=10001)),(push_sum,dict(initial=[1],edges=[],steps=True)),(push_sum,dict(initial=[1],edges=[],steps=1001)),(ramsey,dict(nodes=4.5)),(ramsey,dict(nodes=7))]:
   with self.subTest(f=f.__name__,d=d),self.assertRaises(ValueError): f(d)
 def test_graph_reference(self):
  edges=list(itertools.combinations(range(4),2))
  for mask in range(64):
   es=[list(e) for i,e in enumerate(edges) if mask>>i&1]
   for removed in [[],[0],[1,2],list(range(4))]:
    live=set(range(4))-set(removed); groups=[{v} for v in live]
    for a,b in es:
     if a not in live or b not in live:continue
     x=next(g for g in groups if a in g);y=next(g for g in groups if b in g)
     if x is not y:groups.remove(y);x.update(y)
    self.assertEqual(graph(dict(nodes=4,edges=es,removed=removed))['component_sizes'],sorted(map(len,groups),reverse=True))
 def test_ramsey_witness(self):
  r=ramsey(dict(nodes=5));red={tuple(e) for e in r['red_edges']}
  for t in itertools.combinations(range(5),3):self.assertIn(sum(e in red for e in itertools.combinations(t,2)),(1,2))
 def test_queue_grid(self):
  for a,m in itertools.product([0,.1,1,3,5],[.1,1,5,10]):
   r=queue(dict(arrival_rate=a,service_rate=m));self.assertEqual(r['stable'],a<m)
   if a<m:self.assertAlmostEqual(r['mean_system_time']-r['mean_wait_queue'],1/m)
 def test_regret_bounds(self):
  for matrix,value in [([[1,-1],[-1,1]],0),([[3,0],[0,1]],.75),([[2,2],[1,1]],2)]:
   r=regret(dict(payoffs=matrix,steps=10000));self.assertLessEqual(r['lower_value'],value+1e-10);self.assertGreaterEqual(r['upper_value'],value-1e-10);self.assertLess(r['duality_gap'],.06)
 def test_consensus_reference(self):
  for xs in [[1,2,3],[-5,0,8],[4,4,4]]:
   r=push_sum(dict(initial=xs,edges=[[0,1],[1,2],[2,0]],steps=100));self.assertLess(r['max_error'],1e-8);self.assertLess(r['mass_error'],1e-8)
