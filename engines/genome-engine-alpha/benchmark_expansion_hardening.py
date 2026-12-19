import json,time,statistics,random
from fractions import Fraction as F
import math_expansion as E
import optimized_expansion as O
from isolated_expansion import run
cases=[("congruence",[1,10**80-1,10**80],[10**80-1,10**80]),("integer_roots",[[0]*32+[1],1000],[0]),("recurrence",[[1]*8,[1]+[0]*7,256],"1"),("interpolate",[list(range(16)),list(range(16))],["0","1"]+["0"]*14),("horn",[list(range(128)),[[list(range(128)),128+i] for i in range(256)]],[list(range(384)),[[i,128+i] for i in range(256)]]),("dpll",[16,[[i] for i in range(1,17)]*8],[True]*16),("assignment",[[[0 if i==j else 1 for j in range(12)] for i in range(12)]],["0",list(range(12))])]
rows=[]
for name,args,expected in cases:
    r=run([name,args]);rows.append(dict(engine=name,inputs=args,actual=r,expected=expected,passed=r=={"status":"OK","result":expected}))
# Zero wall budget reliably exercises timeout path for a fresh worker.
r=run(["integer_roots",[[0]*32+[1],1000]],timeout=0)
rows.append(dict(engine="timeout",actual=r,passed=r["status"]=="TIMEOUT"))
rng=random.Random(27111)
for i in range(100):
    p=[str(F(rng.randint(-9,9),rng.randint(1,9))) for _ in range(1+i%32)]+["1"]
    times={};outputs={}
    for label,fn in ([("baseline",E.integer_roots),("candidate",O.integer_roots)] if i%2 else [("candidate",O.integer_roots),("baseline",E.integer_roots)]):
        t=time.perf_counter_ns();outputs[label]=fn(p,1000);times[label]=time.perf_counter_ns()-t
    rows.append(dict(engine="root_comparison",inputs=p,outputs=outputs,ns=times,passed=outputs["baseline"]==outputs["candidate"]))
with open("alpha-expansion-hardening.json","w") as f:json.dump(dict(seed=27111,records=rows),f)
assert all(r["passed"] for r in rows)
