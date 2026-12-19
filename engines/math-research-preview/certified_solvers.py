"""Experimental solvers; original competition engines are unchanged."""
from fractions import Fraction
from math import fsum,isfinite

def certified_rmplus(matrix,steps=300):
    if type(steps) is not int or not 1<=steps<=10000 or not 1<=len(matrix)<=16 or not 1<=len(matrix[0])<=16:
        raise ValueError("budget")
    n,m=len(matrix),len(matrix[0])
    if any(len(row)!=m or any(type(x) not in (int,float) or abs(x)>1e9 or not isfinite(x) for x in row) for row in matrix):
        raise ValueError("matrix")
    a=[[Fraction(x) for x in row] for row in matrix]
    offset=a[0][0]
    span=max(map(max,a))-min(map(min,a))
    b=[[float((x-offset)/(span or 1)) for x in row] for row in a]
    r=[0.]*n;c=[0.]*m;ps=[0.]*n;qs=[0.]*m
    def policy(v):
        s=fsum(v)
        return [x/s for x in v] if s else [1/len(v)]*len(v)
    for k in range(1,steps+1):
        p=policy(r);q=policy(c)
        u=[fsum(x*y for x,y in zip(row,q)) for row in b]
        v=fsum(x*y for x,y in zip(p,u))
        r=[max(0,x+y-v) for x,y in zip(r,u)]
        p=policy(r)
        u=[fsum(p[i]*b[i][j] for i in range(n)) for j in range(m)]
        v=fsum(x*y for x,y in zip(q,u))
        c=[max(0,x+v-y) for x,y in zip(c,u)]
        for i in range(n): ps[i]+=k*p[i]
        for j in range(m): qs[j]+=k*q[j]
    def normalize(v):
        x=list(map(Fraction,v));s=sum(x)
        return [y/s for y in x]
    p,q=normalize(ps),normalize(qs)
    lower=min(sum(p[i]*a[i][j] for i in range(n)) for j in range(m))
    upper=max(sum(q[j]*a[i][j] for j in range(m)) for i in range(n))
    return {"row_policy_exact":list(map(str,p)),"column_policy_exact":list(map(str,q)),"gap_exact":str(upper-lower),"normalized_gap_exact":str((upper-lower)/(span or 1)),"iterations":steps}

def adaptive_consensus(initial,edges,max_steps=1000,tolerance=1e-6):
    if not 1<=len(initial)<=128 or type(max_steps) is not int or not 1<=max_steps<=1000 or not 0<tolerance<1 or len(edges)>4096:
        raise ValueError("budget")
    if any(type(x) not in (int,float) or abs(x)>1e9 or not isfinite(x) for x in initial): raise ValueError("initial")
    n=len(initial);out=[{i} for i in range(n)]
    for i,j in edges:
        if type(i) is not int or type(j) is not int or not 0<=i<n or not 0<=j<n: raise ValueError("edge")
        out[i].add(j)
    incoming=[[] for _ in initial]
    for i,neighbors in enumerate(out):
        for j in sorted(neighbors): incoming[j].append(i)
    scale=max(map(abs,initial)) or 1
    x=[v/scale for v in initial];w=[1.]*n
    target=sum(map(Fraction,initial))/n
    for step in range(1,max_steps+1):
        x,w=([fsum(x[i]/len(out[i]) for i in ids) for ids in incoming],[fsum(w[i]/len(out[i]) for i in ids) for ids in incoming])
        if min(w)<1e-280: return {"status":"weight_underflow","iterations":step}
        estimates=[a/b*scale for a,b in zip(x,w)]
        error=max(abs(Fraction(v)-target) for v in estimates)/Fraction(scale)
        if error<=Fraction(tolerance): break
    return {"status":"converged" if error<=Fraction(tolerance) else "budget_exhausted","iterations":step,"estimates":estimates,"normalized_error_exact":str(error),"scope":"centralized diagnostic using known initial mean; not decentralized stopping"}
