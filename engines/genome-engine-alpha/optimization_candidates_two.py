"""Separate exact candidates, retaining original input bounds."""
from fractions import Fraction as F
from math import lcm,gcd
from exact_math_hardened import matrix,rational,poly,trim
def integer_rows(a):
    scales=[lcm(*(v.denominator for v in row)) for row in a]
    return [[int(v*s) for v in row] for row,s in zip(a,scales)],scales
def eliminate(a,n):
    prev=1;sign=1
    for k in range(n-1):
        p=next((i for i in range(k,n) if a[i][k]),None)
        if p is None:return 0
        if p!=k:a[k],a[p]=a[p],a[k];sign=-sign
        pivot=a[k][k]
        for i in range(k+1,n):
            for j in range(k+1,len(a[i])):
                value,rem=divmod(pivot*a[i][j]-a[i][k]*a[k][j],prev)
                if rem:raise ArithmeticError("nonexact Bareiss division")
                a[i][j]=value
            a[i][k]=0
        prev=pivot
    return sign*a[n-1][n-1]
def determinant(a):
    from math import prod
    a=matrix(a);a,s=integer_rows(a)
    return F(eliminate(a,len(a)),prod(s))
def solve(a,b):
    a=matrix(a);n=len(a)
    if not isinstance(b,list) or len(b)!=n:raise ValueError("rhs")
    for row,v in zip(a,b):row.append(rational(v))
    a,_=integer_rows(a)
    if not eliminate(a,n):return dict(status="ABSTAIN",reason="singular matrix")
    x=[F(0)]*n
    for i in range(n-1,-1,-1):x[i]=(a[i][-1]-sum(a[i][j]*x[j] for j in range(i+1,n)))/F(a[i][i])
    return dict(status="unique",solution=list(map(str,x)))
def primitive(a):
    if not a:return []
    d=lcm(*(v.denominator for v in a));a=[int(v*d) for v in a]
    g=gcd(*a);return [v//g for v in a]
def polynomial_gcd(a,b):
    a,b=primitive(poly(a)),primitive(poly(b))
    while b:
        while a and len(a)>=len(b):
            k=len(a)-len(b);lead=a[-1];a=[v*b[-1] for v in a]
            for i,v in enumerate(b):a[i+k]-=lead*v
            a=primitive(trim(a))
        a,b=b,a
    return [F(v,a[-1]) for v in a] if a else []
def dpll(n,clauses):
    if type(n) is not int or not 0<=n<=16 or len(clauses)>128 or any(len(c)>16 or any(type(v) is not int or not 1<=abs(v)<=n for v in c) for c in clauses):raise ValueError("bounds")
    def search(cs,a):
        while cs:
            if any(not c for c in cs):return None
            unit=next((c[0] for c in cs if len(c)==1),None)
            if unit is None:break
            a[abs(unit)]=unit>0
            cs=[[x for x in c if x!=-unit] for c in cs if unit not in c]
        if not cs:return a
        lit=cs[0][0]
        for v in (lit,-lit):
            r=search([[x for x in c if x!=-v] for c in cs if v not in c],dict(a,**{})|{abs(v):v>0})
            if r is not None:return r
        return None
    a=search(clauses,{})
    return None if a is None else [a.get(i,False) for i in range(1,n+1)]
def assignment(cost):
    n=len(cost)
    if not 1<=n<=12 or any(len(r)!=n for r in cost):raise ValueError("bounds")
    a=[list(map(rational,r)) for r in cost];scale=lcm(*(v.denominator for row in a for v in row));a=[[int(v*scale) for v in row] for row in a]
    dp={0:(0,())};full=(1<<n)-1
    for i in range(n):
        nxt={}
        for mask,(v,p) in dp.items():
            left=full^mask
            while left:
                bit=left&-left;left^=bit;j=bit.bit_length()-1;k=mask|bit;c=(v+a[i][j],p+(j,))
                if k not in nxt or c<nxt[k]:nxt[k]=c
        dp=nxt
    v,p=dp[full];return F(v,scale),p
