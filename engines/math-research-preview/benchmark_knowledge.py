"""Fresh deterministic synthetic benchmark, with raw inputs and outcomes."""
import random,json,time,tracemalloc
from fractions import Fraction
from scientific_knowledge import screen,queue_reference,dimensions,theorem_search,invalidated
def run():
    rng=random.Random(172029); rows=[]
    def check(kind,inputs,actual,expected):
        rows.append(dict(kind=kind,inputs=inputs,actual=actual,expected=expected,passed=actual==expected))
    for i in range(1000):
        a,b=rng.randrange(0,1000),rng.randrange(1,1000)
        r=queue_reference(a,b)
        expected=a<b
        ok=r["status"]=="reference"
        if ok and expected:
            ok=Fraction(r["W"])*(b-a)==1 and Fraction(r["L"])==a*Fraction(r["W"]) and Fraction(r["rho"])*b==a
        check("queue",[a,b],ok,expected)
        flags={str(j):bool(rng.randrange(2)) for j in range(8)}
        check("assumptions",flags,screen(flags)["status"]=="ABSTAIN",False in flags.values())
        d=[rng.randrange(-4,5) for j in range(7)]; e=d.copy()
        if i%2:e[rng.randrange(7)]+=1
        check("dimensions",[d,e],dimensions([d,e])["compatible"],i%2==0)
        c=[rng.randrange(-3,4) for j in range(3)] if i%2 else [0,0,0]
        b=rng.randrange(-3,4) if i%2 else 0
        domain=[-2,0,2]; r=theorem_search(c,b,domain)
        expected=all(x==0 for x in c) and b==0
        valid=r["status"]=="finite_domain_verified" if expected else r["status"]=="counterexample" and sum(x*y for x,y in zip(c,r["witness"]))!=b
        check("finite_theorem",[c,b,domain],valid,True)
        parents={str(j):[str(k) for k in range(j) if rng.random()<.12] for j in range(20)}
        root=str(rng.randrange(20)); expected={root}
        for j in range(20):
            if expected.intersection(parents[str(j)]):expected.add(str(j))
        check("dependency",[parents,root],invalidated(parents,[root]),sorted(expected))
    return rows
if __name__=="__main__":
    tracemalloc.start();start=time.perf_counter();rows=run();elapsed=time.perf_counter()-start
    peak=tracemalloc.get_traced_memory()[1]
    summary={k:{"cases":sum(r["kind"]==k for r in rows),"passed":sum(r["kind"]==k and r["passed"] for r in rows)} for k in sorted({r["kind"] for r in rows})}
    report=dict(seed=172029,scope="synthetic scoped correctness; not empirical validation",seconds=elapsed,python_traced_peak_bytes=peak,summary=summary,records=rows)
    with open("knowledge-benchmark.json","w") as f:json.dump(report,f)
    print(json.dumps(summary))
    raise SystemExit(not all(r["passed"] for r in rows))
