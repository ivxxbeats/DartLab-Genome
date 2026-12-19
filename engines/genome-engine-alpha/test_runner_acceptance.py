"""Exercise the actual registered runner, with independent small references."""
import json,math
from fractions import Fraction as F
from aggregate_runner import run
from test_infrastructure import fixtures
base="/sys/fs/cgroup"
rows=[]
for name,args in fixtures.items():
    r=run(name,args,base)
    assert r["status"]=="OK",(name,r)
    assert r["evidence"]["engine"]==name and not r["evidence"]["release_allowed"]
    rows.append(r)
by={r["evidence"]["engine"]:r["evidence"]["result"] for r in rows}
assert by["queue-mm1"]["mean_system_time"]==1
assert by["graph-connectivity"]["component_sizes"]==[2,1]
assert by["shared-stratified-effect"]["estimate"]==2
assert F(by["ai-regret-matching"]["gap_exact"])==0
assert max(abs(x-2) for x in by["network-push-sum"]["estimates"])<1e-6
for label,kw,expected in [
 ("cancel",{"cancel":lambda:True},"CANCELLED"),
 ("timeout",{"wall":.000001},"TIMEOUT"),
 ("cpu",{"cpu_seconds":.000001},"CPU_LIMIT"),
 ("memory",{"memory":1024*1024},"MEMORY_LIMIT")]:
    r=run("math-ramsey-triangle",[6],base,**kw)
    rows.append(dict(probe=label,result=r))
    assert r["status"]==expected,(label,r)
with open("alpha-runner-acceptance.json","w") as f:json.dump(rows,f,default=str)
