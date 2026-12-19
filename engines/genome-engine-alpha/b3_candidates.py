"""Quarantined large graph and exact-reference game candidates."""
from array import array
from fractions import Fraction as F
def connectivity(n,edges):
    if type(n) is not int or not 1<=n<=1000000 or len(edges)>2000000:raise ValueError("budget")
    p=array("I",range(n));s=array("I",[1])*n
    def root(x):
        while p[x]!=x:p[x]=p[p[x]];x=p[x]
        return x
    for a,b in edges:
        if not 0<=a<n or not 0<=b<n:raise ValueError("endpoint")
        a,b=root(a),root(b)
        if a!=b:
            if s[a]<s[b]:a,b=b,a
            p[b]=a;s[a]+=s[b]
    return sorted((s[i] for i in range(n) if p[i]==i),reverse=True)
def lp_game(a):
    from scipy.optimize import linprog
    n,m=len(a),len(a[0])
    r=linprog([0]*n+[-1],A_ub=[[-a[i][j] for i in range(n)]+[1] for j in range(m)],b_ub=[0]*m,A_eq=[[1]*n+[0]],b_eq=[1],bounds=[(0,None)]*n+[(None,None)],method="highs")
    c=linprog([0]*m+[1],A_ub=[row+[-1] for row in a],b_ub=[0]*n,A_eq=[[1]*m+[0]],b_eq=[1],bounds=[(0,None)]*m+[(None,None)],method="highs")
    if not r.success or not c.success:raise ArithmeticError("LP failed")
    def norm(x):
        v=[max(F(0),F(float(y))) for y in x];return [y/sum(v) for y in v]
    p,q=norm(r.x[:-1]),norm(c.x[:-1])
    lo=min(sum(p[i]*a[i][j] for i in range(n)) for j in range(m));hi=max(sum(q[j]*a[i][j] for j in range(m)) for i in range(n))
    span=max(map(max,a))-min(map(min,a))
    return dict(gap=str(hi-lo),normalized_gap=str((hi-lo)/(span or 1)),certified=(hi-lo)<=F(1,1000)*(span or 1))
