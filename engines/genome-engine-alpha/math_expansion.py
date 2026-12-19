"""Bounded mathematical research candidates."""
from fractions import Fraction as F
from itertools import permutations
from math import gcd
from exact_math_hardened import rational,poly

def congruence(a,b,m):
    if any(type(v) is not int or abs(v)>10**80 for v in (a,b,m)) or m<=0:raise ValueError("integer bounds")
    g=gcd(a,m)
    if b%g:return None
    k=m//g
    return (0 if k==1 else (b//g)*pow(a//g,-1,k)%k,k)

def integer_roots(p,bound=100):
    p=poly(p)
    if not p:raise ValueError("zero polynomial")
    if type(bound) is not int or not 0<=bound<=1000:raise ValueError("bound")
    def evaluate(x):
        y=F(0)
        for c in reversed(p):y=y*x+c
        return y
    return [x for x in range(-bound,bound+1) if evaluate(x)==0]

def recurrence(initial,coeff,n):
    if type(n) is not int or not 0<=n<=256 or not 1<=len(initial)==len(coeff)<=8:raise ValueError("bounds")
    a=list(map(rational,initial));c=list(map(rational,coeff))
    while len(a)<=n:a.append(sum(v*w for v,w in zip(c,reversed(a[-len(c):]))))
    return a[n]

def interpolate(xs,ys):
    if not 1<=len(xs)==len(ys)<=16:raise ValueError("bounds")
    xs=list(map(rational,xs));a=list(map(rational,ys))
    if len(set(xs))!=len(xs):raise ValueError("duplicate nodes")
    for j in range(1,len(a)):
        for i in range(len(a)-1,j-1,-1):a[i]=(a[i]-a[i-1])/(xs[i]-xs[i-j])
    return a

def horn(facts,rules):
    if len(facts)>128 or len(rules)>256 or any(len(p)>128 for p,h in rules):raise ValueError("bounds")
    known=set(facts);trace=[]
    while True:
        added=False
        for i,(p,h) in enumerate(rules):
            if h not in known and set(p)<=known:known.add(h);trace.append([i,h]);added=True
        if not added:return sorted(known),trace

def dpll(n,clauses):
    if type(n) is not int or not 0<=n<=16 or len(clauses)>128 or any(len(c)>16 or any(type(v) is not int or not 1<=abs(v)<=n for v in c) for c in clauses):raise ValueError("bounds")
    def search(cs,a):
        if not cs:return a
        if any(not c for c in cs):return None
        lit=next((c[0] for c in cs if len(c)==1),cs[0][0])
        for v in (lit,-lit):
            r=search([[x for x in c if x!=-v] for c in cs if v not in c],dict(a,**{str(abs(v)):v>0}))
            if r is not None:return r
        return None
    a=search(clauses,{})
    return None if a is None else [a.get(str(i),False) for i in range(1,n+1)]

def assignment(cost):
    n=len(cost)
    if not 1<=n<=12 or any(len(r)!=n for r in cost):raise ValueError("bounds")
    a=[list(map(rational,r)) for r in cost];dp={0:(F(0),())}
    for i in range(n):
        nxt={}
        for mask,(v,p) in dp.items():
            for j in range(n):
                if mask>>j&1:continue
                k=mask|1<<j;candidate=(v+a[i][j],p+(j,))
                if k not in nxt or candidate<nxt[k]:nxt[k]=candidate
        dp=nxt
    return dp[(1<<n)-1]
