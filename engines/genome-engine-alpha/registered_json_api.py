"""JSON request boundary for trusted local callers; no network listener."""
import json,sys,time
from shared_registered_runner import run_group
def handle(raw,delegated,cancel=lambda:False):
    if len(raw)>2000000:raise ValueError("request size")
    obj=json.loads(raw)
    if type(obj) is not dict or set(obj)!={"requests"}:raise ValueError("request schema")
    return run_group(obj["requests"],delegated,cancel=cancel)
if __name__=="__main__":
    if len(sys.argv)!=2:raise SystemExit("delegated cgroup path required")
    print(json.dumps(handle(sys.stdin.buffer.read(2000001),sys.argv[1])))
