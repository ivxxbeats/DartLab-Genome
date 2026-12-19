import json,random,itertools as I,time
from fractions import Fraction as F
import final_mathematics as E
import math_expansion as M
import sympy as S
rng=random.Random(27201);rows=[]
def record(engine,inputs,a,b):
    rows.append(dict(engine=engine,inputs=inputs,actual=a,expected=b,passed=a==b))
for k in range(200):
    n=k%5;p=F(k%11,10);edges=list(I.combinations(range(n),2));ref=dict(edges=F(0),triangles=F(0),isolated=F(0))
    for bits in I.product([0,1],repeat=len(edges)):
        g={e for e,b in zip(edges,bits) if b};w=p**len(g)*(1-p)**(len(edges)-len(g))
        ref["edges"]+=w*len(g);ref["triangles"]+=w*sum(all(e in g for e in I.combinations(t,2)) for t in I.combinations(range(n),3));ref["isolated"]+=w*sum(not any(i in e for e in g) for i in range(n))
    record("graph",[n,str(p)],E.graph_identities(n,str(p)),ref)
    m,n=1+k%5,1+k%4;a=[[rng.randint(-3,3) for j in range(n)] for i in range(m)];b=[[rng.randint(-3,3) for j in range(n)] for i in range(m)]
    ref=[(i,j) for i in range(m) for j in range(n) if not any(a[h][j]>a[i][j] for h in range(m)) and not any(b[i][h]>b[i][j] for h in range(n))]
    record("nash",[a,b],E.pure_nash(a,b),ref)
    n=1+k%6;v=[0]+[rng.randint(-10,20) for _ in range((1<<n)-1)];phi=[F(0)]*n;count=0
    for order in I.permutations(range(n)):
        s=0;count+=1
        for i in order:phi[i]+=v[s|1<<i]-v[s];s|=1<<i
    phi=[x/count for x in phi];r=E.shapley_core(n,v)
    deficits=[v[s]-sum(phi[i] for i in range(n) if s>>i&1) for s in range(1<<n)]
    record("shapley",[n,v],r,dict(shapley=phi,efficient=True,in_core=max(deficits)<=0,max_deficit=max(deficits)))
# Replay exact historical RNG stream by running original audit with interpolation capture.
# Separate fresh interpolation fixtures retain actual coefficients.
x=S.Symbol("x")
for k in range(200):
    xs=rng.sample(range(-30,31),1+k%16);ys=[rng.randint(-30,30) for _ in xs];c=M.interpolate(xs,ys)
    expr=sum(S.Rational(str(v))*S.prod(x-u for u in xs[:j]) for j,v in enumerate(c))
    record("interpolation",[xs,ys],str(S.expand(expr-S.interpolate(list(zip(xs,ys)),x))),"0");rows[-1]["coefficients"]=list(map(str,c))
for name,args in [("congruence",[1,2,0]),("integer_roots",[[0],10]),("integer_roots",[[1],1001]),("recurrence",[[1],[1],257]),("interpolate",[[1,1],[2,3]]),("dpll",[17,[]]),("assignment",[[[0]*13]*13])]:
    try:getattr(M,name)(*args);ok=False
    except ValueError:ok=True
    record("rejection",[name,args],ok,True)
with open("alpha-final-mathematics.json","w") as f:json.dump(dict(seed=27201,records=rows),f,default=str)
assert len(rows)==807 and all(r["passed"] for r in rows)
