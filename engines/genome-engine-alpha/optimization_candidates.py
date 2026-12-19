"""Exact candidates; original registry remains unchanged."""
from fractions import Fraction as F
from math import comb
from exact_math_hardened import rational
def shapley_core(n,values,allocation=None):
    if type(n) is not int or not 1<=n<=10 or len(values)!=1<<n:raise ValueError("coalition bounds")
    v=list(map(rational,values))
    if v[0]:raise ValueError("empty coalition must be zero")
    weights=[F(1,n*comb(n-1,k)) for k in range(n)]
    phi=[F(0)]*n
    full=(1<<n)-1
    for s in range(full):
        w=weights[s.bit_count()];remaining=full^s
        while remaining:
            bit=remaining&-remaining;remaining^=bit
            phi[bit.bit_length()-1]+=w*(v[s|bit]-v[s])
    a=phi if allocation is None else list(map(rational,allocation))
    if len(a)!=n:raise ValueError("allocation shape")
    totals=[F(0)]*(full+1);deficit=F(0)
    for s in range(1,full+1):
        bit=s&-s;totals[s]=totals[s^bit]+a[bit.bit_length()-1]
        deficit=max(deficit,v[s]-totals[s])
    efficient=totals[-1]==v[-1]
    return dict(shapley=phi,efficient=efficient,in_core=efficient and deficit<=0,max_deficit=deficit)
def interpolate(xs,ys):
    if not 1<=len(xs)==len(ys)<=16:raise ValueError("bounds")
    xs=list(map(rational,xs));a=list(map(rational,ys))
    if len(set(xs))!=len(xs):raise ValueError("duplicate nodes")
    # Integer common denominator avoids repeated Fraction normalization in differences.
    from math import lcm
    scale=lcm(*(v.denominator for v in xs))
    nodes=[int(v*scale) for v in xs]
    for j in range(1,len(a)):
        for i in range(len(a)-1,j-1,-1):a[i]=(a[i]-a[i-1])*scale/(nodes[i]-nodes[i-j])
    return a
