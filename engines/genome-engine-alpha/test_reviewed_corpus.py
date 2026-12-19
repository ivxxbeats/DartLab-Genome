import tempfile
from reviewed_corpus import ReviewedCorpus
with tempfile.TemporaryDirectory() as d:
    c=ReviewedCorpus(d+"/test.db",b"x"*32)
    c.db.execute("CREATE TABLE imported_assets(id TEXT PRIMARY KEY,metadata TEXT,content BLOB,status TEXT)")
    c.db.execute("INSERT INTO imported_assets VALUES(?,?,?,?)",("fixture","{}",b"test only","quarantined"))
    assert not c.retrieve("graph-connectivity")
    c.approve("imported_assets","fixture","graph-connectivity","test license","test evidence","test only")
    assert len(c.retrieve("graph-connectivity"))==1
    assert not c.retrieve("math-bezout")
    c.db.execute("UPDATE imported_assets SET content=?",(b"changed",))
    assert not c.retrieve("graph-connectivity")
    c.db.execute("UPDATE imported_assets SET content=?",(b"test only",))
    c.revoke("fixture")
    assert not c.retrieve("graph-connectivity")
