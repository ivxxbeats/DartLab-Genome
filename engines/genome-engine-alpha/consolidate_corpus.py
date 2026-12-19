"""Local corpus consolidation; no public upload, no automatic approval."""
import sqlite3,hashlib,json,sys
def merge(destination,sources):
    db=sqlite3.connect(destination)
    counts={}
    schemas={"imported_assets":"id TEXT PRIMARY KEY,kind TEXT,path TEXT,sha256 TEXT,metadata TEXT,content BLOB,status TEXT","acquired_assets":"id TEXT PRIMARY KEY,metadata TEXT,content BLOB,status TEXT"}
    with db:
        for table,schema in schemas.items():db.execute("CREATE TABLE IF NOT EXISTS "+table+"("+schema+")")
        for path in sources:
            src=sqlite3.connect("file:"+path+"?mode=ro",uri=True)
            try:
                for table in schemas:
                    if not src.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(table,)).fetchone():continue
                    for row in src.execute("SELECT * FROM "+table):
                        meta=json.loads(row[-3]);raw=row[-2]
                        expected=row[3] if table=="imported_assets" else meta["sha256"]
                        if hashlib.sha256(raw).hexdigest()!=expected:raise ValueError("checksum mismatch")
                        row=(*row[:-1],"quarantined")
                        old=db.execute("SELECT * FROM "+table+" WHERE id=?",(row[0],)).fetchone()
                        if old and old!=row:raise ValueError("conflicting asset")
                        db.execute("INSERT OR IGNORE INTO "+table+" VALUES("+",".join("?" for _ in row)+")",row)
            finally:src.close()
        for table in schemas:counts[table]=db.execute("SELECT count(*) FROM "+table).fetchone()[0]
    db.close();return counts
if __name__=="__main__":print(json.dumps(merge(sys.argv[1],sys.argv[2:])))
