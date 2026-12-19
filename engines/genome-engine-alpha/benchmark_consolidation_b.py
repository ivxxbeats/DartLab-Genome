"""Repeated paired workloads; candidate decisions are evidence, not registry changes."""
import json,time,statistics,random,math
from fractions import Fraction as F
import optimization_candidates as c1
import optimization_candidates_two as c2
import optimization_candidates_three as c3
import optimization_candidates_four as c4
import exact_math_hardened as e
import math_expansion as m
import final_mathematics as f
import alpha_solvers as a
import queue_mm1,connectivity
rng=random.Random(27306)
cases=[
("interpolation",m.interpolate,c1.interpolate,[list(range(16)),list(range(16))]),
("horn",m.horn,c3.horn,[[0],[[[i],i+1] for i in reversed(range(100))]]),
("congruence",m.congruence,c3.congruence,[17,31,101]),
("assignment",m.assignment,c2.assignment,[[[rng.randint(-100,100) for j in range(10)] for i in range(10)]]),
("queue",queue_mm1.queue,c4.queue,[dict(arrival_rate=math.nextafter(1.,0.),service_rate=1.)]),
("identities",f.graph_identities,c4.graph_identities,[1000,"1/3"]),
("nash",f.pure_nash,c4.pure_nash,[[[rng.randint(-9,9) for j in range(32)] for i in range(32)] for k in range(2)]),
("graph",connectivity.graph,c4.graph,[dict(nodes=2000,edges=[[rng.randrange(2000),rng.randrange(2000)] for i in range(10000)])])]
rows=[]
for name,old,new,args in cases:
    ref=old(*args);assert new(*args)==ref
    repeats=3 if name in ("assignment","graph") else 30
    for i in range(15):
        out={}
        for label,fn in ([("old",old),("new",new)] if i%2==0 else [("new",new),("old",old)]):
            t=time.perf_counter_ns()
            for _ in range(repeats):v=fn(*args)
            out[label]=(time.perf_counter_ns()-t)/repeats
            assert v==ref
        rows.append(dict(engine=name,iteration=i,repeats=repeats,ns=out))
summary={}
for name,*_ in cases:
    ratios=[r["ns"]["old"]/r["ns"]["new"] for r in rows if r["engine"]==name]
    summary[name]=dict(median_speedup=statistics.median(ratios),wins=sum(v>1 for v in ratios),decision="candidate_for_review" if statistics.median(ratios)>=1.1 and sum(v>1 for v in ratios)>=12 else "retain_original")
# Independently recompute exact certificates for mixed-scale payoffs.
certificates=[]
for scale in (1e-12,1e-6,1.,1e6):
    for offset in (0.,1.,1e8):
        mat=[[offset+scale,offset-scale],[offset-scale,offset+scale]]
        for label,fn in (("baseline",a.game),("candidate",c4.game)):
            r=fn(mat,64);p=list(map(F,r["row_policy_exact"]));q=list(map(F,r["column_policy_exact"]))
            A=[list(map(F,row)) for row in mat]
            gap=max(sum(x*y for x,y in zip(row,q)) for row in A)-min(sum(x*y for x,y in zip(col,p)) for col in zip(*A))
            assert gap==F(r["gap_exact"]) and gap>=0 and sum(p)==sum(q)==1 and min(p+q)>=0
            certificates.append(dict(matrix=mat,mode=label,result=r,recomputed_gap=str(gap)))
with open("alpha-consolidation-b.json","w") as h:json.dump(dict(seed=27306,records=rows,summary=summary,certificates=certificates,scope="fixed repeated workloads; mixed-scale certificate regression, not reproduction of original bounty submission"),h,default=str)
