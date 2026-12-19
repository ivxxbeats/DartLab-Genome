"""Local corpus integrity and explicit dataset compatibility proposals."""
import sqlite3,hashlib,csv,io
def audit(path):
    with sqlite3.connect("file:"+str(path)+"?mode=ro",uri=True) as db:
        if db.execute("PRAGMA integrity_check").fetchone()[0]!="ok":raise ValueError("database integrity")
        rows=[]
        for key,kind,p,h,raw,status in db.execute("SELECT id,kind,path,sha256,content,status FROM imported_assets"):
            if hashlib.sha256(raw).hexdigest()!=h:raise ValueError("asset hash")
            r=dict(id=key,kind=kind,sha256=h,status=status,proposed_engines=[])
            if "dataset" in kind and p.endswith(".csv"):
                reader=csv.reader(io.StringIO(raw.decode("utf-8-sig")));header=next(reader);n=0
                for row in reader:
                    if len(row)!=len(header):raise ValueError("ragged dataset")
                    n+=1
                r.update(rows=n,columns=header)
                if p.endswith("zachary_karate_club_edges.csv") and header==["source","target"]:r["proposed_engines"]=["graph-connectivity","network-degree-distribution","network-cut-structure"]
                if p.endswith("strikes.csv") and header==["duration","iprod"]:r["research_context"]="bargaining observations; no observed utility or causal identification"
            rows.append(r)
    return dict(assets=rows,release_allowed=False)
