"""Replay Round 20 solver cohorts with paired, alternating execution order."""
import random,time,json,statistics
from fractions import Fraction as F
from engine_improvements import adaptive_game,consensus_diagnostics
from continuous_solvers import game,consensus
def run():
    rng=random.Random(172032);rows=[]
    def pair(kind,inputs,old,new,verify):
        results={}
        order=[("old",old),("new",new)]
        if len(rows)%2:order.reverse()
        for name,fn in order:
            start=time.perf_counter_ns()
            try:
                r=fn();elapsed=time.perf_counter_ns()-start
                results[name]=dict(result=r,ns=elapsed,valid=bool(verify(r,name)))
            except Exception as e:results[name]=dict(valid=False,error=repr(e))
        rows.append(dict(kind=kind,inputs=inputs,**results))
    for i in range(2000):
        offset=[0,1e8,999999999][i%3];scale=[1e-7,1e-3,.1][i%3]
        m=[[offset+scale*rng.randint(-5,5) for j in range(2)] for k in range(2)]
        def verify(r,name):
            p,q=([F(x) for x in r[k]] for k in ("row_policy_exact","column_policy_exact"))
            g=max(sum(F(x)*y for x,y in zip(row,q)) for row in m)-min(sum(F(x)*y for x,y in zip(col,p)) for col in zip(*m))
            span=F(max(map(max,m)))-F(min(map(min,m)))
            return sum(p)==sum(q)==1 and min(p+q)>=0 and g==F(r["gap_exact"]) and (g/(span or 1)<=F(1,1000))==(r["status"]=="certified_tolerance") and r.get("total_iterations",r.get("iterations",0))<=63
        pair("game",m,lambda:adaptive_game(m,63),lambda:game(m,63),verify)
    for i in range(2000):
        n=3+i%6;scale=[1e-8,1,1e8][i%3];x=[rng.randint(-5,5)*scale for _ in range(n)]
        edges=[[j,(j+1)%n] for j in range(n)] if i%2 else []
        def verify(r,name):
            if name=="new" and not edges:return r["status"]=="ABSTAIN" and r["iterations"]==0
            if "estimates" not in r:return False
            err=max(abs(F(v)-sum(map(F,x))/n) for v in r["estimates"])/F(max(map(abs,x)) or 1)
            return err==F(r["normalized_error_exact"]) and (err<=F(1e-6))==(r["status"]=="converged") and r["iterations"]<=100
        pair("connected" if edges else "disconnected",[x,edges],lambda:consensus_diagnostics(x,edges,100),lambda:consensus(x,edges,100),verify)
    summary={}
    for kind in ("game","connected","disconnected"):
        subset=[r for r in rows if r["kind"]==kind];summary[kind]={}
        for name in ("old","new"):
            rr=[r[name] for r in subset];times=[r["ns"] for r in rr if "ns" in r]
            statuses={}
            for r in rr:
                s=r.get("result",{}).get("status","error");statuses[s]=statuses.get(s,0)+1
            summary[kind][name]=dict(cases=len(rr),valid=sum(r["valid"] for r in rr),statuses=statuses,total_ns=sum(times),median_ns=statistics.median(times) if times else None)
    with open("comparative-solvers.json","w") as f:json.dump(dict(seed=172032,summary=summary,records=rows),f,allow_nan=False)
    print(json.dumps(summary,indent=2))
    return all(r[n]["valid"] for r in rows for n in ("old","new"))
if __name__=="__main__":raise SystemExit(not run())
