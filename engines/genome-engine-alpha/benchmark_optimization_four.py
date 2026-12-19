import random,time,json,statistics,itertools
from fractions import Fraction as F
import alpha_solvers as a
import causal,queue_mm1,connectivity,final_mathematics as m
import optimization_candidates_four as c
rng=random.Random(27305);rows=[]
def pair(k,args,old,new,verify):
    out={}
    for label,fn in ([("old",old),("new",new)] if len(rows)%2==0 else [("new",new),("old",old)]):
        t=time.perf_counter_ns();v=fn(*args);out[label]=dict(ns=time.perf_counter_ns()-t,result=v)
    rows.append(dict(engine=k,inputs=args,passed=verify(out["old"]["result"],out["new"]["result"]),**out))
p=dict(treatment="t",outcome="y",estimand="ATE",selection="unselected",confounders=[],mediators=[],colliders=[],adjust=[],observed=["t","y"],edges=[["t","y"]],**{k:True for k in ("consistency","exchangeability","measurement","temporal_order","no_interference","positivity")})
for i in range(100):
    mat=[[rng.randint(-20,20) for j in range(2)] for k in range(2)]
    def cert(r):
        x,y=map(F,r["row_policy_exact"]),map(F,r["column_policy_exact"]);x,y=list(x),list(y)
        gap=max(sum(v*w for v,w in zip(row,y)) for row in mat)-min(sum(v*w for v,w in zip(col,x)) for col in zip(*mat))
        return sum(x)==sum(y)==1 and min(x+y)>=0 and gap==F(r["gap_exact"])
    pair("game",[mat,64],a.game,c.game,lambda x,y:cert(x) and cert(y) and F(y["gap_exact"])==0)
    n=2+i%12;initial=[rng.randint(-20,20) for j in range(n)];edges=[[j,(j+1)%n] for j in range(n)]
    def valid(r):
        target=sum(map(F,initial))/n;scale=max(map(abs,initial)) or 1
        err=max(abs(F(v)-target) for v in r["estimates"])/scale
        return err==F(r["normalized_error_exact"]) and (r["status"]!="converged" or err<=F(1e-6))
    pair("consensus",[initial,edges,100],a.consensus,c.consensus,lambda x,y:valid(x) and valid(y) and abs(float(F(x["normalized_error_exact"])-F(y["normalized_error_exact"])))<1e-12)
    data=[dict(t=j%2,y=rng.randint(-100,100)) for j in range(2+i*2)]
    ref=sum(F(r["y"]) for r in data if r["t"])/ (len(data)//2)-sum(F(r["y"]) for r in data if not r["t"])/(len(data)//2)
    pair("causal",[p,data],causal.estimate,c.estimate,lambda x,y:x==y and y["estimate"]==float(ref))
    d=dict(arrival_rate=i,service_rate=100)
    pair("queue",[d],queue_mm1.queue,c.queue,lambda x,y:x==y and y["mean_system_time"]==1/(100-i))
    n=1+i;edges=[[rng.randrange(n),rng.randrange(n)] for j in range(i*3)];d=dict(nodes=n,edges=edges,removed=list(range(i%3)) if n>=3 else [])
    pair("graph",[d],connectivity.graph,c.graph,lambda x,y:x==y and sum(y["component_sizes"])==n-len(d["removed"]))
    n=i%20;prob=F(i,100)
    pair("identities",[n,str(prob)],m.graph_identities,c.graph_identities,lambda x,y:x==y and y["edges"]==n*(n-1)*prob/2)
    n=1+i%8;u=[[rng.randint(-5,5) for j in range(n)] for k in range(n)];v=[[rng.randint(-5,5) for j in range(n)] for k in range(n)]
    ref=[(j,k) for j in range(n) for k in range(n) if all(u[j][k]>=u[l][k] and v[j][k]>=v[j][l] for l in range(n))]
    pair("nash",[u,v],m.pure_nash,c.pure_nash,lambda x,y:x==y==ref)
summary={k:{s:statistics.median(v[s]["ns"] for v in rows if v["engine"]==k) for s in ("old","new")} for k in sorted({v["engine"] for v in rows})}
with open("alpha-candidate-four.json","w") as f:json.dump(dict(seed=27305,records=rows,summary=summary,scope="2x2 game fast path; unadjusted causal fixtures; graph baseline agreement; no broad certification"),f,default=str)
assert all(v["passed"] for v in rows)
