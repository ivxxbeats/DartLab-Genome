import json,time
from shared_registered_runner import run_group
from registered_json_api import handle
root="/sys/fs/cgroup"
r=handle(json.dumps({"requests":[["math-bezout",[12,18]]]}).encode(),root)
assert r["status"]=="OK"
calls=0
def cancel():
    global calls
    calls+=1
    return calls>4
r=run_group([["math-ramsey-triangle",[6]]]*4,root,cancel=cancel)
assert r["status"]=="CANCELLED" and calls>4 and "resources" in r
with open("alpha-api-cancellation.json","w") as f:json.dump(r,f)
