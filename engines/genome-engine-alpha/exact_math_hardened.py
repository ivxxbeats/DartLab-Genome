"""Bounded exact arithmetic candidates; not formal proof engines."""
from fractions import Fraction as F

def rational(x):
    if type(x) not in (int,str) or len(str(x))>80:raise ValueError("rational input")
    if type(x) is str and not __import__("re").fullmatch(r"[+-]?[0-9]+(?:/[0-9]+)?",x):raise ValueError("bounded integer or fraction required")
    return F(x)

def matrix(a):
    if not isinstance(a,list) or not 1<=len(a)<=12 or any(not isinstance(r,list) or len(r)!=len(a) for r in a):raise ValueError("square matrix")
    return [[rational(x) for x in r] for r in a]

def determinant(a):
    a=matrix(a);n=len(a);d=F(1)
    for i in range(n):
        p=next((j for j in range(i,n) if a[j][i]),None)
        if p is None:return F(0)
        if p!=i:a[i],a[p]=a[p],a[i];d=-d
        v=a[i][i];d*=v
        for j in range(i+1,n):
            q=a[j][i]/v
            for k in range(i+1,n):a[j][k]-=q*a[i][k]
            a[j][i]=F(0)
    return d

def solve(a,b):
    a=matrix(a);n=len(a)
    if not isinstance(b,list) or len(b)!=n:raise ValueError("rhs")
    for r,v in zip(a,b):r.append(rational(v))
    for i in range(n):
        p=next((j for j in range(i,n) if a[j][i]),None)
        if p is None:return {"status":"ABSTAIN","reason":"singular matrix"}
        a[i],a[p]=a[p],a[i];v=a[i][i];a[i]=[x/v for x in a[i]]
        for j in range(n):
            if j!=i:
                q=a[j][i];a[j]=[x-q*y for x,y in zip(a[j],a[i])]
    return {"status":"unique","solution":[str(r[-1]) for r in a]}

def bezout(a,b):
    if any(type(x) is not int or abs(x)>10**80 for x in (a,b)):raise ValueError("integer bounds")
    r,s=abs(a),abs(b);u,v=1,0;w,z=0,1
    while s:
        q=r//s;r,s=s,r-q*s;u,v=v,u-q*v;w,z=z,w-q*z
    return r,u*(-1 if a<0 else 1),w*(-1 if b<0 else 1)

def trim(p):
    while p and not p[-1]:p.pop()
    return p

def poly(p):
    if not isinstance(p,list) or len(p)>33:raise ValueError("degree bound")
    return trim([rational(x) for x in p])

def derivative(p):
    return trim([i*x for i,x in enumerate(poly(p)) if i])

def remainder(a,b):
    a=a.copy()
    while a and len(a)>=len(b):
        k=len(a)-len(b);q=a[-1]/b[-1]
        for i,x in enumerate(b):a[i+k]-=q*x
        trim(a)
    return a

def polynomial_gcd(a,b):
    a,b=poly(a),poly(b)
    while b:a,b=b,remainder(a,b)
    return [x/a[-1] for x in a] if a else []
