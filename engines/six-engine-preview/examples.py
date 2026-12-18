"""Synthetic, offline examples; no external datasets or models."""
import json
from regret_matching import regret
from push_sum import push_sum
from ramsey import ramsey
from connectivity import graph
from queue_mm1 import queue
from causal import estimate

def cases():
    p=dict(treatment='t',outcome='y',estimand='ATE',selection='unselected',confounders=[],mediators=[],colliders=[],adjust=[],observed=['t','y'],edges=[['t','y']])
    p.update(dict.fromkeys(['consistency','exchangeability','measurement','temporal_order','no_interference','positivity'],True))
    return {'regret_matching':(regret, (dict(payoffs=[[3,0],[0,1]],steps=10000),)),
            'push_sum':(push_sum,(dict(initial=[0,1,8],edges=[[0,1],[1,2],[2,0],[0,2]],steps=100),)),
            'ramsey':(ramsey,(dict(nodes=6),)),
            'connectivity':(graph,(dict(nodes=4,edges=[[0,1],[1,2],[2,3]],removed=[1]),)),
            'queue_mm1':(queue,(dict(arrival_rate=3,service_rate=5),)),
            'causal':(estimate,(p,[{'t':0,'y':1},{'t':1,'y':4}]))}

if __name__=='__main__':
    print(json.dumps({k:f(*args) for k,(f,args) in cases().items()},indent=2,allow_nan=False,sort_keys=True))
