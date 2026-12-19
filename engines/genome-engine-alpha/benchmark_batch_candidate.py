import json,time,statistics,sys,platform
from execution_registry import execute
from batch_candidate import execute_batch
from test_infrastructure import fixtures
def canonical(v):return json.dumps(v,sort_keys=True,default=str,allow_nan=False)
requests=[[name,args] for name,args in fixtures.items()]
assert len(requests)==21
records=[]
for i in range(20):
    results={}
    for mode in (("baseline","candidate") if i%2==0 else ("candidate","baseline")):
        start=time.perf_counter_ns()
        output=[execute(*r) for r in requests] if mode=="baseline" else execute_batch(requests)
        results[mode]=dict(ns=time.perf_counter_ns()-start,output=output)
    match=canonical(results["baseline"]["output"])==canonical(results["candidate"]["output"])
    records.append(dict(iteration=i,match=match,**results))
for bad in ([],requests*2,[["unknown",[]]],[["queue-mm1",{}]]):
    try:execute_batch(bad)
    except ValueError:continue
    raise AssertionError("invalid batch accepted")
report=dict(scope="trusted in-process batch only; no containment or individual engine speedup claim",environment=dict(python=sys.version,platform=platform.platform()),records=records,median_ns={m:statistics.median(r[m]["ns"] for r in records) for m in ("baseline","candidate")})
with open("alpha-batch-comparison.json","w") as f:json.dump(report,f,default=str)
assert all(r["match"] for r in records)
