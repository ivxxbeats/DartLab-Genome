import itertools as I,random,json,time
from fractions import Fraction as F
import math_expansion as E
rng=random.Random(27001);rows=[]
def rec(name,inputs,actual,expected,t):
    rows.append(dict(engine=name,inputs=inputs,actual=actual,expected=expected,passed=actual==expected,elapsed_ns=time.perf_counter_ns()-t))
for i in range(300):
    a,b,m=rng.randint(-50,50),rng.randint(-50,50),rng.randint(1,100)
    t=time.perf_counter_ns();r=E.congruence(a,b,m)
    rec("congruence",[a,b,m],[] if r is None else list(range(r[0],m,r[1])),[x for x in range(m) if (a*x-b)%m==0],t)
    u,v=rng.randint(-20,20),rng.randint(-20,20);p=[u*v,-u-v,1]
    t=time.perf_counter_ns();rec("roots",p,E.integer_roots(p,20),sorted(set([u,v])),t)
    n=i%40;t=time.perf_counter_ns();r=E.recurrence([0,1],[1,1],n)
    a,b=0,1
    for _ in range(n):a,b=b,a+b
    rec("recurrence",n,str(r),str(a),t)
    xs=rng.sample(range(-20,21),1+i%8);ys=[x*x+3*x+2 for x in xs]
    t=time.perf_counter_ns();c=E.interpolate(xs,ys)
    def ev(x):
        v=F(0)
        for j in range(len(c)-1,-1,-1):v=c[j]+(x-xs[j])*v
        return v
    rec("interpolation",[xs,ys],[str(ev(x)) for x in xs],list(map(str,ys)),t)
    n=1+i%8;facts=[0];rules=[([j],j+1) for j in range(n)];rng.shuffle(rules)
    t=time.perf_counter_ns();r,trace=E.horn(facts,rules);rec("horn",[facts,rules],r,list(range(n+1)),t);rows[-1]["trace"]=trace
    n=1+i%6;cs=[[rng.choice([-1,1])*rng.randint(1,n) for _ in range(i%4)] for _ in range(i%10)]
    def sat(a):return all(any(a[abs(v)-1]==(v>0) for v in c) for c in cs)
    t=time.perf_counter_ns();r=E.dpll(n,cs);expected=any(sat(a) for a in I.product([False,True],repeat=n))
    rec("dpll",[n,cs],r is not None and sat(r),expected,t);rows[-1]["assignment"]=r;rows[-1]["passed"] &= (r is not None)==expected
    n=1+i%6;cost=[[rng.randint(-20,20) for _ in range(n)] for _ in range(n)]
    t=time.perf_counter_ns();v,p=E.assignment(cost);ref=min(sum(cost[j][q[j]] for j in range(n)) for q in I.permutations(range(n)))
    rec("assignment",cost,str(v),str(ref),t);rows[-1]["assignment"]=p;rows[-1]["passed"] &= sorted(p)==list(range(n)) and sum(cost[j][p[j]] for j in range(n))==v
with open("alpha-math-expansion.json","w") as f:json.dump(dict(seed=27001,records=rows),f)
assert len(rows)==2100 and all(r["passed"] for r in rows)
