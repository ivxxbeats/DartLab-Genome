"""Exact bounded graph and cooperative/strategic game candidates."""
from fractions import Fraction as F
from math import factorial,comb
from exact_math_hardened import rational

def graph_identities(n,p):
    if type(n) is not int or not 0<=n<=1000:raise ValueError("vertex bound")
    p=rational(p)
    if not 0<=p<=1:raise ValueError("probability")
    return {"edges":comb(n,2)*p,"triangles":comb(n,3)*p**3,"isolated":n*(1-p)**max(0,n-1)}

def pure_nash(a,b):
    if not 1<=len(a)==len(b)<=32 or not 1<=len(a[0])<=32:raise ValueError("shape")
    m,n=len(a),len(a[0])
    if any(len(r)!=n for r in a+b):raise ValueError("shape")
    a,b=[list(map(rational,r)) for r in a],[list(map(rational,r)) for r in b]
    col=[max(a[i][j] for i in range(m)) for j in range(n)]
    row=[max(r) for r in b]
    return [(i,j) for i in range(m) for j in range(n) if a[i][j]==col[j] and b[i][j]==row[i]]

def shapley_core(n,values,allocation=None):
    if type(n) is not int or not 1<=n<=10 or len(values)!=1<<n:raise ValueError("coalition bounds")
    v=list(map(rational,values))
    if v[0]:raise ValueError("empty coalition must be zero")
    phi=[F(0)]*n
    for s in range(1<<n):
        k=s.bit_count()
        if k==n:continue
        w=F(1,n*comb(n-1,k))
        for i in range(n):
            if not s>>i&1:phi[i]+=w*(v[s|1<<i]-v[s])
    a=phi if allocation is None else list(map(rational,allocation))
    if len(a)!=n:raise ValueError("allocation shape")
    deficits=[(s,v[s]-sum(a[i] for i in range(n) if s>>i&1)) for s in range(1<<n)]
    return {"shapley":phi,"efficient":sum(a)==v[-1],"in_core":sum(a)==v[-1] and all(d<=0 for s,d in deficits),"max_deficit":max(d for s,d in deficits)}
