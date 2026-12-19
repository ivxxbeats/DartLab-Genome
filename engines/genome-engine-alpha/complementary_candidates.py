"""Bounded, newly authored cross-domain candidates; no private archive import."""
from fractions import Fraction as F
def best_response(a,q):
    if not 1<=len(a)<=32 or not 1<=len(q)<=32 or any(len(r)!=len(q) for r in a):raise ValueError("shape")
    q=list(map(F,q))
    if min(q)<0 or sum(q)!=1:raise ValueError("policy")
    values=[sum(F(x)*y for x,y in zip(r,q)) for r in a]
    return dict(value=str(max(values)),actions=[i for i,v in enumerate(values) if v==max(values)])
def mdp_value(transitions,rewards,discount,steps):
    n=len(transitions);d=F(discount)
    if not 1<=n<=16 or not 0<=d<1 or type(steps)!=int or not 1<=steps<=50 or len(rewards)!=n:raise ValueError("bounds")
    t=[[[F(x) for x in row] for row in state] for state in transitions]
    if any(not 1<=len(s)<=8 or len(s)!=len(r) or any(len(row)!=n or min(row)<0 or sum(row)!=1 for row in s) for s,r in zip(t,rewards)):raise ValueError("transition")
    v=[F(0)]*n
    for _ in range(steps):
        q=[[F(r)+d*sum(x*y for x,y in zip(row,v)) for row,r in zip(s,rs)] for s,rs in zip(t,rewards)]
        v=list(map(max,q))
    return dict(values=list(map(str,v)),policy=[row.index(max(row)) for row in q],horizon=steps)
def reward_divergence(true,proxy):
    if not 1<=len(true)==len(proxy)<=128:raise ValueError("shape")
    t,p=list(map(F,true)),list(map(F,proxy))
    chosen=[i for i,v in enumerate(p) if v==max(p)]
    return dict(proxy_optimal=chosen,worst_true_regret=str(max(t)-min(t[i] for i in chosen)),best_true_regret=str(max(t)-max(t[i] for i in chosen)))
def correlated_check(a,b,p):
    n=len(a);m=len(a[0])
    if not 1<=n<=16 or not 1<=m<=16 or len(b)!=n or len(p)!=n or any(len(r)!=m for z in (a,b,p) for r in z):raise ValueError("shape")
    a,b,p=[[[F(x) for x in r] for r in z] for z in (a,b,p)]
    if any(x<0 for r in p for x in r) or sum(map(sum,p))!=1:raise ValueError("distribution")
    gains=[sum(p[i][j]*(a[k][j]-a[i][j]) for j in range(m)) for i in range(n) for k in range(n)]+[sum(p[i][j]*(b[i][k]-b[i][j]) for i in range(n)) for j in range(m) for k in range(m)]
    return dict(is_equilibrium=max(gains)<=0,max_deviation_gain=str(max(gains)))
