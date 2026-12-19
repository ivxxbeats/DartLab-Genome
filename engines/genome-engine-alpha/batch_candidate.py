"""Batch candidate: amortize provenance hashing across a bounded trusted batch.
No persistent cache; detect source changes across the batch and fail closed.
Not a substitute for aggregate containment.
"""
import json,hashlib,importlib
from execution_registry import MAP,ROOT
def fingerprint():
    return {str(p.relative_to(ROOT.parent)):hashlib.sha256(p.read_bytes()).hexdigest() for d in (ROOT,ROOT.parent/"six-engine-preview",ROOT.parent/"math-research-preview") for p in sorted(d.glob("*.py"))}
def execute_batch(requests):
    if type(requests) is not list or not 1<=len(requests)<=32:raise ValueError("batch budget")
    if len(json.dumps(requests,allow_nan=False).encode())>2_000_000:raise ValueError("batch input budget")
    before=fingerprint();results=[]
    for name,args in requests:
        if name not in MAP or type(args) is not list:raise ValueError("unregistered request")
        module,fn=MAP[name]
        result=getattr(importlib.import_module(module),fn)(*args)
        results.append(dict(engine=name,status="quarantined",release_allowed=False,inputs=args,result=result,sources=dict(before)))
    if fingerprint()!=before:raise RuntimeError("source changed during batch")
    return results
