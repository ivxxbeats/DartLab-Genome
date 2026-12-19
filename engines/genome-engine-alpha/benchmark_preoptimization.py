"""Pre-optimization baseline; fixed fixtures, not broad scientific validation."""
import json,time,statistics,platform,sys,hashlib
from execution_registry import execute
from aggregate_runner import run
from test_infrastructure import fixtures
def canonical(v):return json.dumps(v,sort_keys=True,default=str,allow_nan=False)
records=[]
for name,args in fixtures.items():
    reference=canonical(execute(name,args)["result"])
    for i in range(10):
        for mode in (("direct","contained") if i%2==0 else ("contained","direct")):
            resources=None
            start=time.perf_counter_ns()
            if mode=="direct":e=execute(name,args)
            else:
                r=run(name,args,"/sys/fs/cgroup")
                assert r["status"]=="OK",(name,r)
                e=r["evidence"];resources=r["resources"]
            ns=time.perf_counter_ns()-start
            match=canonical(e["result"])==reference
            records.append(dict(engine=name,iteration=i,mode=mode,ns=ns,resources=resources,match=match,inputs=args,result=e["result"],sources=e["sources"]))
summary=[]
for name in fixtures:
    for mode in ("direct","contained"):
        rs=[r for r in records if r["engine"]==name and r["mode"]==mode]
        times=sorted(r["ns"] for r in rs)
        summary.append(dict(engine=name,mode=mode,n=len(rs),median_ns=statistics.median(times),p95_ns=times[-1],max_ns=max(times),matches=sum(r["match"] for r in rs),peak_memory_bytes=max((r["resources"]["peak_memory_bytes"] for r in rs if r["resources"]),default=None),median_cpu_usec=statistics.median([r["resources"]["cpu_usec"] for r in rs]) if mode=="contained" else None))
with open("alpha-preoptimization.json","w") as f:json.dump(dict(environment=dict(python=sys.version,platform=platform.platform()),scope="fixed-fixture repeatability and wall-clock baseline; aggregate CPU and peak memory for contained runs; not independent correctness",records=records,summary=summary),f,default=str)
assert all(r["match"] for r in records)
