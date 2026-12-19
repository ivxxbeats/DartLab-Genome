import json,time,random,itertools,statistics
from fractions import Fraction as F
import sympy as S
import exact_math_hardened as old
import math_expansion as m
import optimization_candidates_two as new
rng=random.Random(27303);rows=[]
def pair(k,args,a,b,ref):
    out={}
    for label,fn in ([("old",a),("new",b)] if len(rows)%2==0 else [("new",b),("old",a)]):
        t=time.perf_counter_ns();v=fn(*args);out[label]=dict(ns=time.perf_counter_ns()-t,result=v)
    ok=ref(out["old"]["result"]) and ref(out["new"]["result"])
    rows.append(dict(engine=k,inputs=args,passed=ok,**out))
x=S.Symbol("x")
for i in range(120):
    n=1+i%12;a=[[str(F(rng.randint(-20,20),rng.randint(1,7))) for j in range(n)] for k in range(n)]
    if i%5==0 and n>1:a[-1]=a[0][:]
    A=S.Matrix(a);d=A.det();b=list(map(str,A*S.Matrix([rng.randint(-9,9) for j in range(n)])))
    pair("determinant",[a],old.determinant,new.determinant,lambda v:F(v)==F(str(d)))
    pair("solve",[a,b],old.solve,new.solve,lambda v:v["status"]=="ABSTAIN" if not d else v["status"]=="unique" and A*S.Matrix(v["solution"])==S.Matrix(b))
    p=[rng.randint(-9,9) for j in range(1+i%33)];q=[rng.randint(-9,9) for j in range(1+(i*7)%33)]
    def poly(a):return S.Poly(sum(S.Rational(str(v))*x**j for j,v in enumerate(a)),x,domain=S.QQ)
    g=poly(p).gcd(poly(q))
    pair("polynomial_gcd",[p,q],old.polynomial_gcd,new.polynomial_gcd,lambda v:poly(v)==g)
    n=1+i%10;cs=[[rng.choice((-1,1))*rng.randint(1,n) for j in range(1+i%4)] for k in range(i%30)]
    def valid(a):return all(any(a[abs(v)-1]==(v>0) for v in c) for c in cs)
    sat=any(valid(a) for a in itertools.product((False,True),repeat=n))
    pair("dpll",[n,cs],m.dpll,new.dpll,lambda v:(not sat) if v is None else sat and valid(v))
    n=1+i%7;a=[[str(F(rng.randint(-20,20),rng.randint(1,7))) for j in range(n)] for k in range(n)]
    ref=min((sum(F(a[j][p[j]]) for j in range(n)),p) for p in itertools.permutations(range(n)))
    pair("assignment",[a],m.assignment,new.assignment,lambda v:v==ref)
summary={k:{s:statistics.median(r[s]["ns"] for r in rows if r["engine"]==k) for s in ("old","new")} for k in sorted({r["engine"] for r in rows})}
with open("alpha-candidate-two.json","w") as f:json.dump(dict(seed=27303,records=rows,summary=summary),f,default=str)
assert all(r["passed"] for r in rows)
