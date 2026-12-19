"""Trusted experimental worker; no production registry mutation."""
import sys,json,importlib
from execution_registry import MAP
CANDIDATES={
"ai-regret-matching":("optimization_candidates_four","game"),
"network-push-sum":("optimization_candidates_four","consensus"),
"shared-stratified-effect":("optimization_candidates_four","estimate"),
"queue-mm1":("optimization_candidates_four","queue"),
"graph-connectivity":("optimization_candidates_four","graph"),
"math-ramsey-triangle":("optimization_candidates_three","ramsey_pruned"),
"rational-linear-algebra":("optimization_candidates_two","solve"),
"math-exact-determinant":("optimization_candidates_two","determinant"),
"math-bezout":("optimization_candidates_three","bezout"),
"math-polynomial-derivative":("optimization_candidates_three","derivative"),
"math-polynomial-gcd":("optimization_candidates_two","polynomial_gcd"),
"math-linear-congruence":("optimization_candidates_three","congruence"),
"math-integer-polynomial-roots":("optimization_candidates_three","integer_roots"),
"math-recurrence":("optimization_candidates_three","recurrence"),
"math-newton-interpolation":("optimization_candidates","interpolate"),
"math-horn-proof-search":("optimization_candidates_three","horn"),
"math-dpll":("optimization_candidates_two","dpll"),
"exact-assignment":("optimization_candidates_two","assignment"),
"math-random-graph-identities":("optimization_candidates_four","graph_identities"),
"pure-nash":("optimization_candidates_four","pure_nash"),
"game-shapley-core":("optimization_candidates","shapley_core")}
def execute(name,args,mode,repeats):
    if mode not in ("old","new") or name not in MAP or type(repeats) is not int or not 1<=repeats<=100:raise ValueError("request")
    if len(json.dumps(args,allow_nan=False).encode())>2000000:raise ValueError("input budget")
    mod,fn=(MAP if mode=="old" else CANDIDATES)[name]
    call=getattr(importlib.import_module(mod),fn)
    for _ in range(repeats):result=call(*args)
    return dict(engine=name,mode=mode,result=result,release_allowed=False)
if __name__=="__main__":print(json.dumps(execute(*json.load(sys.stdin)),default=str,allow_nan=False))
