import json
from shared_registered_runner import run_group
from test_infrastructure import fixtures
from execution_registry import execute
root="/sys/fs/cgroup";rows=[]
items=list(fixtures.items())
for i in range(0,len(items),3):
    requests=[[k,v] for k,v in items[i:i+3]]
    r=run_group(requests,root);assert r["status"]=="OK",r
    assert r["evidence"]==[json.loads(json.dumps(execute(*x),default=str)) for x in requests]
    rows.append(r)
req=[["math-ramsey-triangle",[6]]]*4
for expected,kwargs in [("CANCELLED",dict(cancel=lambda:True)),("TIMEOUT",dict(wall=.000001)),("CPU_LIMIT",dict(cpu_seconds=.000001)),("MEMORY_LIMIT",dict(memory=1024**2))]:
    r=run_group(req,root,**kwargs);assert r["status"]==expected,r;rows.append(r)
with open("alpha-registered-group.json","w") as f:json.dump(dict(records=rows,scope="registered shared runner; immediate cancellation and bounded resource tests; not external API integration"),f)
