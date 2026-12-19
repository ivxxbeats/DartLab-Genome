"""Fixed-seed scoped benchmark. Failures retained, no maturity promotion."""
import json,random,time,tracemalloc,math
from fractions import Fraction as F
from itertools import combinations
from engine_improvements import adaptive_game,consensus_diagnostics,queue_mmc,resilience,stratified_diagnostics,ramsey_pruned,solve
from knowledge_engine import ROOT
from regret_matching import regret
from push_sum import push_sum
from ramsey import ramsey
from queue_mm1 import queue
def run():
    rng=random.Random(172032);rows=[]
    def add(kind,inputs,fn,check,baseline=None):
        start=time.perf_counter()
        try:
            actual=fn();elapsed=time.perf_counter()-start
            passed=bool(check(actual));error=None
        except Exception as e:
            actual=None;elapsed=time.perf_counter()-start;passed=False;error=repr(e)
        row=dict(kind=kind,inputs=inputs,actual=actual,passed=passed,seconds=elapsed,error=error)
        if baseline:
            start=time.perf_counter()
            try:row["baseline"]=baseline()
            except Exception as e:row["baseline_error"]=repr(e)
            row["baseline_seconds"]=time.perf_counter()-start
        rows.append(row)
    def gap(m,p,q):
        return max(sum(F(x)*y for x,y in zip(row,q)) for row in m)-min(sum(F(x)*y for x,y in zip(col,p)) for col in zip(*m))
    for i in range(2000):
        offset=[0,1e8,999999999][i%3];scale=[1e-7,1e-3,.1][i%3]
        m=[[offset+scale*rng.randint(-5,5) for j in range(2)] for k in range(2)]
        def verify(r):
            p,q=([F(x) for x in r[k]] for k in ("row_policy_exact","column_policy_exact"))
            g=gap(m,p,q);span=F(max(map(max,m)))-F(min(map(min,m)))
            return sum(p)==sum(q)==1 and min(p+q)>=0 and g==F(r["gap_exact"]) and (g/(span or 1)<=F(1,1000))==(r["status"]=="certified_tolerance") and r["total_iterations"]<=63
        def old():
            r=regret(dict(payoffs=m,steps=63))
            p,q=([F(x) for x in r[k]] for k in ("row_policy","column_policy"))
            g=gap(m,[x/sum(p) for x in p],[x/sum(q) for x in q])
            return dict(r,exact_gap=str(g),false_zero=r["duality_gap"]==0 and g>0)
        add("game",m,lambda:adaptive_game(m,63),verify,old)
    for i in range(2000):
        n=3+i%6;scale=[1e-8,1,1e8][i%3];x=[rng.randint(-5,5)*scale for _ in range(n)]
        edges=[[j,(j+1)%n] for j in range(n)] if i%2 else []
        def verify(r):
            if "estimates" not in r:return False
            target=sum(map(F,x))/n;err=max(abs(F(v)-target) for v in r["estimates"])/F(max(map(abs,x)) or 1)
            return F(r["target_exact"])==target and F(r["normalized_error_exact"])==err and (err<=F(1e-6))==(r["status"]=="converged")
        add("consensus",[x,edges],lambda:consensus_diagnostics(x,edges,100),verify,lambda:push_sum(dict(initial=x,edges=edges,steps=100)))
    for i in range(2000):
        a=rng.randint(-10,10);effect=rng.randint(-5,5);n=2+i%5
        groups=[[[a+j for j in range(n)],[a+effect+j for j in range(n)]]]
        if i%10==0:groups[0][0]=[a]
        def verify(r):
            if i%10==0:return r["status"]=="ABSTAIN"
            return F(r["ate_exact"])==effect and math.isclose(r["se"],math.sqrt((n+1)/6),rel_tol=1e-12) and F(r["minimum_overlap"])==F(1,2)
        add("causal",groups,lambda:stratified_diagnostics(groups),verify)
    for i in range(1500):
        n=3+i%12;edges=[[j,j+1] for j in range(n-1)]
        cycle=i%2
        if cycle:edges.append([0,n-1])
        add("graph",[n,edges],lambda:resilience(n,edges),lambda r:r["components"]==1 and r["articulation_points"]==([] if cycle else list(range(1,n-1))) and len(r["bridges"])==(0 if cycle else n-1))
    for i in range(1000):
        b=1+i%20;a=i%25
        add("queue",[a,b,1],lambda:queue_mmc(a,b,1),lambda r:r["status"]=="ABSTAIN" if a>=b else F(r["W"])==F(1,b-a),lambda:queue(dict(arrival_rate=a,service_rate=b)))
    for i in range(1000):
        a=rng.randint(1,100);b=rng.randint(-100,100)
        add("exact",[[a],[b]],lambda:solve([[a]],[b]),lambda r:F(r["solution"][0])*a==b)
    for i in range(500):
        n=3+i%4
        def verify(r):
            if n==6:return r["status"]=="EXHAUSTED"
            red=set(map(tuple,r["red_edges"]))
            return r["status"]=="COUNTEREXAMPLE" and all(0<sum(e in red for e in combinations(t,2))<3 for t in combinations(range(n),3))
        add("ramsey",n,lambda:ramsey_pruned(n),verify,lambda:ramsey(dict(nodes=n)))
    return rows
if __name__=="__main__":
    tracemalloc.start();start=time.perf_counter();rows=run()
    elapsed=time.perf_counter()-start;peak=tracemalloc.get_traced_memory()[1]
    summary={k:dict(cases=sum(r["kind"]==k for r in rows),passed=sum(r["kind"]==k and r["passed"] for r in rows)) for k in sorted({r["kind"] for r in rows})}
    with open("expanded-benchmark.json","w") as f:json.dump(dict(seed=172032,seconds=elapsed,python_traced_peak_bytes=peak,summary=summary,records=rows),f,allow_nan=False)
    print(summary)
    raise SystemExit(not all(r["passed"] for r in rows))
