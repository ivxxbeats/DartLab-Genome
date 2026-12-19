"""Independent reference campaign. Original bounty fixtures are not available."""
import json,random
from fractions import Fraction as F
from itertools import combinations
from scipy.optimize import linprog
from alpha_solvers import game
from optimization_candidates_four import game as candidate,estimate
from engine_improvements import ramsey_pruned
from causal import estimate as original
rng=random.Random(273081);records=[]
def record(kind,ok,**data):records.append(dict(kind=kind,passed=bool(ok),**data))
for n,m in [(2,3),(3,2),(4,4),(8,5),(16,16)]:
    for trial in range(20):
        A=[[rng.randint(-20,20) for _ in range(m)] for _ in range(n)]
        ref=linprog([0]*n+[-1],A_ub=[[-A[i][j] for i in range(n)]+[1] for j in range(m)],b_ub=[0]*m,A_eq=[[1]*n+[0]],b_eq=[1],bounds=[(0,None)]*n+[(None,None)],method="highs")
        assert ref.success
        for label,fn in (("baseline",game),("candidate",candidate)):
            previous=None
            for budget in (32,128,512):
                r=fn(A,budget);p=list(map(F,r["row_policy_exact"]));q=list(map(F,r["column_policy_exact"]))
                lo=min(sum(x*y for x,y in zip(col,p)) for col in zip(*A));hi=max(sum(x*y for x,y in zip(row,q)) for row in A)
                gap=hi-lo;norm=gap/(max(map(max,A))-min(map(min,A)) or 1)
                ok=sum(p)==sum(q)==1 and min(p+q)>=0 and gap==F(r["gap_exact"]) and norm==F(r["normalized_gap_exact"]) and float(lo)-1e-7<=-ref.fun<=float(hi)+1e-7 and (previous is None or norm<=previous) and (r["status"]!="certified_tolerance" or norm<=F(1,1000))
                record("rectangular_game",ok,matrix=A,budget=budget,mode=label,reference_value=-ref.fun,result=r);previous=norm
for n in range(3,7):
    edges=list(combinations(range(n),2));idx={e:i for i,e in enumerate(edges)}
    masks=[sum(1<<idx[e] for e in combinations(t,2)) for t in combinations(range(n),3)]
    count=0
    for bits in range(1<<len(edges)):
        if all(bits&mask not in (0,mask) for mask in masks):count+=1
    r=ramsey_pruned(n);red={tuple(e) for e in r["red_edges"]};bits=sum(1<<idx[e] for e in red)
    ok=(r["status"]=="EXHAUSTED" and count==0) or (r["status"]=="COUNTEREXAMPLE" and count>0 and all(bits&mask not in (0,mask) for mask in masks))
    record("ramsey_exhaustion",ok,n=n,colorings=1<<len(edges),valid_colorings=count,result=r)
p=dict(treatment="t",outcome="y",estimand="ATE",selection="unselected",confounders=["z"],mediators=[],colliders=[],adjust=["z"],observed=["t","y","z"],edges=[["z","t"],["z","y"],["t","y"]],**{k:True for k in ("consistency","exchangeability","measurement","temporal_order","no_interference","positivity")})
for trial in range(200):
    rows=[];weighted=F(0)
    for z in range(5):
        effect=rng.randint(-20,20);a,b=rng.randint(2,12),rng.randint(2,12)
        # Symmetric paired residuals guarantee known stratum means.
        a*=2;b*=2
        for t,k in ((0,a),(1,b)):
            rows.extend(dict(z=z,t=t,y=100*z*z+t*effect+(-1)**i*(z+1)) for i in range(k))
        weighted+=(a+b)*effect
    truth=weighted/len(rows)
    for label,fn in (("baseline",original),("candidate",estimate)):
        r=fn(p,rows);record("heterogeneous_causal",r.get("estimate")==float(truth) and r.get("ipw")==float(truth),mode=label,rows=rows,truth=str(truth),result=r)
with open("alpha-independent-b.json","w") as f:json.dump(dict(seed=273081,records=records,limitations=["Synthetic cases only","LP reference numerical, exact gap independently checked","No original bounty fixture reproduction","No empirical identification claim","Ramsey finite enumeration not kernel proof"]),f)
fail=[r for r in records if not r["passed"]];print("checks",len(records),"failures",len(fail));print(fail[:2]);assert not fail
