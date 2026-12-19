"""Bounded exact rational linear algebra."""
from fractions import Fraction

def rational(x):
    if type(x) is int:
        if x.bit_length()>128:
            raise ValueError("integer budget")
    elif type(x) is str:
        if len(x)>80:
            raise ValueError("literal budget")
    else:
        raise ValueError("use integer or rational string")
    q=Fraction(x)
    if max(q.numerator.bit_length(),q.denominator.bit_length())>128:
        raise ValueError("rational budget")
    return q

def solve(matrix, rhs):
    n=len(matrix)
    if not 1<=n<=12 or len(rhs)!=n or any(len(row)!=n for row in matrix):
        raise ValueError("square system size 1..12 required")
    a=[[rational(x) for x in row]+[rational(y)] for row,y in zip(matrix,rhs)]
    original=[row[:] for row in a]
    for i in range(n):
        p=next((j for j in range(i,n) if a[j][i]),None)
        if p is None:
            return {"status":"no_unique_solution","solution":None}
        a[i],a[p]=a[p],a[i]
        pivot=a[i][i]
        a[i]=[x/pivot for x in a[i]]
        for j in range(n):
            if j!=i:
                factor=a[j][i]
                a[j]=[x-factor*y for x,y in zip(a[j],a[i])]
    x=[row[-1] for row in a]
    if not all(sum(v*w for v,w in zip(row[:-1],x))==row[-1] for row in original):
        raise ArithmeticError("residual verification failed")
    return {"status":"unique","solution":[str(v) for v in x],"exact_residual_zero":True}
