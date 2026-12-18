"""Local evidence records; no automatic scientific acceptance."""
import hashlib
import json
from pathlib import Path

LAYERS = ("determinism","parameter_influence","implementation_audit","theory","numerics","independent_reference","statistics","empirical","adversarial","performance","regression","licensing","human_review")

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()

def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()

def record(engine_path, inputs, outputs, checks=None):
    checks = {} if checks is None else checks
    if set(checks)-set(LAYERS):
        raise ValueError("unknown validation layer")
    layers = {name:{"status":"not_run"} for name in LAYERS}
    for name, result in checks.items():
        if result.get("status") not in ("pass","fail","blocked","not_applicable","not_run") or not isinstance(result.get("evidence"),str) or not result["evidence"].strip():
            raise ValueError("check requires status and evidence")
        layers[name]=result.copy()
    body={"schema":1,"engine":Path(engine_path).name,"source_sha256":hashlib.sha256(Path(engine_path).read_bytes()).hexdigest(),"input_sha256":digest(inputs),"output_sha256":digest(outputs),"inputs":inputs,"outputs":outputs,"checks":layers,"classification":"computational_observation","status":"quarantined","maturity":"experimental"}
    return {"record":body,"sha256":digest(body)}

def verify_record(envelope):
    return digest(envelope["record"])==envelope["sha256"]
