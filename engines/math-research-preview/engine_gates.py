"""Scoped validation adapters; no changes to original engines."""
from knowledge_engine import ROOT
from evidence import record
from fractions import Fraction as F
from itertools import combinations
from hashlib import sha256
from pathlib import Path
import math
from regret_matching import regret
from push_sum import push_sum
from causal import estimate,identify
from connectivity import graph
from ramsey import ramsey

def reachable(n,edges,start,reverse=False):
    adj=[set() for _ in range(n)]
    for a,b in edges:
        if reverse:a,b=b,a
        adj[a].add(b)
    seen={start};todo=[start]
    while todo:
        for v in adj[todo.pop()]-seen:
            seen.add(v);todo.append(v)
    return seen

def game(d):
    r=regret(d);m=[[F(x) for x in row] for row in d["payoffs"]]
    p,q=([F(x) for x in r[k]] for k in ("row_policy","column_policy"))
    valid=all(x>=0 for x in p+q) and abs(sum(p)-1)<=F(1,10**10) and abs(sum(q)-1)<=F(1,10**10)
    if not valid:return r,False,"invalid policy"
    p=[x/sum(p) for x in p];q=[x/sum(q) for x in q]
    gap=max(sum(x*y for x,y in zip(row,q)) for row in m)-min(sum(x*y for x,y in zip(col,p)) for col in zip(*m))
    r["exact_gap"]=str(gap)
    ok=math.isclose(r["duality_gap"],float(gap),rel_tol=1e-7,abs_tol=1e-12)
    return r,ok,"exact normalized policy gap; not convergence guarantee"

def consensus(d):
    n=len(d["initial"]);edges=d["edges"]
    if not 1<=n<=128 or len(edges)>4096 or any(type(e) is not list or len(e)!=2 or any(type(v) is not int or not 0<=v<n for v in e) for e in edges):raise ValueError("invalid graph")
    if any(len(reachable(n,edges,0,rev))!=n for rev in (False,True)):
        return {"status":"ABSTAIN"},None,"strong connectivity not established"
    r=push_sum(d);mean=sum(map(F,d["initial"]))/n
    scale=max(1,max(map(abs,d["initial"])))
    error=max(abs(F(x)-mean) for x in r["estimates"])
    r["exact_max_error"]=str(error)
    return r,error<=F(scale)/10**6,"relative-to-input-scale consensus tolerance"

def connectivity(d):
    r=graph(d);n=d["nodes"];active=set(range(n))-set(d.get("removed",[]))
    parent=list(range(n))
    def root(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]];x=parent[x]
        return x
    for a,b in d["edges"]:
        if a in active and b in active:parent[root(a)]=root(b)
    counts={}
    for x in active:
        k=root(x);counts[k]=counts.get(k,0)+1
    sizes=sorted(counts.values(),reverse=True)
    return r,r["component_sizes"]==sizes and r["largest_component_fraction_original"]==max(sizes,default=0)/n,"independent union-find"

def ramsey_check(d):
    r=ramsey(d);n=d["nodes"]
    if r["status"]=="COUNTEREXAMPLE":
        red=set(map(tuple,r["red_edges"]))
        ok=red<=set(combinations(range(n),2)) and all(0<sum(e in red for e in combinations(t,2))<3 for t in combinations(range(n),3))
    else:
        # Independent analytical R(3,3)=6 bound, not formal kernel verification.
        ok=n==6 and r["status"]=="EXHAUSTED" and r["colourings_examined"]==2**(n*(n-1)//2-1)
    return r,ok,"triangle witness or known six-vertex bound"

def causal_check(d):
    p,rows=d["protocol"],d["rows"];decision=identify(p)
    if decision["status"]=="ABSTAIN":return decision,None,"identification gate"
    r=estimate(p,rows)
    groups={}
    for row in rows:
        key=tuple(row[k] for k in p["adjust"])
        groups.setdefault(key,[[],[]])[row[p["treatment"]]].append(F(row[p["outcome"]]))
    if any(not a or not b for a,b in groups.values()):
        return r,None if r["status"]=="ABSTAIN" else False,"empirical positivity"
    truth=sum((len(a)+len(b))*(sum(b)/len(b)-sum(a)/len(a)) for a,b in groups.values())/len(rows)
    return r,r.get("estimate")==float(truth) and r.get("ipw")==float(truth),"exact stratified sample contrast; assumptions not verified"

ADAPTERS={"regret_matching":game,"push_sum":consensus,"connectivity":connectivity,"ramsey":ramsey_check,"causal":causal_check}
def execute(name,parameters,registry,observation_id):
    if name not in ADAPTERS or type(observation_id) is not str or not 1<=len(observation_id)<=128:raise ValueError("invalid request")
    result,ok,scope=ADAPTERS[name](parameters)
    status="ABSTAIN" if ok is None else "quarantined" if ok else "REFERENCE_MISMATCH"
    output=dict(status=status,result=result,scope=scope)
    paths=[Path(__file__).resolve(),ROOT/"six-engine-preview"/(name+".py")]
    inputs=dict(parameters=parameters,observation_id=observation_id,sources={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths})
    env=record(__file__,inputs,output,{"theory":dict(status="blocked" if ok is None else "pass" if ok else "fail",evidence=scope)})
    return dict(output=output,evidence_id=registry.add(env),release_allowed=False)
