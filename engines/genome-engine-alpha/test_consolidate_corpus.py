import tempfile,sqlite3,hashlib,json
from consolidate_corpus import merge
with tempfile.TemporaryDirectory() as d:
    p=d+"/source.db";q=d+"/target.db"
    db=sqlite3.connect(p)
    db.execute("CREATE TABLE acquired_assets(id TEXT PRIMARY KEY,metadata TEXT,content BLOB,status TEXT)")
    raw=b"fixture"
    db.execute("INSERT INTO acquired_assets VALUES(?,?,?,?)",("x",json.dumps({"sha256":hashlib.sha256(raw).hexdigest()}),raw,"quarantined"))
    db.commit();db.close()
    assert merge(q,[p,p])["acquired_assets"]==1
    db=sqlite3.connect(q);assert db.execute("SELECT status FROM acquired_assets").fetchone()[0]=="quarantined";db.close()
