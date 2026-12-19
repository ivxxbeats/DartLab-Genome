import json,random,time
from fractions import Fraction as F
import networkx as nx
from b3_candidates import connectivity,lp_game
from execution_registry import execute
rng=random.Random(273099);rows=[]
for i in range(120):
    n=2+i%4;m=2+(i//4)%4
    a=[[rng.randint(-20,20) for j in range(m)] for k in range(n)]
    t=time.perf_counter_ns();old=execute("ai-regret-matching",[a,512])["result"];old_ns=time.perf_counter_ns()-t
    t=time.perf_counter_ns();new=lp_game(a);new_ns=time.perf_counter_ns()-t
    assert new["certified"]
    rows.append(dict(matrix=a,old=old,new=new,old_ns=old_ns,new_ns=new_ns))
g=nx.gnm_random_graph(20000,150000,seed=273099)
assert connectivity(len(g),list(g.edges()))==sorted(map(len,nx.connected_components(g)),reverse=True)
with open("alpha-b3-candidates.json","w") as f:json.dump(dict(games=rows,graph=dict(nodes=len(g),edges=g.number_of_edges(),match=True),scope="constructed graph; LP candidate not production promotion"),f)
