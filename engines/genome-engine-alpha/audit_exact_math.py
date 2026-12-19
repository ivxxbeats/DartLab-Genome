import json,random,time,tracemalloc,math
from fractions import Fraction as F
import sympy as S
import exact_math_hardened as E
rng=random.Random(98173)
rows=[]
def check(name,inputs,actual,expected,elapsed):
    rows.append(dict(engine=name,inputs=inputs,actual=actual,expected=expected,passed=actual==expected,elapsed_ns=elapsed))
def timed(fn,*args):
    t=time.perf_counter_ns();v=fn(*args);return v,time.perf_counter_ns()-t
def strings(v):return list(map(str,v))
x=S.Symbol("x")
tracemalloc.start()
for i in range(200):
    n=1+i%12
    a=[[str(F(rng.randint(-20,20),rng.randint(1,9))) for j in range(n)] for k in range(n)]
    if i%5==0 and n>1:a[-1]=a[0].copy()
    m=S.Matrix(a);ref=m.det()
    d,t=timed(E.determinant,a);check("determinant",a,str(d),str(ref),t)
    v=S.Matrix([rng.randint(-10,10) for j in range(n)]);b=strings(m*v)
    z,t=timed(E.solve,a,b)
    expected=dict(status="unique",solution=strings(v)) if ref else dict(status="ABSTAIN",reason="singular matrix")
    check("solve",[a,b],z,expected,t)
    a,b=(rng.randint(-10**80,10**80),0 if i%5==0 else rng.randint(-10**80,10**80))
    (g,u,v),t=timed(E.bezout,a,b)
    rows.append(dict(engine="bezout",inputs=[a,b],certificate=[g,u,v],expected_gcd=math.gcd(a,b),passed=g==math.gcd(a,b) and a*u+b*v==g,elapsed_ns=t))
    p=[rng.randint(-9,9) for j in range(1+i%33)];q=[rng.randint(-9,9) for j in range(1+(i*7)%33)]
    if i%7==0:p=[]
    P=S.Poly(sum(c*x**j for j,c in enumerate(p)),x,domain=S.QQ);Q=S.Poly(sum(c*x**j for j,c in enumerate(q)),x,domain=S.QQ)
    def coeffs(P):return [] if P.is_zero else strings(reversed(P.all_coeffs()))
    d,t=timed(E.derivative,p);check("derivative",p,strings(d),coeffs(P.diff()),t)
    g,t=timed(E.polynomial_gcd,p,q);check("polynomial_gcd",[p,q],strings(g),coeffs(P.gcd(Q)),t)
for fn,args in [(E.determinant,[[[0]*13]*13]),(E.derivative,[[1]*34]),(E.derivative,[["1e999999999"]]),(E.derivative,[[True]]),(E.solve,[[[1]],[]]),(E.bezout,[10**81,1])]:
    try:fn(*args);ok=False
    except ValueError:ok=True
    rows.append(dict(engine="input_rejection",function=fn.__name__,passed=ok))
peak=tracemalloc.get_traced_memory()[1]
with open("alpha-math-audit.json","w") as f:json.dump(dict(seed=98173,sympy=S.__version__,peak_python_bytes=peak,records=rows),f)
assert len(rows)==1006 and all(r["passed"] for r in rows)
