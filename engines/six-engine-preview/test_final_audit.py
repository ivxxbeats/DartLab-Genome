import unittest, math, itertools, random
from fractions import Fraction
from test_strength import protocol
from causal import estimate
from connectivity import graph
from queue_mm1 import queue
from regret_matching import regret
from push_sum import push_sum
from ramsey import ramsey
class FinalAudit(unittest.TestCase):
 def test_causal_cancellation(self):
  rows=[dict(t=0,y=1e12,z=0),dict(t=0,y=math.nextafter(1e12,0),z=0),dict(t=1,y=1e12,z=0)]
  expected=float((Fraction(rows[0]['y'])-Fraction(rows[1]['y']))/2)
  for order in itertools.permutations(rows):
   r=estimate(protocol(),list(order)); self.assertEqual(r['estimate'],expected);self.assertEqual(r['ipw'],expected)
 def test_graph_exhaustive(self):
  edges=list(itertools.combinations(range(4),2))
  for mask in range(64):
   es=[list(e) for i,e in enumerate(edges) if mask>>i&1]
   for rm in range(16):
    remaining={i for i in range(4) if not rm>>i&1}; groups=[{i} for i in remaining]
    for a,b in es:
     if a in remaining and b in remaining:
      x=next(g for g in groups if a in g);y=next(g for g in groups if b in g)
      if x is not y: x.update(y);groups.remove(y)
    self.assertEqual(graph(dict(nodes=4,edges=es,removed=list(set(range(4))-remaining)))['component_sizes'],sorted(map(len,groups),reverse=True))
 def test_queue_fraction_reference(self):
  for m in (1e-9,1.,1e9):
   for a in (0.,m/2,math.nextafter(m,0),m):
    r=queue(dict(arrival_rate=a,service_rate=m));self.assertEqual(r['stable'],a<m)
    if a<m:self.assertTrue(math.isclose(r['mean_system_time'],float(1/(Fraction(m)-Fraction(a))),rel_tol=1e-15))
 def test_consensus_exact_step(self):
  x=[1e9,-1e9,1.]; edges=[[0,1],[1,2],[2,0],[0,2]];out=[{i} for i in range(3)]
  for a,b in edges:out[a].add(b)
  expected=[float(sum(Fraction(x[i])/len(out[i]) for i in range(3) if j in out[i])/sum(Fraction(1,len(out[i])) for i in range(3) if j in out[i])) for j in range(3)]
  r=push_sum(dict(initial=x,edges=edges,steps=1));self.assertTrue(all(math.isclose(a,b,rel_tol=1e-14,abs_tol=1e-7) for a,b in zip(expected,r['estimates'])))
 def test_ramsey_independent(self):
  for n in range(3,7):
   edges=list(itertools.combinations(range(n),2));tri=list(itertools.combinations(range(n),3));found=False
   for colors in itertools.product((0,1),repeat=len(edges)-1):
    c=dict(zip(edges,(0,)+colors))
    if all(len({c[e] for e in itertools.combinations(t,2)})==2 for t in tri):found=True;break
   self.assertEqual(ramsey(dict(nodes=n))['status']=='COUNTEREXAMPLE',found)
 def test_game_exact_bounds(self):
  for scale in (1e-9,1.,1e9/3):
   r=regret(dict(payoffs=[[3*scale,0],[0,scale]],steps=10000));v=.75*scale
   self.assertLessEqual(r['lower_value'],v);self.assertGreaterEqual(r['upper_value'],v);self.assertLess(r['duality_gap'],.02*scale)
 def test_oversize(self):
  for fn,d in [(graph,dict(nodes=10001,edges=[])),(ramsey,dict(nodes=7)),(regret,dict(payoffs=[[1]],steps=10001)),(push_sum,dict(initial=[1],edges=[],steps=1001)),(queue,dict(arrival_rate=1e10,service_rate=1))]:
   with self.assertRaises(ValueError):fn(d)
  with self.assertRaises(ValueError):estimate(protocol(),[{}]*10001)
