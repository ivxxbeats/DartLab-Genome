"""Paired warm workload measurements; cold process measurements remain separate."""
import json,time,statistics,random
from resource_candidate_worker import execute
rng=random.Random(273082)
cases=[]
for n in (10,1000,10000):
    cases.append(("graph-connectivity",[dict(nodes=n,edges=[[i,i+1] for i in range(n-1)])],n))
for n in (2,6,10):
    cases.append(("exact-assignment",[[[rng.randint(-100,100) for _ in range(n)] for _ in range(n)]],n))
for n in (2,6,10):
    cases.append(("game-shapley-core",[n,[i.bit_count()**2 for i in range(1<<n)]],n))
rows=[]
for name,args,n in cases:
    reference=execute(name,args,"old",1)["result"]
    assert execute(name,args,"new",1)["result"]==reference
    for i in range(15):
        pair={}
        for mode in (("old","new") if i%2==0 else ("new","old")):
            start=time.perf_counter_ns();r=execute(name,args,mode,3);pair[mode]=time.perf_counter_ns()-start
            assert r["result"]==reference
        rows.append(dict(engine=name,size=n,inputs=args,repeat=i,**pair))
summary=[]
for name,args,n in cases:
    ratios=[r["old"]/r["new"] for r in rows if r["engine"]==name and r["size"]==n]
    boot=sorted(statistics.median(rng.choices(ratios,k=len(ratios))) for _ in range(2000))
    summary.append(dict(engine=name,size=n,median_speedup=statistics.median(ratios),bootstrap_95=[boot[50],boot[1949]],decision="review_candidate" if boot[50]>1.1 else "retain_original"))
with open("alpha-tier-performance.json","w") as f:json.dump(dict(records=rows,summary=summary,scope="three engines, warm in-process measurements including dispatch; bootstrap descriptive only; no promotion"),f)
