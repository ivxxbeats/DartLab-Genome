# Private preview extraction from research/candidates.py; redistribution review pending.
from math import fsum, isfinite

def vector(xs):
    if type(xs) is not list or not xs or len(xs)>128 or any(type(x) not in (float,int) or abs(x)>1e9 or not isfinite(x) for x in xs):
        raise ValueError('Expected a finite numeric vector with magnitude at most 1e9')

def regret(d):
    """Simultaneous full-information regret matching for a zero-sum matrix game."""
    if type(d) is not dict: raise ValueError('Expected mapping')
    if type(d.get('steps')) is not int or type(d.get('payoffs')) is not list: raise ValueError('Invalid game input')
    matrix=d['payoffs']
    steps=d['steps']
    if not 1<=len(matrix)<=16 or not 1<=steps<=10000:
        raise ValueError('Invalid game or iteration count')
    for row in matrix:
        vector(row)
        if len(row)!=len(matrix[0]) or len(row)>16:
            raise ValueError('Expected rectangular matrix of at most 16 by 16')
    cols=list(zip(*matrix))
    def policy(regrets):
        positive=[max(0,v) for v in regrets]
        total=fsum(positive)
        return [v/total for v in positive] if total else [1/len(positive)]*len(positive)
    def dot(a,b):
        return fsum(x*y for x,y in zip(a,b))
    r=[0.]*len(matrix)
    c=[0.]*len(cols)
    rows=r.copy()
    columns=c.copy()
    for _ in range(steps):
        p,q=policy(r),policy(c)
        against_q=[dot(row,q) for row in matrix]
        against_p=[dot(col,p) for col in cols]
        value=dot(p,against_q)
        for i,v in enumerate(against_q):
            r[i]+=v-value
            rows[i]+=p[i]
        for j,v in enumerate(against_p):
            c[j]+=value-v
            columns[j]+=q[j]
    p=[v/steps for v in rows]
    q=[v/steps for v in columns]
    lower=min(dot(col,p) for col in cols)
    upper=max(dot(row,q) for row in matrix)
    return dict(row_policy=p,column_policy=q,lower_value=lower,upper_value=upper,
                duality_gap=max(0.,upper-lower),iterations=steps)
