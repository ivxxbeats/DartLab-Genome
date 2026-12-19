"""Experimental anchored event log. External trusted checkpoint is mandatory."""
import hashlib
import hmac
import json
from pathlib import Path

def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()

def digest(x):
    return hashlib.sha256(canonical(x)).hexdigest()

def append(events,kind,payload):
    if kind not in ("register","revoke","review"):
        raise ValueError("event kind")
    body=dict(seq=len(events)+1,previous=events[-1]["hash"] if events else "0"*64,kind=kind,payload=payload)
    return events+[dict(body,hash=digest(body))]

def checkpoint(events,key):
    if len(key)<32:
        raise ValueError("key length")
    body=dict(count=len(events),head=events[-1]["hash"] if events else "0"*64)
    return dict(body,mac=hmac.new(key,canonical(body),hashlib.sha256).hexdigest())

def verify(events,anchor,key):
    previous="0"*64
    for i,event in enumerate(events,1):
        body={k:v for k,v in event.items() if k!="hash"}
        if body["seq"]!=i or body["previous"]!=previous or digest(body)!=event["hash"]:
            raise ValueError("chain mismatch")
        previous=event["hash"]
    expected=checkpoint(events,key)
    if not hmac.compare_digest(canonical(expected),canonical(anchor)):
        raise ValueError("trusted checkpoint mismatch")
    return True

def review_mac(record_id,reviewer,decision,key):
    if len(key)<32 or decision not in ("approve","reject"):
        raise ValueError("review parameters")
    return hmac.new(key,canonical(dict(record_id=record_id,reviewer=reviewer,decision=decision)),hashlib.sha256).hexdigest()

def stale_records(records,root):
    root=Path(root).resolve()
    stale=set()
    for key,record in records.items():
        for rel,sha in record["sources"].items():
            p=(root/rel).resolve()
            if not p.is_relative_to(root) or not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=sha:
                stale.add(key)
    changed=True
    while changed:
        before=len(stale)
        stale.update(k for k,r in records.items() if any(p in stale or p not in records for p in r["parents"]))
        changed=len(stale)!=before
    return stale

def release_decision(*args,**kwargs):
    # No trusted production anchor, reviewer identity service or release integration yet.
    return {"allowed":False,"reason":"production_governance_not_configured"}
