import json
from cross_engine_runtime import run
tasks=[dict(id="a",engine="math-bezout",args=[12,18]),dict(id="b",engine="math-bezout",args=[12,18]),dict(id="c",engine="math-exact-determinant",args=[[[2,1],[1,2]]]),dict(id="d",engine="math-exact-determinant",args=[[[2,1],[1,2]]])]
a=run(tasks,False);b=run(tasks,True)
assert a["results"]==b["results"] and sum(t["cache_hit"] for t in b["trace"])==2
for bad in [tasks+[tasks[0]], [dict(id="x",engine="math-bezout",args=[{"$ref":"missing","field":"gcd"},2])], [dict(id="x",engine="unknown",args=[])]]:
    try:run(bad)
    except ValueError:pass
    else:raise AssertionError("invalid workflow accepted")
with open("alpha-cross-engine.json","w") as f:json.dump(dict(baseline=a,optimized=b),f)

# Preflight must deny before even the first registered call.
from unittest.mock import patch
for bad, credits in [(tasks, 1), (tasks + [dict(id="late", engine="unknown", args=[])], 32)]:
    with patch("cross_engine_runtime.execute") as execute:
        try:
            run(bad, credits=credits)
        except ValueError:
            pass
        else:
            raise AssertionError("preflight accepted invalid workflow")
        execute.assert_not_called()
with patch("cross_engine_runtime.execute") as execute:
    try:
        run(tasks, cancel=lambda: True)
    except InterruptedError:
        pass
    else:
        raise AssertionError("cancellation ignored")
    execute.assert_not_called()
dependent = [dict(id="a", engine="math-bezout", args=[12,18]),
             dict(id="b", engine="math-bezout", args=[{"$ref":"a","field":"gcd"},9])]
assert run(dependent)["results"]["b"]["result"]["gcd"] == 3
