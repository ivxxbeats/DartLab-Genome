"""CI-only anchored benchmark integration; never authorizes release."""
import json
import secrets
import tempfile
from pathlib import Path
from anchored_registry import AnchoredRegistry
from governance import checkpoint
from benchmark_registry import ingest
from persistent_registry import PersistentRegistry
import benchmark_causal
import benchmark_uncertainty

def run(destination):
    destination=Path(destination)
    destination.mkdir(parents=True,exist_ok=False)
    key=secrets.token_bytes(32)
    anchor=checkpoint([],key)
    summary=[]
    with tempfile.TemporaryDirectory() as tmp:
        staging=PersistentRegistry(Path(tmp)/"staging.sqlite")
        db=AnchoredRegistry(destination/"anchored.sqlite",key)
        try:
            for kind,module in (("causal",benchmark_causal),("uncertainty",benchmark_uncertainty)):
                ident,env=ingest(staging,kind,module.run())
                anchor=db.register(anchor,env)
                summary.append(dict(kind=kind,id=ident,regression=env["record"]["checks"]["regression"]["status"]))
            db.close()
            db=AnchoredRegistry(destination/"anchored.sqlite",key)
            for item in summary:
                item["status"]=db.status(anchor,item["id"])
                if item["status"]!="quarantined":
                    raise ValueError("unexpected release status")
            (destination/"checkpoint.json").write_text(json.dumps(anchor))
            (destination/"summary.json").write_text(json.dumps(dict(records=summary,release_allowed=False,scope="ephemeral CI checkpoint; no production trust"),indent=2))
        finally:
            db.close()
            staging.close()
    if any(x["regression"]!="pass" for x in summary):
        raise ValueError("benchmark failed")

if __name__=="__main__":
    run("anchored-benchmark-evidence")
