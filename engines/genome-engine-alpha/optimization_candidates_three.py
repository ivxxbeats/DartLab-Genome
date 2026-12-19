from fractions import Fraction as F
from math import gcd,lcm
from exact_math_hardened import rational,poly,trim
def bezout(a,b):
    if any(type(x) is not int or abs(x)>10**80 for x in (a,b)):raise ValueError("integer bounds")
    g=gcd(a,b)
    if not g:return (0,1,0)
    if not b:return (g,1 if a>0 else -1,0)
    m=abs(b)//g;u=pow(a//g,-1,m) if m>1 else 0
    return g,u,(g-a*u)//b
def congruence(a,b,m):
    if any(type(v) is not int or abs(v)>10**80 for v in (a,b,m)) or m<=0:raise ValueError("integer bounds")
    g=gcd(a,m)
    if b%g:return None
    k=m//g
    if k==1:return (0,1)
    if a//g==1:return (b//g%k,k)
    return (b//g*pow(a//g,-1,k)%k,k)
def integer_roots(p,bound=100):
    p=poly(p)
    if not p:raise ValueError("zero polynomial")
    if type(bound) is not int or not 0<=bound<=1000:raise ValueError("bound")
    d=lcm(*(v.denominator for v in p));a=[int(v*d) for v in p];zero=not a[0]
    while len(a)>1 and not a[0]:a.pop(0)
    result=[0] if zero else []
    for x in range(-bound,bound+1):
        if not x or a[0]%x:continue
        y=0
        for c in reversed(a):y=y*x+c
        if not y:result.append(x)
    return sorted(result)
def derivative(p):
    return trim([i*v for i,v in enumerate(poly(p)) if i])
def recurrence(initial,coeff,n):
    if type(n) is not int or not 0<=n<=256 or not 1<=len(initial)==len(coeff)<=8:raise ValueError("bounds")
    a=list(map(rational,initial));c=list(map(rational,coeff))
    if all(v.denominator==1 for v in a+c):
        a=list(map(int,a));c=list(map(int,c))
    while len(a)<=n:a.append(sum(v*w for v,w in zip(c,reversed(a[-len(c):]))))
    return F(a[n])
def horn(facts,rules):
    if len(facts)>128 or len(rules)>256 or any(len(p)>128 for p,h in rules):raise ValueError("bounds")
    known=set(facts);trace=[];premises=[set(p) for p,h in rules]
    while True:
        added=False
        for i,(_,h) in enumerate(rules):
            if h not in known and premises[i]<=known:known.add(h);trace.append([i,h]);added=True
        if not added:return sorted(known),trace
def ramsey_pruned(nodes):
    if type(nodes) is not int or not 3<=nodes<=6:raise ValueError("budget")
    from itertools import combinations
    edges=list(combinations(range(nodes),2));idx={e:i for i,e in enumerate(edges)}
    checks=[[] for e in edges]
    for t in combinations(range(nodes),3):
        a,b,c=sorted(idx[e] for e in combinations(t,2));checks[c].append((a,b))
    colors=[0]*len(edges);visited=0
    def search(i):
        nonlocal visited
        visited+=1
        if i==len(edges):return [list(e) for j,e in enumerate(edges) if colors[j]]
        for v in (0,1):
            colors[i]=v
            if any(colors[a]==colors[b]==v for a,b in checks[i]):continue
            r=search(i+1)
            if r is not None:return r
        return None
    r=search(1)
    return dict(status="EXHAUSTED" if r is None else "COUNTEREXAMPLE",red_edges=r or [],visited=visited,formal_kernel_verified=False)
