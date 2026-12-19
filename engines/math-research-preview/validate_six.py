"""Scoped synthetic validation of unchanged public engines; no maturity promotion."""
import sys
import json
import time
import platform
from pathlib import Path
from evidence import record
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"six-engine-preview"))
from examples import cases

def reference(name, out):
    if name=="regret_matching":
        # Exact game value is 3/4; reported interval must contain it.
        return out["lower_value"] <= .75+1e-12 and out["upper_value"] >= .75-1e-12
    if name=="push_sum":
        return abs(out["initial_mean"]-3)<1e-12 and max(abs(x-3) for x in out["estimates"])<1e-6
    if name=="connectivity":
        return sorted(out["component_sizes"])==[1,2]
    if name=="queue_mm1":
        return abs(out["mean_system_time"]-.5)<1e-12 and abs(out["mean_wait_queue"]-.3)<1e-12
    if name=="causal":
        return abs(out["estimate"]-3)<1e-12
    # Ramsey output semantics require separate certificate audit.
    return None

def run():
    records=[]
    for name,(fn,args) in cases().items():
        start=time.perf_counter()
        out=fn(*args)
        repeat=fn(*args)
        elapsed=time.perf_counter()-start
        result=reference(name,out)
        checks={"determinism":{"status":"pass" if out==repeat else "fail","evidence":"two identical synthetic inputs; same process only"}}
        if result is not None:
            checks["theory"]={"status":"pass" if result else "fail","evidence":"one scoped analytical fixture; not full domain validation"}
        envelope=record(Path(sys.modules[fn.__module__].__file__),args,out,checks)
        records.append({"engine":name,"elapsed_seconds":elapsed,"evidence":envelope})
    return {"python":sys.version,"platform":platform.platform(),"records":records,"scope":"synthetic fixtures; no maturity award"}

if __name__=="__main__":
    report=run()
    print(json.dumps(report,indent=2,allow_nan=False))
    sys.exit(any(c["status"]=="fail" for r in report["records"] for c in r["evidence"]["record"]["checks"].values()))
