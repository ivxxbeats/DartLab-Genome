"""Local reviewed-asset retrieval. Trusted operator only; no public endpoint."""
import sqlite3,json,hashlib,hmac
from pathlib import Path
def registry():
    return {x for g in json.loads(Path(__file__).with_name("registry.json").read_text())["groups"].values() for x in g}
class ReviewedCorpus:
    def __init__(self,path,operator_key):
        if not isinstance(operator_key,bytes) or len(operator_key)<32:raise ValueError("operator key required")
        self.key=operator_key;self.db=sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS asset_reviews(asset_id TEXT,engine TEXT,body TEXT,signature TEXT,PRIMARY KEY(asset_id,engine))")
    def asset(self,table,key):
        if table not in ("imported_assets","acquired_assets"):raise ValueError("asset table")
        row=self.db.execute("SELECT metadata,content,status FROM "+table+" WHERE id=?",(key,)).fetchone()
        if not row:raise ValueError("missing asset")
        return row
    def sign(self,body):return hmac.new(self.key,body.encode(),hashlib.sha256).hexdigest()
    def approve(self,table,key,engine,license_evidence,scientific_evidence,scope):
        if engine not in registry() or not all(isinstance(v,str) and v.strip() for v in (license_evidence,scientific_evidence,scope)):raise ValueError("review evidence required")
        meta,raw,status=self.asset(table,key)
        if status!="quarantined":raise ValueError("unexpected source state")
        body=json.dumps(dict(table=table,id=key,engine=engine,sha256=hashlib.sha256(raw).hexdigest(),metadata_sha256=hashlib.sha256(meta.encode()).hexdigest(),license_evidence=license_evidence,scientific_evidence=scientific_evidence,scope=scope),sort_keys=True)
        with self.db:self.db.execute("INSERT OR REPLACE INTO asset_reviews VALUES(?,?,?,?)",(key,engine,body,self.sign(body)))
    def revoke(self,key):
        with self.db:self.db.execute("DELETE FROM asset_reviews WHERE asset_id=?",(key,))
    def retrieve(self,engine,limit=8):
        if engine not in registry() or type(limit) is not int or not 1<=limit<=32:raise ValueError("retrieval scope")
        out=[]
        for body,sig in self.db.execute("SELECT body,signature FROM asset_reviews WHERE engine=? ORDER BY asset_id LIMIT ?",(engine,limit)):
            if not hmac.compare_digest(sig,self.sign(body)):continue
            p=json.loads(body)
            if p["engine"]!=engine:continue
            meta,raw,status=self.asset(p["table"],p["id"])
            if status!="quarantined" or hashlib.sha256(raw).hexdigest()!=p["sha256"] or hashlib.sha256(meta.encode()).hexdigest()!=p["metadata_sha256"]:continue
            out.append(dict(review=p,metadata=json.loads(meta),content=raw))
        return out
