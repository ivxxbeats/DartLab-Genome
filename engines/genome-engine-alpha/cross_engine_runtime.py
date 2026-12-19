"""Trusted local composition candidate; not a security containment boundary."""
import json, hashlib, time
from execution_registry import execute

ALLOWED = {"math-bezout", "math-exact-determinant",
           "math-polynomial-derivative", "graph-connectivity"}

def validate(tasks):
    if type(tasks) is not list or not 1 <= len(tasks) <= 32:
        raise ValueError("task budget")
    if len(json.dumps(tasks, allow_nan=False).encode()) > 2_000_000:
        raise ValueError("input budget")
    seen = {}
    for task in tasks:
        if type(task) is not dict or set(task) != {"id", "engine", "args"}:
            raise ValueError("task schema")
        name, engine, args = task["id"], task["engine"], task["args"]
        if type(name) is not str or not name or name in seen:
            raise ValueError("invalid or duplicate id")
        if type(engine) is not str or engine not in ALLOWED or type(args) is not list:
            raise ValueError("unsupported contract")
        for a in args:
            if isinstance(a, dict) and "$ref" in a:
                if (set(a) != {"$ref", "field"} or type(a["$ref"]) is not str
                    or seen.get(a["$ref"]) != "math-bezout"
                    or engine != "math-bezout" or a["field"] != "gcd"):
                    raise ValueError("incompatible or missing dependency")
        seen[name] = engine

def run(tasks, cache=True, *, credits=32, cancel=lambda: False):
    # Validate the entire workflow before any engine invocation.
    validate(tasks)
    if type(credits) is not int or not 0 <= credits <= 32 or len(tasks) > credits:
        raise ValueError("workflow credit budget")
    results, memo, trace = {}, {}, []
    start = time.monotonic()
    for task in tasks:
        if cancel():
            raise InterruptedError("workflow cancelled")
        name, engine = task["id"], task["engine"]
        resolved = []
        for a in task["args"]:
            if isinstance(a, dict) and "$ref" in a:
                v = results[a["$ref"]]["result"]["gcd"]
                if type(v) is not int:
                    raise ValueError("noninteger gcd")
                resolved.append(v)
            else:
                resolved.append(a)
        key = json.dumps([engine, resolved], sort_keys=True, allow_nan=False)
        hit = cache and key in memo
        t = time.perf_counter_ns()
        if hit:
            r = json.loads(memo[key])
        else:
            r = json.loads(json.dumps(execute(engine, resolved), default=str, allow_nan=False))
            if cache:
                memo[key] = json.dumps(r)
        results[name] = r
        trace.append(dict(id=name, engine=engine, cache_hit=hit,
                          elapsed_ns=time.perf_counter_ns()-t,
                          input_sha256=hashlib.sha256(key.encode()).hexdigest()))
    return dict(results=results, trace=trace, wall_seconds=time.monotonic()-start,
                credits_used=len(tasks), release_allowed=False,
                scope="trusted local sequential candidate; no global containment")
