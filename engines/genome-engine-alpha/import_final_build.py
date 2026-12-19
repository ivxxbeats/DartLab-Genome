"""Import actual final-build assets locally, never execute archive code or publish raw data."""
import ast,hashlib,json,sqlite3,zipfile,sys
from pathlib import PurePosixPath
ROOT="DartLabs-Genome/"
def sha(b):return hashlib.sha256(b).hexdigest()
def ingest(archive,database):
    db=sqlite3.connect(database)
    db.execute("CREATE TABLE IF NOT EXISTS imported_assets(id TEXT PRIMARY KEY,kind TEXT,path TEXT,sha256 TEXT,metadata TEXT,content BLOB,status TEXT)")
    counts={}
    with zipfile.ZipFile(archive) as z,db:
        names=z.namelist()
        if len(names)!=len(set(names)):raise ValueError("duplicate archive paths")
        def read(p):
            info=z.getinfo(p)
            if info.file_size>64*1024**2:raise ValueError("asset size")
            return z.read(info)
        def add(kind,path,raw,meta):
            h=sha(raw);key=sha(json.dumps([kind,path,h,meta],sort_keys=True).encode())
            db.execute("INSERT OR IGNORE INTO imported_assets VALUES(?,?,?,?,?,?,?)",(key,kind,path,h,json.dumps(meta,sort_keys=True),raw,"quarantined"))
            counts[kind]=counts.get(kind,0)+1
        for catalog in ("observations","ix","uci"):
            prefix=ROOT+"data/catalog/"
            manifest=prefix+catalog+"/manifest.json"
            m=json.loads(read(manifest));entries=m.values() if isinstance(m,dict) else m
            candidates={}
            for p in names:
                if p.startswith(prefix+catalog+"/") and p.endswith(".csv"):
                    raw=read(p);candidates[sha(raw)]=p
            for entry in entries:
                h=entry["sha256"]
                if h not in candidates:raise ValueError("missing or mismatched dataset "+str(entry.get("key",entry.get("id"))))
                p=candidates[h];add("dataset",p,read(p),dict(original_manifest=entry,manifest_path=manifest,license_review="pending",scientific_review="pending"))
        p=ROOT+"data/catalog/zachary_karate_club_edges.csv"
        add("network_dataset",p,read(p),dict(original_manifest=json.loads(read(ROOT+"data/catalog/zachary_karate_club_metadata.json")),license_review="pending"))
        p=ROOT+"kernel/knowledge_packs.py";raw=read(p);tree=ast.parse(raw)
        for node in tree.body:
            if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and node.targets[0].id in ("PACKS","EXTRA","RULES"):
                label=node.targets[0].id
            elif isinstance(node,ast.AugAssign) and isinstance(node.target,ast.Name) and node.target.id in ("PACKS","EXTRA","RULES") and isinstance(node.op,ast.Add):label=node.target.id
            else:continue
            try:items=ast.literal_eval(node.value)
            except (ValueError,TypeError):continue
            for i,item in enumerate(items):
                add("reasoning_rule" if label=="RULES" else "knowledge_pack",p+":"+str(node.lineno)+":"+str(i),json.dumps(item).encode(),dict(source_sha256=sha(raw),original_symbol=label,original_status="not inferred",license_review="pending"))
    db.close();return counts
if __name__=="__main__":
    print(json.dumps(ingest(sys.argv[1],sys.argv[2]),sort_keys=True))
