# Private preview extraction from research/candidates.py; redistribution review pending.
from math import fsum, isfinite

def vector(xs):
    if type(xs) is not list or not xs or len(xs)>128 or any(type(x) not in (float,int) or abs(x)>1e9 or not isfinite(x) for x in xs):
        raise ValueError('Expected a finite numeric vector with magnitude at most 1e9')

def push_sum(d):
    """Directed synchronous consensus, equal split including a self-loop."""
    if type(d) is not dict: raise ValueError('Expected mapping')
    if type(d.get('steps')) is not int or type(d.get('edges')) is not list: raise ValueError('Invalid consensus input')
    x=d.get('initial')
    vector(x)
    n=len(x)
    if n>128 or len(d['edges'])>4096 or not 1<=d['steps']<=1000:
        raise ValueError('Consensus budget exceeded')
    out=[{i} for i in range(n)]
    for edge in d['edges']:
        if not isinstance(edge,list) or len(edge)!=2 or any(type(i) is not int or not 0<=i<n for i in edge):
            raise ValueError('Invalid directed edge')
        out[edge[0]].add(edge[1])
    mean=fsum(x)/n
    w=[1.]*n
    for _ in range(d['steps']):
        y=[0.]*n
        v=[0.]*n
        for i,neighbors in enumerate(out):
            for j in sorted(neighbors):
                y[j]+=x[i]/len(neighbors)
                v[j]+=w[i]/len(neighbors)
        x,w=y,v
        if min(w)<1e-280:
            raise ValueError('Consensus weights underflow')
    ratios=[a/b for a,b in zip(x,w)]
    return dict(estimates=ratios,initial_mean=mean,max_error=max(abs(x-mean) for x in ratios),
                weight_error=abs(fsum(w)-n),mass_error=abs(fsum(x)-mean*n))
