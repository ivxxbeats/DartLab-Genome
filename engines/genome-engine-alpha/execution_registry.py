"""Explicit allowlist of existing candidates; no dynamic user imports."""
import sys,json,hashlib,importlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
for p in (ROOT.parent/"six-engine-preview",ROOT.parent/"math-research-preview"):
    sys.path.append(str(p))
MAP={
"ai-regret-matching":("alpha_solvers","game"),
"network-push-sum":("alpha_solvers","consensus"),
"shared-stratified-effect":("causal","estimate"),
"queue-mm1":("queue_mm1","queue"),
"graph-connectivity":("connectivity","graph"),
"math-ramsey-triangle":("engine_improvements","ramsey_pruned"),
"rational-linear-algebra":("exact_math_hardened","solve"),
"math-exact-determinant":("exact_math_hardened","determinant"),
"math-bezout":("exact_math_hardened","bezout"),
"math-polynomial-derivative":("exact_math_hardened","derivative"),
"math-polynomial-gcd":("exact_math_hardened","polynomial_gcd"),
"math-linear-congruence":("math_expansion","congruence"),
"math-integer-polynomial-roots":("optimized_expansion","integer_roots"),
"math-recurrence":("math_expansion","recurrence"),
"math-newton-interpolation":("math_expansion","interpolate"),
"math-horn-proof-search":("math_expansion","horn"),
"math-dpll":("math_expansion","dpll"),
"exact-assignment":("math_expansion","assignment"),
"math-random-graph-identities":("final_mathematics","graph_identities"),
"pure-nash":("final_mathematics","pure_nash"),
"game-shapley-core":("final_mathematics","shapley_core")}
# Complementary pilots remain unregistered until fixture, inventory and runtime coverage agree.
PILOT_MAP={"best-response-exploitability":("complementary_candidates","best_response"),"correlated-equilibrium":("complementary_candidates","correlated_check"),"markov-decision-process":("complementary_candidates","mdp_value"),"reward-misspecification":("complementary_candidates","reward_divergence")}
def execute(name,args):
    return _execute(MAP,name,args)
def execute_pilot(name,args):
    return _execute(PILOT_MAP,name,args)
def _execute(mapping,name,args):
    if name not in mapping or type(args) is not list:raise ValueError("unregistered request")
    raw=json.dumps(args,allow_nan=False)
    if len(raw.encode())>2_000_000:raise ValueError("input budget")
    module,fn=mapping[name];m=importlib.import_module(module)
    result=getattr(m,fn)(*args)
    sources={str(p.relative_to(ROOT.parent)):hashlib.sha256(p.read_bytes()).hexdigest() for d in (ROOT,ROOT.parent/"six-engine-preview",ROOT.parent/"math-research-preview") for p in sorted(d.glob("*.py"))}
    return dict(engine=name,status="quarantined",release_allowed=False,inputs=args,result=result,sources=sources)
if __name__=="__main__":
    print(json.dumps(execute(*json.load(sys.stdin)),default=str,allow_nan=False))
