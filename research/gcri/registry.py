"""Local persistent quarantine registry. No network or automatic promotion."""
import argparse
import hashlib
import json
import sqlite3
from pathlib import Path

def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False)

def digest(obj):
    return hashlib.sha256(canonical(obj).encode()).hexdigest()

def ingest(db, receipt):
    if receipt.get("schema_version")!=1 or receipt.get("knowledge_status")!="quarantined" or receipt.get("evidence_type") not in ("synthetic_regression","synthetic_reference_comparison"):
        raise ValueError("Only quarantined synthetic receipts supported")
    rows=receipt["records"]
    if not isinstance(rows,list) or not 1<=len(rows)<=2000:
        raise ValueError("Receipt record budget")
    if any(type(r.get("passed")) is not bool or not isinstance(r.get("engine"),str) or not isinstance(r.get("inputs"),list) or not isinstance(r.get("reference"),str) for r in rows):
        raise ValueError("Malformed record")
    if receipt.get("passed") is not all(r["passed"] for r in rows):
        raise ValueError("Inconsistent receipt status")
    if len(canonical(receipt).encode())>8_000_000:
        raise ValueError("Receipt size budget")
    db.executescript("""
    CREATE TABLE IF NOT EXISTS experiments(id TEXT PRIMARY KEY, definition TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS evidence(id TEXT PRIMARY KEY, experiment TEXT NOT NULL REFERENCES experiments(id), payload TEXT NOT NULL, passed INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, metadata TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS observations(run TEXT NOT NULL REFERENCES runs(id), ordinal INTEGER NOT NULL, evidence TEXT NOT NULL REFERENCES evidence(id), PRIMARY KEY(run,ordinal));
    """)
    metadata={k:v for k,v in receipt.items() if k!="records"}
    run_id=digest(receipt)
    with db:
        if db.execute("SELECT 1 FROM runs WHERE id=?",(run_id,)).fetchone():
            return run_id
        if db.execute("SELECT count(*) FROM runs").fetchone()[0]>=1000:
            raise ValueError("Registry run budget; archive before further ingestion")
        db.execute("INSERT INTO runs VALUES (?,?)",(run_id,canonical(metadata)))
        for i,row in enumerate(rows):
            definition={k:row[k] for k in ("engine","inputs","reference")}
            eid=digest(definition)
            payload=dict(record=row,source_sha256=receipt["source_sha256"],python=receipt["python"],platform=receipt["platform"],knowledge_status="quarantined")
            rid=digest(payload)
            db.execute("INSERT OR IGNORE INTO experiments VALUES (?,?)",(eid,canonical(definition)))
            db.execute("INSERT OR IGNORE INTO evidence VALUES (?,?,?,?)",(rid,eid,canonical(payload),int(row["passed"])))
            db.execute("INSERT INTO observations VALUES (?,?,?)",(run_id,i,rid))
    return run_id

def summary(db):
    counts={t:db.execute("SELECT count(*) FROM "+t).fetchone()[0] for t in ("experiments","evidence","runs","observations")}
    counts["failed_evidence"]=db.execute("SELECT count(*) FROM evidence WHERE passed=0").fetchone()[0]
    counts["knowledge_status"]="quarantined"
    counts["coverage_by_engine"]={k:n for k,n in db.execute("SELECT json_extract(definition,'$.engine'),count(*) FROM experiments GROUP BY 1")}
    return counts

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--db",required=True)
    p.add_argument("--receipt",required=True)
    p.add_argument("--report",required=True)
    a=p.parse_args()
    path=Path(a.receipt)
    if path.stat().st_size>8_000_000:raise ValueError("Receipt size budget")
    with sqlite3.connect(a.db) as db:
        db.execute("PRAGMA foreign_keys=ON")
        ingest(db,json.loads(path.read_text(encoding="utf-8")))
        Path(a.report).write_text(json.dumps(summary(db),indent=2)+"\n",encoding="utf-8")
if __name__=="__main__":main()
