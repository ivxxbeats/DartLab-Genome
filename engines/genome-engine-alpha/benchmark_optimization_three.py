import random,json,time,statistics,itertools
from fractions import Fraction as F
from math import gcd
import exact_math_hardened as e
import math_expansion as m
import optimized_expansion as o
import engine_improvements as r
import optimization_candidates_three as c
rng=random.Random(27304);rows=[]
def pair(k,args,old,new,verify):
    out={}
    for label,fn in ([("old",old),("new",new)] if len(rows)%2==0 else [("new",new),("old",old)]):
        t=time.perf_counter_ns();v=fn(*args);out[label]=dict(ns=time.perf_counter_ns()-t,result=v)
    rows.append(dict(engine=k,inputs=args,passed=all(verify(v["result"]) for v in out.values()),**out))
for i in range(150):
    a,b=[rng.randint(-10**30,10**30) for _ in range(2)]
    if i%10==0:b=0
    pair("bezout",[a,b],e.bezout,c.bezout,lambda v:v[0]==gcd(a,b)==a*v[1]+b*v[2])
    a,b,k=rng.randint(-100,100),rng.randint(-100,100),rng.randint(1,100)
    ref=[x for x in range(k) if (a*x-b)%k==0]
    pair("congruence",[a,b,k],m.congruence,c.congruence,lambda v:(not ref) if v is None else list(range(v[0],k,v[1]))==ref)
    p=[rng.randint(-20,20) for _ in range(1+i%16)];p[-1]=p[-1] or 1
    if i%3==0:p=[0]+p
    bound=20+i%81
    ref=[x for x in range(-bound,bound+1) if sum(v*x**j for j,v in enumerate(p))==0]
    pair("roots",[p,bound],o.integer_roots,c.integer_roots,lambda v:v==ref)
    ref=[j*p[j] for j in range(1,len(p))]
    pair("derivative",[p],e.derivative,c.derivative,lambda v:v==ref)
    n=1+i%5;a=[rng.randint(-3,3) for _ in range(n)];b=[rng.randint(-2,2) for _ in range(n)];k=i%257
    ref=a[:]
    while len(ref)<=k:ref.append(sum(b[j]*ref[-j-1] for j in range(n)))
    pair("recurrence",[a,b,k],m.recurrence,c.recurrence,lambda v:v==ref[k])
    facts=[0];rules=[[[rng.randrange(12) for _ in range(i%3)],rng.randrange(12)] for _ in range(1+i%40)]
    def verify(v):
        known=set(facts)
        for j,h in v[1]:
            p,head=rules[j]
            if h!=head or h in known or not set(p)<=known:return False
            known.add(h)
        return sorted(known)==v[0] and all(h in known or not set(p)<=known for p,h in rules)
    pair("horn",[facts,rules],m.horn,c.horn,verify)
for i in range(30):
    n=3+i%4
    def verify(v):
        if n==6:return v["status"]=="EXHAUSTED" and not v["formal_kernel_verified"]
        red=set(map(tuple,v["red_edges"]))
        return v["status"]=="COUNTEREXAMPLE" and all(0<sum(e in red for e in itertools.combinations(t,2))<3 for t in itertools.combinations(range(n),3))
    pair("ramsey",[n],r.ramsey_pruned,c.ramsey_pruned,verify)
summary={k:{s:statistics.median(v[s]["ns"] for v in rows if v["engine"]==k) for s in ("old","new")} for k in sorted({v["engine"] for v in rows})}
with open("alpha-candidate-three.json","w") as f:json.dump(dict(seed=27304,records=rows,summary=summary,limitations="Ramsey six uses established R(3,3)=6, not independent exhaustive replay; derivative is unchanged control"),f,default=str)
assert all(v["passed"] for v in rows)
