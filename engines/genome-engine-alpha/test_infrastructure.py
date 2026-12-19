import json
from execution_registry import MAP,execute
from aggregate_runner import run
from pathlib import Path
p=dict(treatment="t",outcome="y",estimand="ATE",selection="unselected",confounders=[],mediators=[],colliders=[],adjust=[],observed=["t","y"],edges=[["t","y"]])
p.update({k:True for k in ("consistency","exchangeability","measurement","temporal_order","no_interference","positivity")})
fixtures={
"ai-regret-matching":[[[1,-1],[-1,1]],10],
"network-push-sum":[[1,3],[[0,1],[1,0]]],
"shared-stratified-effect":[p,[{"t":0,"y":1},{"t":1,"y":3}]],
"queue-mm1":[{"arrival_rate":1,"service_rate":2}],
"graph-connectivity":[{"nodes":3,"edges":[[0,1]]}],
"math-ramsey-triangle":[5],
"rational-linear-algebra":[[[2]],[4]],
"math-exact-determinant":[[[2]]],
"math-bezout":[12,18],
"math-polynomial-derivative":[[1,2]],
"math-polynomial-gcd":[[0,1],[0,2]],
"math-linear-congruence":[2,4,6],
"math-integer-polynomial-roots":[[-1,0,1],10],
"math-recurrence":[[1,1],[1,1],5],
"math-newton-interpolation":[[0,1],[1,3]],
"math-horn-proof-search":[[0],[[[0],1]]],
"math-dpll":[1,[[1]]],
"exact-assignment":[[[1,2],[2,1]]],
"math-random-graph-identities":[3,"1/2"],
"pure-nash":[[[1]],[[1]]],
"game-shapley-core":[2,[0,1,1,3]]}
assert set(fixtures)==set(MAP)
registry=json.loads(Path(__file__).with_name("registry.json").read_text())
assert set(MAP)<=set(x for group in registry["groups"].values() for x in group)
rows=[execute(k,v) for k,v in fixtures.items()]
assert all(r["status"]=="quarantined" and not r["release_allowed"] for r in rows)
blocked=run("math-bezout",[12,18],"/nonexistent-alpha-delegation")
assert blocked["status"]=="BLOCKED"
with open("alpha-infrastructure.json","w") as f:json.dump(dict(records=rows,containment_unavailable=blocked,scope="smoke execution only; aggregate enforcement not tested"),f,default=str)
