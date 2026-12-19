"""Local benchmark admission. Never authorizes scientific release."""
import hashlib
from pathlib import Path
from evidence import record, digest, verify_record
from persistent_registry import PersistentRegistry

ROOT=Path(__file__).resolve().parent
def ingest(registry, kind, report):
    if kind=="causal":
        import benchmark_causal as benchmark
        expected=benchmark.run()
        rows=expected["records"]
        passed=len(rows)==1200 and all(r["pass_truth"] and r["pass_positivity"] and r["pass_confounding"] for r in rows)
        sources=[ROOT/"benchmark_causal.py",ROOT.parent/"six-engine-preview"/"causal.py"]
    elif kind=="uncertainty":
        import benchmark_uncertainty as benchmark
        expected=benchmark.run()
        rows=expected["results"]
        passed=len(rows)==9 and all(r["trials"]==2000 and r["passed"] for r in rows)
        sources=[ROOT/"benchmark_uncertainty.py"]
    else:
        raise ValueError("unknown benchmark")
    if digest(report)!=digest(expected):
        raise ValueError("report differs from local replay")
    fingerprints={str(p.relative_to(ROOT.parent)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    envelope=record(sources[0],{"kind":kind,"seed":expected["seed"],"sources":fingerprints},report,
                    {"regression":{"status":"pass" if passed else "fail","evidence":"Local deterministic benchmark acceptance; not independent validation"}})
    key=registry.add(envelope)
    return key,envelope

def release_blockers(registry,envelope):
    if not verify_record(envelope):
        return ["invalid_digest"]
    if registry.status(envelope["sha256"])=="revoked":
        return ["revoked"]
    body=envelope["record"]
    blockers=[]
    for name,sha in body["inputs"]["sources"].items():
        p=(ROOT.parent/name).resolve()
        if not p.is_relative_to(ROOT.parent) or not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=sha:
            blockers.append("stale_source:"+name)
    from evidence import LAYERS
    blockers.extend(layer for layer in LAYERS if body["checks"].get(layer,{}).get("status")!="pass")
    return blockers+["authenticated_review_not_implemented","release_disabled"]
