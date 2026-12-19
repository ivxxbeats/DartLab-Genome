"""All registered engines: paired cold/warm tiers, conservative review only."""
import json,time,statistics,random,subprocess,sys,hashlib
from pathlib import Path
from test_infrastructure import fixtures
from resource_candidate_worker import execute
rng=random.Random(273083)
worker=Path(__file__).with_name("resource_candidate_worker.py")
rows=[]
for name,args in fixtures.items():
    for tier,repeats in enumerate((1,4,16),1):
        for trial in range(5):
            pair={}
            for mode in (("old","new") if trial%2==0 else ("new","old")):
                request=[name,args,mode,repeats]
                start=time.perf_counter_ns()
                r=json.loads(subprocess.check_output([sys.executable,str(worker)],input=json.dumps(request).encode(),timeout=60))
                cold=time.perf_counter_ns()-start
                start=time.perf_counter_ns();w=execute(*request);warm=time.perf_counter_ns()-start
                assert r["result"]==json.loads(json.dumps(w["result"],default=str))
                pair[mode]=dict(cold_ns=cold,warm_ns=warm,result=r["result"])
            rows.append(dict(engine=name,tier=tier,repeats=repeats,trial=trial,inputs=args,**pair))
summary=[]
for name in fixtures:
    for tier in (1,2,3):
        group=[r for r in rows if r["engine"]==name and r["tier"]==tier]
        equal=all(r["old"]["result"]==r["new"]["result"] for r in group)
        ratios=[r["old"]["warm_ns"]/r["new"]["warm_ns"] for r in group]
        summary.append(dict(engine=name,tier=tier,exact_output_agreement=equal,warm_speedup=statistics.median(ratios),cold_speedup=statistics.median(r["old"]["cold_ns"]/r["new"]["cold_ns"] for r in group),decision="review_only" if equal and min(ratios)>1.1 else "retain_original"))
sources={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in worker.parent.glob("*.py")}
with open("alpha-all-tier.json","w") as f:json.dump(dict(records=rows,summary=summary,sources=sources,scope="repetition tiers on fixed fixtures, not problem-size tiers; no automatic promotion"),f)
