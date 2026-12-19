"""Synthetic integration benchmark; every observation remains quarantined."""
import json,random,time
from pathlib import Path
from knowledge_engine import execute_queue,REQUIRED
from persistent_registry import PersistentRegistry
from scientific_knowledge import invalidated,dimensions
def run():
    rng=random.Random(172030); rows=[];start=time.perf_counter()
    db=PersistentRegistry("integration-evidence.sqlite")
    try:
        for i in range(300):
            b=rng.randint(1,1000)
            a=[b/2,b,b+1,b*(1-2**-40)][i%4]
            flags=dict.fromkeys(REQUIRED,True)
            if i%7==0:flags["stationarity"]=False
            expected="ABSTAIN" if not all(flags.values()) or a>=b else "quarantined"
            result=execute_queue(dict(arrival_rate=a,service_rate=b),flags,db,observation_id=f'172030:{i}')
            rows.append(dict(kind="queue",inputs=[a,b,flags],expected=expected,actual=result,passed=result["output"]["status"]==expected and not result["release_allowed"]))
        for n in (100,500,1000):
            parents={str(i):[str(i-1)] if i else [] for i in range(n)}
            actual=invalidated(parents,["0"])
            rows.append(dict(kind="dependency_chain",n=n,passed=set(actual)==set(parents)))
        for bad in ([],[[1,2]],[[33,0,0,0,0,0,0]],[[True,0,0,0,0,0,0]]):
            try:dimensions(bad);ok=False
            except ValueError:ok=True
            rows.append(dict(kind="malformed_dimensions",input=bad,passed=ok))
    finally:db.close()
    report=dict(seed=172030,seconds=time.perf_counter()-start,records=rows,passed=sum(r["passed"] for r in rows),scope="synthetic integration only")
    Path("integration-benchmark.json").write_text(json.dumps(report))
    return all(r["passed"] for r in rows)
if __name__=="__main__":raise SystemExit(not run())
