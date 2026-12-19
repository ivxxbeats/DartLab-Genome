"""Run, replay and register local benchmark reports."""
import json
from pathlib import Path
from benchmark_registry import ingest,release_blockers
from persistent_registry import PersistentRegistry
import benchmark_causal
import benchmark_uncertainty

def main():
    db=PersistentRegistry("benchmark-evidence.sqlite")
    summary=[]
    try:
        for kind,module in (("causal",benchmark_causal),("uncertainty",benchmark_uncertainty)):
            key,envelope=ingest(db,kind,module.run())
            summary.append(dict(kind=kind,key=key,status=db.status(key),blockers=release_blockers(db,envelope)))
    finally:
        db.close()
    Path("benchmark-registry-summary.json").write_text(json.dumps(summary,indent=2))
    if any("regression" in r["blockers"] for r in summary):
        raise SystemExit(1)

if __name__=="__main__":
    main()
