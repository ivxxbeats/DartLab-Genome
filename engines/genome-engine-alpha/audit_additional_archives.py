"""Independent references for additional archived cohorts."""
import json,zipfile,hashlib,math,itertools
from pathlib import Path
from fractions import Fraction as F
from statistics import NormalDist
from collections import Counter
import sympy as S
counts=Counter();errors=[]
def load(name,digest):
    p=Path("historical")/(name+".zip")
    assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None
        return json.loads(z.read(next(n for n in z.namelist() if n.endswith(".json"))))
def check(k,ok):
    counts[k]+=1
    if not ok:errors.append([k,counts[k]])
u=load("uncertainty","b4a0a478c4726135c7000bb5e25edf51e0aa792077563bdb828949d7241dfc71")
for cell in u["results"]:
    hits=0
    for r in cell["records"]:
        half=NormalDist().inv_cdf((1+cell["level"])/2)*3/math.sqrt(cell["n"])
        hit=r["lower"]<=2<=r["upper"];hits+=hit
        check("uncertainty",hit==r["covered"] and math.isclose(r["mean"]-r["lower"],half,abs_tol=1e-12) and math.isclose(r["upper"]-r["mean"],half,abs_tol=1e-12))
    rate=hits/len(cell["records"])
    check("calibration_summary",rate==cell["rate"] and abs(rate-cell["level"])<=math.sqrt(math.log(1800)/(2*len(cell["records"]))))
k=load("knowledge","4ed8e8d07781fc9550afc01fd7c3c84f2d5dae4270daef92555cf67bcadffe7c")
for r in k["records"]:
    x=r["inputs"];kind=r["kind"]
    if kind=="queue":ref=x[0]<x[1]
    elif kind=="assumptions":ref=not all(x.values())
    elif kind=="dimensions":ref=x[0]==x[1]
    elif kind=="finite_theorem":ref=True # archived boolean only, no witness retained
    elif kind=="dependency":
        graph,root=x;seen={root}
        while True:
            new=seen|{v for v,p in graph.items() if seen.intersection(p)}
            if new==seen:break
            seen=new
        ref=sorted(seen)
    else:raise ValueError(kind)
    check("knowledge_"+kind,r["actual"]==ref)
m=load("math","53d74b0c51dae944ab8826e25c10f03a0db7d0b33e4b9d22e5d320f9886b741f")
t=S.Symbol("t")
for r in m["records"]:
    kind=r["engine"]
    if kind=="input_rejection":continue
    x=r["inputs"]
    if kind=="determinant":ok=F(r["actual"])==F(str(S.Matrix(x).det()))
    elif kind=="solve":
        a,b=x;A=S.Matrix(a);v=r["actual"]
        ok=(v["status"]=="ABSTAIN") if A.det()==0 else A*S.Matrix(v["solution"])==S.Matrix(b)
    elif kind=="bezout":
        a,b=x;g,u,v=r["certificate"];ok=g==math.gcd(a,b)==a*u+b*v
    else:
        def poly(c):return S.Poly(sum(S.Rational(v)*t**i for i,v in enumerate(c)),t,domain=S.QQ)
        if kind=="derivative":ref=poly(x).diff()
        elif kind=="polynomial_gcd":ref=poly(x[0]).gcd(poly(x[1]))
        else:raise ValueError(kind)
        ok=poly(r["actual"])==ref
    check("math_"+kind,ok)
report=dict(counts=dict(counts),errors=errors,limitations=["uncertainty raw observations absent; interval arithmetic only","knowledge finite theorem witnesses absent; boolean only","retrieval utility not established","historical rejection cases not replayed here","other historical archives and baseline outputs remain outside scope"])
Path("alpha-final-archive-audit.json").write_text(json.dumps(report,indent=2))
assert not errors,errors[:10]
