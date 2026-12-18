"""GCRI 2.1: bounded independent-reference synthetic checks."""
import argparse
import itertools
import json
import math
import random
from fractions import Fraction as F
from sweep import cases, run

def campaign(seed):
    rng=random.Random(seed)
    receipt=run()
    receipt["campaign"]="gcri-2.1"
    receipt["seed"]=seed
    receipt["evidence_type"]="synthetic_reference_comparison"
    records=receipt["records"]
    c=cases()
    def check(name,args,oracle,reference):
        row=dict(engine=name,inputs=args,reference=reference)
        try:
            out=c[name][0](*args)
            row.update(output=out,passed=bool(oracle(out)))
        except Exception as e:
            row.update(passed=False,error=repr(e))
        records.append(row)
    def close(a,b):
        return math.isclose(a,float(b),rel_tol=1e-9,abs_tol=1e-9)
    # Exact 2x2 minimax: maximize lower envelope at endpoints/intersection.
    for _ in range(24):
        a,b,d,e=[rng.randint(-20,20) for _ in range(4)]
        candidates=[F(0),F(1)]
        denom=a-d-b+e
        if denom:
            p=F(e-d,denom)
            if 0<=p<=1:candidates.append(p)
        value=max(min(d+p*(a-d),e+p*(b-e)) for p in candidates)
        check("regret_matching",(dict(payoffs=[[a,b],[d,e]],steps=10000),),
              lambda r:r["lower_value"]<=float(value)+1e-9 and r["upper_value"]>=float(value)-1e-9 and r["duality_gap"]<=4,
              "Exact rational 2x2 lower envelope; absolute gap <=4 on [-20,20] payoff domain.")
    # Exact rational transition matrix, independently constructed by destination.
    for _ in range(12):
        n=rng.randint(3,6)
        edges=[[i,j] for i in range(n) for j in range(n) if i!=j and rng.random()<.35]
        x=[rng.randint(-100,100) for i in range(n)]
        steps=8
        matrix=[[F(int(i==j or [j,i] in edges),1+sum([j,k] in edges for k in range(n) if k!=j)) for j in range(n)] for i in range(n)]
        v=list(map(F,x));w=[F(1)]*n
        for k in range(steps):
            v=[sum(a*b for a,b in zip(row,v)) for row in matrix]
            w=[sum(a*b for a,b in zip(row,w)) for row in matrix]
        expected=[a/b for a,b in zip(v,w)]
        check("push_sum",(dict(initial=x,edges=edges,steps=steps),),lambda r:all(close(a,b) for a,b in zip(r["estimates"],expected)) and len(r["estimates"])==n,"Exact rational transition matrix, including disconnected cases.")
    # Independent full enumeration without colour reversal.
    for n in (3,4,5,6):
        edges=list(itertools.combinations(range(n),2))
        triples=list(itertools.combinations(range(n),3))
        tri=[[edges.index(e) for e in itertools.combinations(t,2)] for t in triples]
        exists=any(all(len({bits[i] for i in t})==2 for t in tri) for bits in itertools.product((0,1),repeat=len(edges)))
        def witness(r):
            if not exists:return r["status"]=="EXHAUSTED"
            red={tuple(e) for e in r["red_edges"]}
            return r["status"]=="COUNTEREXAMPLE" and red<=set(edges) and all(0<sum(e in red for e in itertools.combinations(t,2))<3 for t in triples)
        check("ramsey",(dict(nodes=n),),witness,"Independent full binary enumeration and returned witness check; not formal proof.")
    # Exhaustive four-vertex graphs, all removal subsets; transitive closure oracle.
    n=4; pairs=list(itertools.combinations(range(n),2))
    for mask in range(64):
        edges=[list(e) for i,e in enumerate(pairs) if mask>>i&1]
        for removed_mask in range(16):
            removed=[i for i in range(n) if removed_mask>>i&1]
            live=set(range(n))-set(removed)
            reach={(i,i) for i in live}|{(a,b) for e in edges if set(e)<=live for a,b in (e,e[::-1])}
            for k in live:
                reach|={(i,j) for i in live for j in live if (i,k) in reach and (k,j) in reach}
            groups={frozenset(j for j in live if (i,j) in reach) for i in live}
            sizes=sorted(map(len,groups))
            check("connectivity",(dict(nodes=n,edges=edges,removed=removed),),lambda r:sorted(r["component_sizes"])==sizes and close(r["largest_component_fraction_original"],max(sizes,default=0)/n),"Independent transitive closure.")
    for service in (1e-9,1,1e9):
        for ratio in (0,.5,.99,1-2**-40,1,1.01):
            arrival=service*ratio
            if arrival > 1e9:
                def reject_outside_domain(d):
                    try:
                        c["queue_mm1"][0](d)
                    except ValueError as exc:
                        return {"rejected": True, "reason": str(exc)}
                    return {"rejected": False}
                row=dict(engine="queue_mm1", inputs=[dict(arrival_rate=arrival,service_rate=service)], reference="Documented arrival_rate maximum 1e9; out-of-domain input must be rejected.")
                try:
                    out=reject_outside_domain(row["inputs"][0])
                    row.update(output=out,passed=out["rejected"] and out.get("reason")=="Invalid arrival_rate")
                except Exception as exc:
                    row.update(passed=False,error=repr(exc))
                records.append(row)
                continue
            a,s=F(arrival),F(service)
            check("queue_mm1",(dict(arrival_rate=arrival,service_rate=service),),lambda r:(r["stable"] and close(r["mean_system_time"],1/(s-a)) and close(r["mean_wait_queue"],a/(s*(s-a)))) if a<s else (not r["stable"] and r["mean_system_time"] is None and r["mean_wait_queue"] is None),"Exact rational formula on represented binary inputs.")
    _,args=c["causal"]
    p=dict(args[0],observed=["t","y","z"],confounders=["z"],adjust=["z"],edges=[["z","t"],["z","y"],["t","y"]])
    rows=[dict(z=z,t=t,y=10*z+3*t) for z in (0,1) for t in (0,1) for _ in range(1+3*int(z==t))]
    check("causal",(p,rows),lambda r:close(r["estimate"],3) and close(r["ipw"],3),"Known structural effect with imbalanced confounder.")
    for protocol,data in [(dict(p,adjust=[]),rows),(p,[r for r in rows if not(r["z"]==1 and r["t"]==0)]),(dict(p,selection="selected"),rows),(dict(p,exchangeability=False),rows)]:
        check("causal",(protocol,data),lambda r:r["status"]=="ABSTAIN","Prespecified identification or positivity failure.")
    receipt["passed"]=all(r["passed"] for r in records)
    return receipt

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--seed",type=int,default=20261218,choices=range(20261218,20261225))
    p.add_argument("--output",required=True)
    a=p.parse_args()
    r=campaign(a.seed)
    with open(a.output,"w",encoding="utf-8") as f:json.dump(r,f,indent=2,allow_nan=False)
    print("Checks:",len(r["records"]),"passed:",sum(x["passed"] for x in r["records"]))
    for index, row in enumerate(r["records"]):
        if not row["passed"]:
            print("FAILED CASE", index, json.dumps(row, sort_keys=True, allow_nan=False), flush=True)
    raise SystemExit(0 if r["passed"] else 1)
