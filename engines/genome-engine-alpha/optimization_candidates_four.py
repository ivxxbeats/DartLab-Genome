from fractions import Fraction as F
from collections import defaultdict
from math import isfinite,comb
from alpha_solvers import game as baseline_game,exact_game_2x2,consensus as baseline_consensus
from causal import identify
from queue_mm1 import num
from exact_math_hardened import rational
def game(matrix,budget=1000,tolerance="1/1000"):
    if type(budget) is not int or not 1<=budget<=10000 or type(tolerance) is not str or len(tolerance)>40 or not 0<F(tolerance)<1:raise ValueError("budget")
    if type(matrix) is list and len(matrix)==2 and all(type(r) is list and len(r)==2 for r in matrix):
        r=exact_game_2x2(matrix)
        return dict(status="certified_tolerance",iterations=0,certified_iteration=0,gap_exact="0",normalized_gap_exact="0",row_policy_exact=r["row_policy_exact"],column_policy_exact=r["column_policy_exact"])
    return baseline_game(matrix,budget,tolerance)
def estimate(p,rows):
    decision=identify(p)
    if decision["status"]=="ABSTAIN":return decision
    if type(rows) is not list or not 1<=len(rows)<=10000:raise ValueError("sample budget")
    strata=defaultdict(lambda:[0,0,F(0),F(0)])
    for row in rows:
        if type(row) is not dict or not {p["treatment"],p["outcome"],*decision["adjust"]}<=row.keys():raise ValueError("Missing row fields")
        t,y=row[p["treatment"]],row[p["outcome"]]
        if type(t) is not int or t not in (0,1) or type(y) not in (int,float) or abs(y)>1e12 or not isfinite(y):raise ValueError("binary treatment and finite outcome required")
        keys=tuple(row[k] for k in decision["adjust"])
        if any(not (type(v) is str and 0<len(v)<=128 or type(v) is int and abs(v)<=10**12) for v in keys):raise ValueError("adjustment values")
        s=strata[keys];s[t]+=1;s[t+2]+=F(y)
    if any(not a or not b for a,b,_,_ in strata.values()):return dict(status="ABSTAIN",reason="empirical positivity violation")
    ate=sum((a+b)*(y/b-x/a) for a,b,x,y in strata.values())/len(rows)
    return dict(**decision,estimate=float(ate),ipw=float(ate),scope="sample distribution under declared DAG and assumptions only")
def queue(d):
    a=num(d,"arrival_rate");m=num(d,"service_rate",1e-9);rho=a/m;stable=a<m
    return dict(utilization=rho,stable=stable,mean_wait_queue=rho/(m-a) if stable else None,mean_system_time=1/(m-a) if stable else None,model="stationary M/M/1")
def graph(d):
    if type(d) is not dict or type(d.get("nodes")) is not int or type(d.get("edges")) is not list or type(d.get("removed",[])) is not list:raise ValueError("graph")
    n=d["nodes"];edges=d["edges"];removed=d.get("removed",[])
    if not 1<=n<=10000 or len(edges)>100000 or len(removed)>10000 or any(type(e) is not list or len(e)!=2 or any(type(v) is not int or not 0<=v<n for v in e) for e in edges) or any(type(v) is not int or not 0<=v<n for v in removed):raise ValueError("graph bounds")
    removed=set(removed);parent=list(range(n));size=[1]*n
    def root(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    for a,b in edges:
        if a in removed or b in removed:continue
        a,b=root(a),root(b)
        if a==b:continue
        if size[a]<size[b]:a,b=b,a
        parent[b]=a;size[a]+=size[b]
    sizes=sorted((size[i] for i in range(n) if i not in removed and parent[i]==i),reverse=True)
    return dict(component_sizes=sizes,largest_component_fraction_original=max(sizes,default=0)/n,scope="undirected static connectivity, not service availability")
def graph_identities(n,p):
    if type(n) is not int or not 0<=n<=1000:raise ValueError("vertex bound")
    p=rational(p)
    if not 0<=p<=1:raise ValueError("probability")
    return dict(edges=comb(n,2)*p,triangles=comb(n,3)*p**3,isolated=0 if not n else n*(1-p)**(n-1))
def pure_nash(a,b):
    if not 1<=len(a)==len(b)<=32 or not 1<=len(a[0])<=32:raise ValueError("shape")
    m,n=len(a),len(a[0])
    if any(len(r)!=n for r in a+b):raise ValueError("shape")
    a,b=[list(map(rational,r)) for r in a],[list(map(rational,r)) for r in b]
    col=list(map(max,zip(*a)));row=list(map(max,b))
    return [(i,j) for i in range(m) for j in range(n) if a[i][j]==col[j] and b[i][j]==row[i]]

from math import fsum
from engine_gates import reachable
def consensus(initial,edges,budget=1000,tolerance=1e-6):
    if type(initial) is not list or not 1<=len(initial)<=128 or any(type(x) not in (int,float) or abs(x)>1e9 or not isfinite(x) for x in initial):raise ValueError("initial")
    n=len(initial)
    if type(budget) is not int or not 1<=budget<=1000 or not 0<tolerance<1 or type(edges) is not list or len(edges)>4096 or any(type(e) is not list or len(e)!=2 or any(type(v) is not int or not 0<=v<n for v in e) for e in edges):raise ValueError("budget or edges")
    if any(len(reachable(n,edges,0,rev))!=n for rev in (False,True)):return dict(status="ABSTAIN",reason="not strongly connected",iterations=0)
    out=[{i} for i in range(n)]
    for i,j in edges:out[i].add(j)
    incoming=[[] for _ in initial]
    for i,ns in enumerate(out):
        for j in sorted(ns):incoming[j].append(i)
    scale=max(map(abs,initial)) or 1;target=sum(map(F,initial))/n
    inverse=[1/len(ns) for ns in out]
    target_float=float(target)
    initial_mass=fsum(v/scale for v in initial)
    x=[v/scale for v in initial];w=[1.]*n
    for k in range(1,budget+1):
        xs=[v*d for v,d in zip(x,inverse)];ws=[v*d for v,d in zip(w,inverse)]
        x=[fsum(xs[i] for i in ids) for ids in incoming];w=[fsum(ws[i] for i in ids) for ids in incoming]
        if min(w)<1e-280:return dict(status="weight_underflow",iterations=k)
        estimates=[a/b*scale for a,b in zip(x,w)]
        if k==budget or max(abs(v-target_float) for v in estimates)<=tolerance*scale:
            err=max(abs(F(v)-target) for v in estimates)/F(scale)
            if err<=F(tolerance) or k==budget:break
    return dict(status="converged" if err<=F(tolerance) else "budget_exhausted",iterations=k,estimates=estimates,normalized_error_exact=str(err),scaled_mass_error=abs(fsum(x)-initial_mass),weight_error=abs(fsum(w)-n),scope="centralized diagnostic")

