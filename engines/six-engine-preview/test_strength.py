import unittest, math
from causal import identify, estimate
from connectivity import graph
from queue_mm1 import queue
from regret_matching import regret
from push_sum import push_sum
from ramsey import ramsey

def protocol():
 p=dict(treatment='t',outcome='y',estimand='ATE',selection='unselected',confounders=['z'],mediators=[],colliders=[],adjust=['z'],observed=['t','y','z'],edges=[['z','t'],['z','y'],['t','y']]);p.update(dict.fromkeys(['consistency','exchangeability','measurement','temporal_order','no_interference','positivity'],True));return p
class Strength(unittest.TestCase):
 def test_confounding(self):
  rows=[dict(t=t,y=10*z+3*t,z=z) for z in (0,1) for t in (0,1) for _ in range(1+3*(t==z))]
  r=estimate(protocol(),rows);self.assertEqual(r['estimate'],3);self.assertEqual(r['ipw'],3)
 def test_abstentions(self):
  for change in [dict(adjust=[]),dict(selection='selected'),dict(exchangeability=False),dict(edges=[['z','t'],['z','y'],['t','y'],['y','t']]),dict(observed=['t','y']),dict(mediators=['z'])]:
   p=protocol();p.update(change);self.assertEqual(identify(p)['status'],'ABSTAIN',change)
  self.assertEqual(estimate(protocol(),[dict(t=0,y=1,z=0),dict(t=1,y=4,z=1)])['status'],'ABSTAIN')
 def test_invalid_protocol(self):
  for change in [dict(edges=[['z']]),dict(adjust=[[]]),dict(observed=['t']*129),dict(treatment=True),dict(edges=[['z','t']]*2)]:
   p=protocol();p.update(change)
   with self.assertRaises(ValueError):identify(p)
 def test_invalid_rows(self):
  for row in [dict(t=True,y=1,z=0),dict(t=0,y=float('nan'),z=0),dict(t=0,y=10**400,z=0),dict(t=0,y=1,z=[]),dict(t=0,y=1),None]:
   with self.assertRaises(ValueError):estimate(protocol(),[row])
 def test_max_graph(self):
  self.assertEqual(graph(dict(nodes=10000,edges=[[i,i+1] for i in range(9999)]))['component_sizes'],[10000])
 def test_max_causal(self):
  r=estimate(protocol(),[dict(t=i%2,y=3*(i%2),z=0) for i in range(10000)]);self.assertEqual(r['ipw'],3)
 def test_max_game(self):
  r=regret(dict(payoffs=[[1]*16 for _ in range(16)],steps=10000));self.assertAlmostEqual(r['duality_gap'],0);self.assertAlmostEqual(sum(r['row_policy']),1)
 def test_max_consensus(self):
  r=push_sum(dict(initial=list(range(128)),edges=[[i,(i+j)%128] for i in range(128) for j in range(32)],steps=1000));self.assertLess(r['max_error'],1e-8)
 def test_queue_boundary(self):
  m=1.;a=math.nextafter(m,0.);r=queue(dict(arrival_rate=a,service_rate=m));self.assertTrue(r['stable']);self.assertEqual(r['mean_system_time'],1/(m-a))
 def test_missing_initial(self):
  with self.assertRaises(ValueError):push_sum(dict(edges=[],steps=1))
