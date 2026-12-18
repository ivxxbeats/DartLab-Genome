"""Bounded synthetic regression sweep; no network access."""
import argparse
import hashlib
import json
import math
import os
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "engines" / "six-engine-preview"
sys.path.insert(0, str(ENGINE))
from examples import cases

def run():
    records = []
    def check(name, fn, args, predicate, reference):
        row = dict(engine=name, inputs=args, reference=reference)
        try:
            result = fn(*args)
            row.update(output=result, passed=bool(predicate(result)))
        except Exception as exc:
            row.update(passed=False, error=repr(exc))
        records.append(row)
    c = cases()
    fn = c["regret_matching"][0]
    for scale in (0.01, 1, 100):
        for steps in (100, 1000, 10000):
            check("regret_matching", fn, (dict(payoffs=[[3*scale,0],[0,scale]],steps=steps),),
                  lambda r: r["lower_value"] <= .75*scale+1e-10 and r["upper_value"] >= .75*scale-1e-10,
                  "Analytical game value 3*scale/4 lies within reported bounds; not a convergence threshold.")
    fn = c["push_sum"][0]
    for n in (3, 5, 8):
        check("push_sum", fn, (dict(initial=list(range(n)),edges=[[i,(i+1)%n] for i in range(n)],steps=1000),),
              lambda r: r["max_error"] < 1e-8, "Directed ring arithmetic mean.")
    fn = c["ramsey"][0]
    check("ramsey", fn, (dict(nodes=6),), lambda r: r["colourings_examined"] == 16384 and not r["formal_kernel_verified"], "Expected enumeration count and nonformal status; not independent proof.")
    fn = c["connectivity"][0]
    for n in (4, 8, 16):
        for k in range(n):
            check("connectivity", fn, (dict(nodes=n,edges=[[i,i+1] for i in range(n-1)],removed=[k]),),
                  lambda r: sorted(r["component_sizes"]) == sorted(x for x in (k,n-k-1) if x), "Path split at removed vertex.")
    fn = c["queue_mm1"][0]
    for rate in (0, 1, 2, 4, 4.9, 5, 6):
        check("queue_mm1", fn, (dict(arrival_rate=rate,service_rate=5),),
              lambda r: (r["stable"] and math.isclose(r["mean_system_time"],1/(5-rate),rel_tol=1e-10)) if rate<5 else (not r["stable"] and r["mean_system_time"] is None),
              "Stationary M/M/1 formula or instability.")
    fn, args = c["causal"]
    for effect in (-3, 0, 3):
        check("causal", fn, (args[0],[dict(t=0,y=1),dict(t=1,y=1+effect)]),
              lambda r: math.isclose(r["estimate"],effect,abs_tol=1e-10), "Synthetic unconfounded contrast; not empirical identification.")
    return dict(schema_version=1, evidence_type="synthetic_regression", knowledge_status="quarantined",
                revision=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
                python=sys.version, platform=platform.platform(), run_id=os.environ.get("GITHUB_RUN_ID"),
                source_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(ENGINE.glob("*.py"))},
                records=records, passed=all(r["passed"] for r in records))

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--output",required=True)
    args=p.parse_args()
    result=run()
    Path(args.output).write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print("Checks:",len(result["records"]),"passed:",sum(r["passed"] for r in result["records"]))
    sys.exit(0 if result["passed"] else 1)
