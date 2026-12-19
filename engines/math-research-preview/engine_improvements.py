"""Experimental improvements; original preview engines remain untouched."""
from fractions import Fraction as F
from math import factorial,sqrt,isfinite
from certified_solvers import certified_rmplus,adaptive_consensus
from exact_research import solve

def adaptive_game(matrix,budget=1000,tolerance="1/1000"):
    if type(budget) is not int or not 1<=budget<=10000 or type(tolerance) is not str or len(tolerance)>40:raise ValueError("budget")
    tol=F(tolerance)
    if not 0<tol<1:raise ValueError("tolerance")
    spent=0;steps=1
    while spent<budget:
        k=min(steps,budget-spent)
        r=certified_rmplus(matrix,k);spent+=k
        if F(r["normalized_gap_exact"])<=tol:break
        steps*=2
    return dict(r,total_iterations=spent,status="certified_tolerance" if F(r["normalized_gap_exact"])<=tol else "budget_exhausted")

def consensus_diagnostics(initial,edges,max_steps=1000,tolerance=1e-6):
    r=adaptive_consensus(initial,edges,max_steps,tolerance)
    if "estimates" in r:
        r["target_exact"]=str(sum(map(F,initial))/len(initial))
        r["spread"]=max(r["estimates"])-min(r["estimates"])
    return r

def queue_mmc(arrival,service,servers):
    if type(servers) is not int or not 1<=servers<=32:raise ValueError("servers")
    if any(type(x) not in (int,str) or len(str(x))>40 for x in (arrival,service)):raise ValueError("exact rates")
    a,b=F(arrival),F(service)
    if a<0 or b<=0:raise ValueError("rates")
    rho=a/(servers*b)
    if rho>=1:return {"status":"ABSTAIN","reason":"unstable"}
    x=a/b;tail=x**servers/(factorial(servers)*(1-rho))
    wait=tail/(sum(x**k/factorial(k) for k in range(servers))+tail)
    wq=wait/(servers*b-a)
    return dict(status="reference",rho=str(rho),wait_probability=str(wait),Wq=str(wq),W=str(wq+1/b))

def resilience(nodes,edges):
    if type(nodes) is not int or not 1<=nodes<=128 or len(edges)>4096:raise ValueError("budget")
    adj=[set() for _ in range(nodes)]
    for a,b in edges:
        if type(a) is not int or type(b) is not int or not 0<=a<nodes or not 0<=b<nodes:raise ValueError("edge")
        if a!=b:adj[a].add(b);adj[b].add(a)
    def count(skip=None,edge=None):
        seen=set() if skip is None else {skip};n=0
        for v in range(nodes):
            if v in seen:continue
            n+=1;seen.add(v);stack=[v]
            while stack:
                u=stack.pop()
                for w in adj[u]-seen:
                    if edge==tuple(sorted((u,w))):continue
                    seen.add(w);stack.append(w)
        return n
    base=count()
    return dict(components=base,articulation_points=[v for v in range(nodes) if count(skip=v)>base],bridges=[[u,v] for u in range(nodes) for v in sorted(adj[u]) if u<v and count(edge=(u,v))>base])

def stratified_diagnostics(groups):
    """Independent observations, fixed stratum weights; asymptotic SE only."""
    if type(groups) is not list or not 1<=len(groups)<=128:raise ValueError("groups")
    if any(type(g) is not list or len(g)!=2 or any(type(x) is not list for x in g) for g in groups):raise ValueError("groups")
    n=sum(len(x) for g in groups for x in g)
    if not 1<=n<=10000:raise ValueError("sample budget")
    if any(type(v) not in (int,float) or not isfinite(v) or abs(v)>1e12 for g in groups for x in g for v in x):raise ValueError("outcomes")
    if any(len(x)<2 for g in groups for x in g):return {"status":"ABSTAIN","reason":"insufficient within-stratum replication"}
    ate=F(0);var=F(0);overlap=F(1)
    for a,b in groups:
        w=F(len(a)+len(b),n);overlap=min(overlap,F(min(len(a),len(b)),len(a)+len(b)))
        means=[sum(map(F,x))/len(x) for x in (a,b)]
        ate+=w*(means[1]-means[0])
        var+=w*w*sum(sum((F(v)-m)**2 for v in x)/(len(x)*(len(x)-1)) for x,m in zip((a,b),means))
    return dict(status="quarantined",ate_exact=str(ate),se=sqrt(float(var)),minimum_overlap=str(overlap),scope="fixed sample stratum weights; no causal identification or calibrated interval claim")

def ramsey_pruned(nodes):
    if type(nodes) is not int or not 3<=nodes<=6:raise ValueError("budget")
    from itertools import combinations
    edges=list(combinations(range(nodes),2));idx={e:i for i,e in enumerate(edges)}
    triangles=[tuple(idx[e] for e in combinations(t,2)) for t in combinations(range(nodes),3)]
    colors=[-1]*len(edges);colors[0]=0;visited=0
    def search(i):
        nonlocal visited
        visited+=1
        if any(colors[a]==colors[b]==colors[c]!=-1 for a,b,c in triangles):return None
        if i==len(edges):return [list(e) for j,e in enumerate(edges) if colors[j]==1]
        for v in (0,1):
            colors[i]=v;r=search(i+1)
            if r is not None:return r
        colors[i]=-1
        return None
    r=search(1)
    return dict(status="EXHAUSTED" if r is None else "COUNTEREXAMPLE",red_edges=r or [],visited=visited,formal_kernel_verified=False)
