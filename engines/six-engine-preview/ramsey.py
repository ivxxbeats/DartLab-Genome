# Private preview extraction from research/candidates.py; redistribution review pending.
from itertools import combinations

def ramsey(d):
    """Enumerate two-colourings modulo colour reversal for a triangle-free witness."""
    if type(d) is not dict: raise ValueError('Expected mapping')
    if type(d.get('nodes')) is not int: raise ValueError('Integer nodes required')
    n=d['nodes']
    if not 3<=n<=6:
        raise ValueError('Only 3 through 6 vertices supported')
    edges=list(combinations(range(n),2))
    index={e:i for i,e in enumerate(edges)}
    triangles=[sum(1<<index[e] for e in combinations(triple,2))
               for triple in combinations(range(n),3)]
    for count,mask in enumerate(range(0,1<<len(edges),2),1):
        if all((mask&t) not in (0,t) for t in triangles):
            return dict(status='COUNTEREXAMPLE',red_edges=[list(e) for i,e in enumerate(edges) if mask&(1<<i)],
                        colourings_examined=count,formal_kernel_verified=False)
    return dict(status='EXHAUSTED',red_edges=[],colourings_examined=count,formal_kernel_verified=False)
