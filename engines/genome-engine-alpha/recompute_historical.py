"""Independent arithmetic replay of archived comparative, expanded and causal records."""
import json,sys,math,hashlib,zipfile
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from collections import Counter
counts=Counter();failures=[];unsupported=[]
def game(m,r):
    p,q=([F(x) for x in r[k]] for k in ("row_policy_exact","column_policy_exact"))
    upper=max(sum(F(m[i][j])*q[j] for j in range(len(q))) for i in range(len(p)))
    lower=min(sum(F(m[i][j])*p[i] for i in range(len(p))) for j in range(len(q)))
    span=max(F(x) for row in m for x in row)-min(F(x) for row in m for x in row)
    return sum(p)==sum(q)==1 and min(p+q)>=0 and upper-lower==F(r["gap_exact"]) and ((upper-lower)/(span or 1)<=F(1,1000))==(r["status"]=="certified_tolerance")
def consensus(inp,r):
    x,edges=inp
    if r["status"]=="ABSTAIN":return not edges
    err=max(abs(F(v)-sum(map(F,x))/len(x)) for v in r["estimates"])/F(max(map(abs,x)) or 1)
    return err==F(r["normalized_error_exact"]) and (err<=F(1e-6))==(r["status"]=="converged")
def expanded(k,x,r):
    if k=="game":return game(x,r)
    if k=="consensus":return consensus(x,r)
    if k=="queue":
        a,b,s=x
        return r["status"]=="ABSTAIN" if a>=b else F(r["W"])==F(1,b-a)
    if k=="exact":return F(r["solution"][0])*F(x[0][0])==F(x[1][0])
    if k=="ramsey":
        if x==6:return r["status"]=="EXHAUSTED" # known bound, not search replay
        red=set(map(tuple,r["red_edges"]))
        return r["status"]=="COUNTEREXAMPLE" and all(0<sum(e in red for e in combinations(t,2))<3 for t in combinations(range(x),3))
    if k=="graph":
        n,edges=x
        def components(skip=None,omit=None):
            left=set(range(n))-{skip};count=0
            while left:
                count+=1;todo=[left.pop()]
                while todo:
                    u=todo.pop()
                    for a,b in edges:
                        if tuple(sorted((a,b)))==omit:continue
                        v=b if a==u else a if b==u else None
                        if v in left:left.remove(v);todo.append(v)
            return count
        base=components()
        return r["components"]==base and r["articulation_points"]==[i for i in range(n) if components(i)>base] and sorted(map(tuple,r["bridges"]))==sorted(tuple(sorted(e)) for e in edges if components(omit=tuple(sorted(e)))>base)
    if k=="causal":
        if any(len(a)<2 or len(b)<2 for a,b in x):return r["status"]=="ABSTAIN"
        n=sum(len(a)+len(b) for a,b in x);ate=F(0);var=F(0)
        for a,b in x:
            w=F(len(a)+len(b),n);ma=F(sum(a),len(a));mb=F(sum(b),len(b));ate+=w*(mb-ma)
            for g,m in [(a,ma),(b,mb)]:var+=w*w*sum((F(v)-m)**2 for v in g)/(len(g)*(len(g)-1))
        return F(r["ate_exact"])==ate and math.isclose(r["se"],math.sqrt(float(var)),rel_tol=1e-12)
    raise ValueError(k)
def causal(row):
    groups={}
    for v in row["rows"]:groups.setdefault(v["z"],[[],[]])[v["t"]].append(v["y"])
    n=len(row["rows"]);ate=sum(F(len(a)+len(b),n)*(F(sum(b),len(b))-F(sum(a),len(a))) for a,b in groups.values())
    return row["result"]["estimate"]==row["result"]["ipw"]==float(ate)
archives={
"comparative":("17284720763","21f6611f446bb272f57a91f33393b7476c66b5e1715dc3cad7609edfc16a1681"),
"expanded":("17284271272","73a42703cef48ec9d734cb588c8a27982f6b63e12fc84fa678a0dc67f5d817cc"),
"causal":("17283978136","0a444f7619eb63d153f12efc28c3f15f100e224dd4c02dc5edc879df6cdde934")}
for kind,(aid,digest) in archives.items():
    p=Path("historical")/(kind+".zip")
    assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None
        docs=[json.loads(z.read(n)) for n in z.namelist() if n.endswith(".json")]
    doc=next(d for d in docs if isinstance(d,dict) and "records" in d)
    for i,row in enumerate(doc["records"]):
        checks=[]
        try:
            if kind=="comparative":
                for side in ("old","new"):
                    r=row[side]["result"];checks.append(game(row["inputs"],r) if row["kind"]=="game" else consensus(row["inputs"],r))
            elif kind=="expanded":checks.append(expanded(row["kind"],row["inputs"],row["actual"]))
            else:checks.append(causal(row))
            counts[kind]+=len(checks)
            if not all(checks):failures.append([kind,i,"reference mismatch"])
        except Exception as e:failures.append([kind,i,repr(e)])
report=dict(counts=dict(counts),failures=failures,scope="archived candidate certificates and causal point estimates; not all historical artifacts or original baselines",outstanding=["uncertainty calibration","knowledge utility","historical math archives not included in this replay","causal negative controls","original expanded baselines"])
Path("alpha-historical-replay.json").write_text(json.dumps(report,indent=2))
assert not failures,failures[:10]
