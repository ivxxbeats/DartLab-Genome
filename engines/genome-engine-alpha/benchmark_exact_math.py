import json,random,math,itertools,time
from fractions import Fraction as F
from exact_math import determinant,solve,bezout,derivative,polynomial_gcd
rng=random.Random(172032)
rows=[]
def record(engine,inputs,actual,expected,start):
    ok=actual==expected
    rows.append(dict(engine=engine,inputs=inputs,actual=actual,expected=expected,passed=ok,elapsed_ns=time.perf_counter_ns()-start))
def mul(a,b):
    c=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):c[i+j]+=x*y
    return c
for i in range(1000):
    n=1+i%5;a=[[rng.randint(-9,9) for _ in range(n)] for _ in range(n)]
    t=time.perf_counter_ns();d=determinant(a)
    ref=sum((-1)**sum(p[j]>p[k] for j in range(n) for k in range(j+1,n))*math.prod(a[j][p[j]] for j in range(n)) for p in itertools.permutations(range(n)))
    record("determinant",a,str(d),str(ref),t)
    x=[rng.randint(-9,9) for _ in range(n)];b=[sum(v*w for v,w in zip(r,x)) for r in a]
    t=time.perf_counter_ns();s=solve(a,b)
    expected={"status":"unique","solution":list(map(str,x))} if ref else {"status":"ABSTAIN","reason":"singular matrix"}
    record("solve",[a,b],s,expected,t)
    a,b=[rng.randint(-10**9,10**9) for _ in range(2)]
    t=time.perf_counter_ns();g,u,v=bezout(a,b)
    record("bezout",[a,b],[g,a*u+b*v],[math.gcd(a,b)]*2,t)
    p=[rng.randint(-9,9) for _ in range(1+i%12)]
    t=time.perf_counter_ns();d=derivative(p)
    # Exact centered difference of a polynomial via coefficient expansion.
    ref=[(j+1)*p[j+1] for j in range(len(p)-1)]
    while ref and not ref[-1]:ref.pop()
    record("derivative",p,list(map(str,d)),list(map(str,ref)),t)
    h=[rng.randint(-9,9),1];a=mul(h,[1,1]);b=mul(h,[2,1])
    t=time.perf_counter_ns();g=polynomial_gcd(a,b)
    record("polynomial_gcd",[a,b],list(map(str,g)),list(map(str,h)),t)
with open("alpha-exact-evidence.json","w") as f:json.dump({"seed":172032,"records":rows},f)
assert len(rows)==5000 and all(r["passed"] for r in rows)
