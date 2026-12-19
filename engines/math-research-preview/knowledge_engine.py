"""Scoped M/M/1 knowledge gate; original engine unchanged."""
import math
import sys
from pathlib import Path
from fractions import Fraction
from hashlib import sha256
from scientific_knowledge import screen,queue_reference,theorem_search,retrieve
from evidence import record
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"six-engine-preview"))
from queue_mm1 import queue
REQUIRED=("poisson_arrivals","exponential_service","single_server","stationarity")
def execute_queue(parameters,assumptions,registry,observation_id=None):
    if observation_id is not None and (type(observation_id) is not str or not 1<=len(observation_id)<=128):
        raise ValueError("invalid observation identifier")
    if set(assumptions)!=set(REQUIRED):
        raise ValueError("complete assumption declarations required")
    gate=screen(assumptions)
    sources={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in (Path(__file__).resolve(),ROOT/"six-engine-preview"/"queue_mm1.py",Path(__file__).with_name("scientific_knowledge.py"))}
    inputs=dict(parameters=parameters,assumptions=assumptions,sources=sources,observation_id=observation_id)
    checks={}
    if gate["status"]=="ABSTAIN":
        output=dict(status="ABSTAIN",reason="assumptions",failed=gate["failed"])
    else:
        actual=queue(parameters)
        a,b=(Fraction(float(parameters[k])) for k in ("arrival_rate","service_rate"))
        # Reference uses exact binary64 inputs, independent of engine arithmetic.
        if a>=b:
            ok=not actual["stable"] and actual["mean_system_time"] is None and actual["mean_wait_queue"] is None
            output=dict(status="ABSTAIN",reason="unstable",engine=actual)
        else:
            w=1/(b-a);rho=a/b
            ok=actual["stable"] and all(math.isclose(actual[k],float(v),rel_tol=1e-12,abs_tol=0) for k,v in (("utilization",rho),("mean_system_time",w),("mean_wait_queue",rho*w)))
            output=dict(status="quarantined" if ok else "REFERENCE_MISMATCH",engine=actual,reference=dict(W=str(w),rho=str(rho)),knowledge=retrieve(["queue"]))
        checks["theory"]=dict(status="pass" if ok else "fail",evidence="Exact binary64 rational M/M/1 identity comparison")
    envelope=record(__file__,inputs,output,checks)
    ident=registry.add(envelope)
    return dict(evidence_id=ident,output=output,release_allowed=False)

def challenge(coefficients,constant,domain,registry):
    result=theorem_search(coefficients,constant,domain)
    # JSON roundtrip preserves witness as list for registry replay.
    if "witness" in result:result["witness"]=list(result["witness"])
    env=record(__file__,dict(coefficients=coefficients,constant=constant,domain=domain),result)
    return dict(evidence_id=registry.add(env),result=result,release_allowed=False)
