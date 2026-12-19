"""Trusted local typed composition prototype. Not a containment boundary."""
import json,hashlib,time
from execution_registry import execute
# Explicit output adapters only; no arbitrary expressions or dynamic imports.
def run(tasks,cache=True):
    if type(tasks) is not list or not 1<=len(tasks)<=32:raise ValueError("task budget")
    if len(json.dumps(tasks,allow_nan=False).encode())>2000000:raise ValueError("input budget")
    results={};memo={};trace=[];start=time.monotonic()
    for task in tasks:
        name=task["id"];engine=task["engine"];args=task["args"]
        if type(name) is not str or name in results:raise ValueError("duplicate id")
        if engine not in ("math-bezout","math-exact-determinant","math-polynomial-derivative","graph-connectivity"):raise ValueError("unsupported contract")
        if type(args) is not list:raise ValueError("args")
        resolved=[]
        for a in args:
            if isinstance(a,dict) and "$ref" in a:
                if set(a)!={"$ref","field"} or a["$ref"] not in results:raise ValueError("forward or missing dependency")
                prior=results[a["$ref"]]
                if prior["engine"]!="math-bezout" or engine!="math-bezout" or a["field"]!="gcd":raise ValueError("incompatible contract")
                v=prior["result"]["gcd"]
                if type(v) is not int:raise ValueError("noninteger gcd")
                resolved.append(v)
            else:resolved.append(a)
        key=json.dumps([engine,resolved],sort_keys=True,allow_nan=False)
        hit=cache and key in memo
        t=time.perf_counter_ns()
        if hit:r=json.loads(memo[key])
        else:
            r=json.loads(json.dumps(execute(engine,resolved),default=str,allow_nan=False))
            if cache:memo[key]=json.dumps(r)
        results[name]=r
        trace.append(dict(id=name,engine=engine,cache_hit=hit,elapsed_ns=time.perf_counter_ns()-t,input_sha256=hashlib.sha256(key.encode()).hexdigest()))
    return dict(results=results,trace=trace,wall_seconds=time.monotonic()-start,release_allowed=False,scope="trusted local sequential prototype; no global containment")
