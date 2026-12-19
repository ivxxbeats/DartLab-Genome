import json,subprocess,sys,statistics
from pathlib import Path
from test_infrastructure import fixtures
from resource_candidate_worker import CANDIDATES
from resource_candidate_runner import measure
assert set(fixtures)==set(CANDIDATES)
rows=[]
for name,args in fixtures.items():
    for i in range(3):
        for mode in (("old","new") if i%2==0 else ("new","old")):
            rows.append(measure([name,args,mode,10]))
# Two independent launcher processes; each has its own bounded cgroup.
path=str(Path(__file__).with_name("resource_candidate_runner.py"))
ps=[subprocess.Popen([sys.executable,path],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) for _ in range(2)]
for p,mode in zip(ps,("old","new")):
    p.stdin.write(json.dumps(["graph-connectivity",fixtures["graph-connectivity"],mode,100]));p.stdin.close();p.stdin=None
concurrent=[]
for p in ps:
    out,_=p.communicate(timeout=30);assert p.returncode==0;concurrent.append(json.loads(out))
summary={name:{mode:{k:statistics.median(r[k] for r in rows if r["request"][:1]==[name] and r["request"][2]==mode) for k in ("wall_ns","cpu_usec","peak_memory_bytes")} for mode in ("old","new")} for name in fixtures}
with open("alpha-resource-comparison.json","w") as f:json.dump(dict(records=rows,concurrent=concurrent,summary=summary,scope="fixed smoke fixtures; startup included; separate concurrent cgroups, not a shared global cap; no scientific equivalence claim"),f)
