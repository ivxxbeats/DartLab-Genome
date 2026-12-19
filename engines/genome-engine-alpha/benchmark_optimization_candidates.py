import json,time,random,statistics,itertools
from fractions import Fraction as F
import final_mathematics as old
import math_expansion as math_old
import optimization_candidates as new
rng=random.Random(27302);rows=[]
def pair(name,args,a,b,verify):
    out={}
    for label,fn in ([("old",a),("new",b)] if len(rows)%2==0 else [("new",b),("old",a)]):
        start=time.perf_counter_ns();v=fn(*args);out[label]=dict(ns=time.perf_counter_ns()-start,result=v)
    ok=out["old"]["result"]==out["new"]["result"] and verify(out["new"]["result"])
    rows.append(dict(engine=name,inputs=args,passed=ok,**out))
for i in range(100):
    n=1+i%10;v=[0]+[rng.randint(-30,30) for _ in range((1<<n)-1)]
    def verify(r):
        p=r["shapley"];d=max(v[s]-sum(p[j] for j in range(n) if s>>j&1) for s in range(1<<n))
        if n<=6:
            ref=[F(0)]*n;count=0
            for order in itertools.permutations(range(n)):
                s=0;count+=1
                for j in order:ref[j]+=v[s|1<<j]-v[s];s|=1<<j
            if p!=[x/count for x in ref]:return False
        return sum(p)==v[-1] and r["max_deficit"]==d and r["in_core"]==(d<=0)
    pair("shapley",[n,v],old.shapley_core,new.shapley_core,verify)
for i in range(200):
    xs=rng.sample(range(-40,41),1+i%16);ys=[rng.randint(-30,30) for x in xs]
    def verify(c):
        for x,y in zip(xs,ys):
            v=F(0)
            for j in range(len(c)-1,-1,-1):v=c[j]+(x-xs[j])*v
            if v!=y:return False
        return True
    pair("interpolation",[xs,ys],math_old.interpolate,new.interpolate,verify)
summary={k:{side:statistics.median(r[side]["ns"] for r in rows if r["engine"]==k) for side in ("old","new")} for k in ("shapley","interpolation")}
with open("alpha-candidate-comparison.json","w") as f:json.dump(dict(seed=27302,records=rows,summary=summary),f,default=str)
assert all(r["passed"] for r in rows)
