"""Independent arithmetic audit of archived benchmark records; no engine imports."""
import hashlib
import json
import math
import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def require(ok,message):
    if not ok:
        raise ValueError(message)

def audit(path):
    db=sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro",uri=True)
    try:
        require(db.execute("PRAGMA integrity_check").fetchone()==("ok",),"database integrity")
        events=db.execute("SELECT kind,payload FROM events ORDER BY seq").fetchall()
    finally:
        db.close()
    require(len(events)==2,"expected two fresh registration events")
    summary={}
    for kind,payload in events:
        require(kind=="add","unexpected event")
        event=json.loads(payload); env=event["envelope"]; b=env["record"]
        require(digest(b)==env["sha256"],"record digest")
        require(digest(b["inputs"])==b["input_sha256"] and digest(b["outputs"])==b["output_sha256"],"payload digest")
        require(b["status"]=="quarantined" and b["maturity"]=="experimental","release status")
        name=b["inputs"]["kind"]
        require(name not in summary,"duplicate benchmark")
        for rel,sha in b["inputs"]["sources"].items():
            p=(ROOT/rel).resolve()
            require(p.is_relative_to(ROOT) and hashlib.sha256(p.read_bytes()).hexdigest()==sha,"source drift")
        out=b["outputs"]
        if name=="causal":
            require(len(out["records"])==1200,"case count")
            for r in out["records"]:
                rows=r["rows"]; total=Fraction()
                for z in {x["z"] for x in rows}:
                    a=[x["y"] for x in rows if x["z"]==z and x["t"]==0]
                    c=[x["y"] for x in rows if x["z"]==z and x["t"]==1]
                    total+=(Fraction(sum(c),len(c))-Fraction(sum(a),len(a)))*(len(a)+len(c))
                truth=total/len(rows)
                require(truth==Fraction(r["truth"]) and float(truth)==r["result"]["estimate"]==r["result"]["ipw"],"causal reference mismatch")
                require(r["positivity_control"]["status"]==r["confounding_control"]["status"]=="ABSTAIN","negative control status")
            summary[name]={"reference_cases":1200,"archived_abstentions":2400}
        elif name=="uncertainty":
            require({(r["n"],r["level"]) for r in out["results"]}=={(n,l) for n in (10,30,100) for l in (.90,.95,.99)} and len(out["results"])==9,"cells")
            cells=[]
            for r in out["results"]:
                require(len(r["records"])==r["trials"]==2000,"trial count")
                hits=0
                for x in r["records"]:
                    hit=x["lower"]<=2<=x["upper"]
                    require(hit==x["covered"],"coverage flag")
                    hits+=hit
                rate=hits/2000
                tol=math.sqrt(math.log(1800)/4000)
                require(hits==r["covered"] and rate==r["rate"] and abs(rate-r["level"])<=tol,"coverage acceptance")
                cells.append(dict(n=r["n"],level=r["level"],rate=rate))
            summary[name]={"intervals":18000,"cells":cells}
        else:
            raise ValueError("unknown benchmark")
    require(set(summary)=={"causal","uncertainty"},"missing benchmark")
    return summary

if __name__=="__main__":
    print(json.dumps(audit(sys.argv[1]),indent=2))
