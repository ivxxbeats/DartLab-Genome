import itertools as I,random,json,time,math,tracemalloc
from fractions import Fraction as F
import sympy as S
import math_expansion as E
rng=random.Random(27101);rows=[]
def check(engine,inputs,actual,expected,t):
    rows.append(dict(engine=engine,inputs=inputs,actual=actual,expected=expected,passed=actual==expected,elapsed_ns=time.perf_counter_ns()-t))
x=S.Symbol("x")
tracemalloc.start()
for i in range(200):
    a,b,m=rng.randint(-1000,1000),rng.randint(-1000,1000),rng.randint(1,500)
    t=time.perf_counter_ns();r=E.congruence(a,b,m)
    check("congruence",[a,b,m],[] if r is None else list(range(r[0],m,r[1])),[j for j in range(m) if (a*j-b)%m==0],t)
    p=[rng.randint(-9,9) for _ in range(1+i%8)]
    if not any(p):p[-1]=1
    t=time.perf_counter_ns();r=E.integer_roots(p,30)
    ref=S.Poly(sum(c*x**j for j,c in enumerate(p)),x).ground_roots()
    check("roots",p,r,sorted(int(k) for k in ref if k.is_Integer and abs(k)<=30),t)
    k=1+i%5;n=i%257;initial=[rng.randint(-3,3) for _ in range(k)];c=[rng.randint(-2,2) for _ in range(k)]
    t=time.perf_counter_ns();r=E.recurrence(initial,c,n)
    M=S.Matrix([c]+[[int(j==h) for j in range(k)] for h in range(k-1)])
    ref=initial[n] if n<k else (M**(n-k+1)*S.Matrix(initial[::-1]))[0]
    check("recurrence",[initial,c,n],str(r),str(ref),t)
    xs=rng.sample(range(-30,31),1+i%10);ys=[rng.randint(-30,30) for _ in xs]
    t=time.perf_counter_ns();r=E.interpolate(xs,ys)
    expr=sum(S.Rational(str(v))*S.prod(x-u for u in xs[:j]) for j,v in enumerate(r))
    check("interpolation",[xs,ys],str(S.expand(expr-S.interpolate(list(zip(xs,ys)),x))),"0",t)
    n=1+i%8;facts=[0] if i%2 else [];rules=[(rng.sample(range(n),rng.randrange(min(n,3)+1)),rng.randrange(n)) for _ in range(12)]
    t=time.perf_counter_ns();r,trace=E.horn(facts,rules)
    models=[set(j for j in range(n) if mask>>j&1) for mask in range(1<<n)]
    models=[v for v in models if set(facts)<=v and all(not set(p)<=v or h in v for p,h in rules)]
    known=set(facts);valid=True
    for j,h in trace:
        p,head=rules[j];valid &= head==h and set(p)<=known and h not in known;known.add(h)
    check("horn",[facts,rules],[r,valid and sorted(known)==r],[sorted(set.intersection(*models)),True],t);rows[-1]["trace"]=trace
    n=1+i%8;cs=[[rng.choice([-1,1])*rng.randint(1,n) for _ in range(rng.randrange(5))] for _ in range(rng.randrange(20))]
    t=time.perf_counter_ns();r=E.dpll(n,cs)
    def sat(v):return all(any(v[abs(j)-1]==(j>0) for j in c) for c in cs)
    ref=any(sat(v) for v in I.product([False,True],repeat=n))
    check("dpll",[n,cs],[r is not None,r is None or sat(r)],[ref,True],t);rows[-1]["certificate"]=r
    n=1+i%7;a=[[str(F(rng.randint(-20,20),rng.randint(1,7))) for _ in range(n)] for _ in range(n)]
    t=time.perf_counter_ns();v,p=E.assignment(a)
    ref=min(sum(F(a[j][q[j]]) for j in range(n)) for q in I.permutations(range(n)))
    check("assignment",a,[str(v),sorted(p)==list(range(n)) and sum(F(a[j][p[j]]) for j in range(n))==v],[str(ref),True],t);rows[-1]["certificate"]=p
for name,args in [("congruence",[1,2,0]),("integer_roots",[[0],10]),("integer_roots",[[1],1001]),("recurrence",[[1],[1],257]),("interpolate",[[1,1],[2,3]]),("dpll",[17,[]]),("assignment",[[[0]*13]*13])]:
    try:getattr(E,name)(*args);ok=False
    except ValueError:ok=True
    rows.append(dict(engine="rejection",function=name,inputs=args,passed=ok))
with open("alpha-expansion-audit.json","w") as f:json.dump(dict(seed=27101,reference=S.__version__,peak_python_bytes=tracemalloc.get_traced_memory()[1],records=rows),f)
assert len(rows)==1407 and all(r["passed"] for r in rows)
