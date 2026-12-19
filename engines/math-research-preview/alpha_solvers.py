"""Best-certified RM+ and topology-gated consensus; experimental."""
from fractions import Fraction as F
from math import fsum,isfinite
from engine_gates import reachable
from engine_improvements import queue_mmc

def game(matrix,budget=1000,tolerance="1/1000"):
    if type(budget) is not int or not 1<=budget<=10000 or type(tolerance) is not str or len(tolerance)>40:raise ValueError("budget")
    tol=F(tolerance)
    if not 0<tol<1 or type(matrix) is not list or not 1<=len(matrix)<=16 or type(matrix[0]) is not list or not 1<=len(matrix[0])<=16:raise ValueError("input")
    n,m=len(matrix),len(matrix[0])
    if any(type(row) is not list or len(row)!=m or any(type(x) not in (int,float) or abs(x)>1e9 or not isfinite(x) for x in row) for row in matrix):raise ValueError("matrix")
    a=[list(map(F,row)) for row in matrix];span=max(map(max,a))-min(map(min,a));offset=a[0][0]
    b=[[float((x-offset)/(span or 1)) for x in row] for row in a]
    r=[0.]*n;c=[0.]*m;ps=r.copy();qs=c.copy()
    def policy(v):
        s=fsum(v);return [x/s for x in v] if s else [1/len(v)]*len(v)
    def normalize(v):
        p=list(map(F,v));return [x/sum(p) for x in p]
    best=None
    for k in range(1,budget+1):
        p,q=policy(r),policy(c)
        u=[fsum(x*y for x,y in zip(row,q)) for row in b];v=fsum(x*y for x,y in zip(p,u))
        r=[max(0,x+y-v) for x,y in zip(r,u)];p=policy(r)
        u=[fsum(p[i]*b[i][j] for i in range(n)) for j in range(m)];v=fsum(x*y for x,y in zip(q,u))
        c=[max(0,x+v-y) for x,y in zip(c,u)]
        for i in range(n):ps[i]+=k*p[i]
        for j in range(m):qs[j]+=k*q[j]
        if k==budget or k&(k-1)==0:
            p,q=normalize(ps),normalize(qs)
            gap=max(sum(x*y for x,y in zip(row,q)) for row in a)-min(sum(x*y for x,y in zip(col,p)) for col in zip(*a))
            g=gap/(span or 1)
            if best is None or g<best[0]:best=(g,gap,p,q,k)
            if g<=tol:break
    g,gap,p,q,certified_iteration=best
    return dict(certified_iteration=certified_iteration,status="certified_tolerance" if g<=tol else "budget_exhausted",iterations=k,gap_exact=str(gap),normalized_gap_exact=str(g),row_policy_exact=list(map(str,p)),column_policy_exact=list(map(str,q)))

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
        xs=[v/len(out[i]) for i,v in enumerate(x)];ws=[v/len(out[i]) for i,v in enumerate(w)]
        x=[fsum(xs[i] for i in ids) for ids in incoming];w=[fsum(ws[i] for i in ids) for ids in incoming]
        if min(w)<1e-280:return dict(status="weight_underflow",iterations=k)
        estimates=[a/b*scale for a,b in zip(x,w)]
        if k==budget or max(abs(v-target_float) for v in estimates)<=tolerance*scale:
            err=max(abs(F(v)-target) for v in estimates)/F(scale)
            if err<=F(tolerance) or k==budget:break
    return dict(status="converged" if err<=F(tolerance) else "budget_exhausted",iterations=k,estimates=estimates,normalized_error_exact=str(err),scaled_mass_error=abs(fsum(x)-initial_mass),weight_error=abs(fsum(w)-n),scope="centralized diagnostic")

def exact_game_2x2(matrix):
    if type(matrix) is not list or len(matrix)!=2 or any(type(r) is not list or len(r)!=2 or any(type(x) not in (int,float) or abs(x)>1e9 or not isfinite(x) for x in r) for r in matrix):raise ValueError("matrix")
    (a,b),(c,d)=[list(map(F,r)) for r in matrix]
    den=a-b-c+d
    ps=[F(0),F(1)];qs=ps.copy()
    if den:
        p=(d-c)/den;q=(d-b)/den
        if 0<=p<=1:ps.append(p)
        if 0<=q<=1:qs.append(q)
    lower=lambda p:min(p*a+(1-p)*c,p*b+(1-p)*d)
    upper=lambda q:max(q*a+(1-q)*b,q*c+(1-q)*d)
    p=max(ps,key=lower);q=min(qs,key=upper)
    if lower(p)!=upper(q):raise ArithmeticError("certificate mismatch")
    return dict(status="exact_equilibrium",value_exact=str(lower(p)),gap_exact="0",row_policy_exact=list(map(str,[p,1-p])),column_policy_exact=list(map(str,[q,1-q])))
