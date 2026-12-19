"""Independent synthetic stress checks, not reproduction of unavailable submission fixtures."""
import json,random,math
from fractions import Fraction as F
from itertools import product
import alpha_solvers as a
import optimization_candidates_four as c
import optimization_candidates_two as b
import exact_math_hardened as e
import causal
rng=random.Random(27307);records=[]
def check(kind,inputs,ok,detail):
    records.append(dict(kind=kind,inputs=inputs,passed=bool(ok),detail=detail))
for i in range(200):
    scale=10.**(-12+i%19);offset=(0.,1.,1e8)[i%3]
    mat=[[offset+scale*rng.randint(-9,9) for j in range(2)] for k in range(2)]
    A=[list(map(F,row)) for row in mat]
    for budget in (8,32,128):
        for label,fn in (("baseline",a.game),("candidate",c.game)):
            r=fn(mat,budget);p=list(map(F,r["row_policy_exact"]));q=list(map(F,r["column_policy_exact"]))
            gap=max(sum(x*y for x,y in zip(row,q)) for row in A)-min(sum(x*y for x,y in zip(col,p)) for col in zip(*A))
            span=max(map(max,A))-min(map(min,A));norm=gap/(span or 1)
            check("game",[mat,budget,label],gap==F(r["gap_exact"]) and norm==F(r["normalized_gap_exact"]) and gap>=0 and sum(p)==sum(q)==1 and min(p+q)>=0 and (r["status"]!="certified_tolerance" or norm<=F(1,1000)),r)
for i in range(150):
    d=F(1,10**(1+i%12));A=[[1,1],[1,str(1+d)]];rhs=[2,str(2+d)]
    for label,fn in (("baseline",e.solve),("candidate",b.solve)):
        r=fn(A,rhs)
        check("near_singular",[A,rhs,label],r.get("status")=="unique" and list(map(F,r.get("solution",[])))==[F(1),F(1)],r)
for n in (2,3,8,16,32,64,128):
    for topology in ("ring","star","disconnected"):
        edges=[[i,(i+1)%n] for i in range(n)] if topology=="ring" else [[u,v] for i in range(1,n) for u,v in ((0,i),(i,0))] if topology=="star" else []
        initial=[(-1)**i*10**(i%9) for i in range(n)]
        for label,fn in (("baseline",a.consensus),("candidate",c.consensus)):
            r=fn(initial,edges,1000)
            if topology=="disconnected":ok=r["status"]=="ABSTAIN"
            else:
                target=sum(map(F,initial))/n;scale=max(map(abs,initial))
                err=max(abs(F(v)-target) for v in r["estimates"])/scale
                ok=err==F(r["normalized_error_exact"]) and (r["status"]!="converged" or err<=F(1e-6)) and r["weight_error"]<1e-8 and r["scaled_mass_error"]<1e-8
            check("network",[initial,edges,label],ok,r)
p=dict(treatment="t",outcome="y",estimand="ATE",selection="unselected",confounders=["z"],mediators=[],colliders=[],adjust=["z"],observed=["t","y","z"],edges=[["z","t"],["z","y"],["t","y"]],**{k:True for k in ("consistency","exchangeability","measurement","temporal_order","no_interference","positivity")})
for i in range(100):
    effect=i%11-5;rows=[dict(z=z,t=t,y=100*z+effect*t) for z,t in product(range(3),range(2)) for _ in range(1+((z+1)*(t+1)+i)%7)]
    for label,fn in (("baseline",causal.estimate),("candidate",c.estimate)):
        r=fn(p,rows);check("adjusted_causal",[p,rows,label],r.get("estimate")==effect and r.get("ipw")==effect,r)
        q=dict(p,adjust=[]);r=fn(q,rows);check("open_backdoor",[q,rows,label],r["status"]=="ABSTAIN",r)
        r=fn(p,[v for v in rows if not(v["z"]==0 and v["t"]==1)]);check("positivity",[i,label],r["status"]=="ABSTAIN",r)
with open("alpha-adversarial-b.json","w") as h:json.dump(dict(seed=27307,records=records,scope="synthetic exact certificates and negative controls; original bounty fixtures not obtained"),h,default=str)
failures=[r for r in records if not r["passed"]]
from collections import Counter
print("Validation totals:",len(records),"failed:",len(failures),"by category:",dict(Counter(r["kind"] for r in failures)))
for r in failures[:5]: print(json.dumps(r,default=str))
assert not failures
