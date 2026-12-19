"""Local explicit-manifest import; no archive code execution or raw data publication."""
import hashlib,json,sqlite3,zipfile,csv,io
from pathlib import PurePosixPath,Path
def digest(b):return hashlib.sha256(b).hexdigest()
def inventory(archive):
    with zipfile.ZipFile(archive) as z:
        entries=z.infolist()
        if len(entries)>20000 or len({x.filename for x in entries})!=len(entries):raise ValueError("archive inventory")
        return [dict(path=x.filename,bytes=x.file_size) for x in entries if not x.is_dir()]
def targets():
    root=Path(__file__).parent
    return {x for p in ("registry.json","complementary_50_plan.json") for g in json.loads((root/p).read_text())["groups"].values() for x in g}
def ingest(archive,manifest,database):
    if type(manifest)!=list or not 1<=len(manifest)<=1000:raise ValueError("manifest bounds")
    allowed=targets();total=0;report=[]
    inventory(archive)
    with zipfile.ZipFile(archive) as z,sqlite3.connect(database) as db:
        db.execute("CREATE TABLE IF NOT EXISTS imported_assets(id TEXT PRIMARY KEY,kind TEXT,path TEXT,sha256 TEXT,metadata TEXT,content BLOB,status TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS corpus_mapping(asset_id TEXT,engine TEXT,PRIMARY KEY(asset_id,engine))")
        for m in manifest:
            p=m["path"];parts=PurePosixPath(p)
            if parts.is_absolute() or ".." in parts.parts or "\\" in p:raise ValueError("path")
            if m["kind"] not in ("empirical","formal_benchmark","knowledge","synthetic_fixture"):raise ValueError("classification")
            if not all(isinstance(m[k],str) and m[k].strip() for k in ("source","version","license","license_url")):raise ValueError("provenance")
            engines=m["engines"]
            if type(engines)!=list or not engines or not set(engines)<=allowed:raise ValueError("engine mapping")
            info=z.getinfo(p);total+=info.file_size
            if info.is_dir() or info.file_size>64*1024**2 or total>512*1024**2:raise ValueError("byte budget")
            raw=z.read(info);h=digest(raw)
            if h!=m["sha256"]:raise ValueError("checksum")
            quality={}
            if p.lower().endswith(".csv"):
                reader=csv.reader(io.StringIO(raw.decode("utf-8-sig"),newline=""));header=next(reader)
                if not header or len(set(header))!=len(header) or any(not x.strip() for x in header):raise ValueError("header")
                rows=missing=0
                for row in reader:
                    if len(row)!=len(header):raise ValueError("ragged csv")
                    rows+=1;missing+=sum(not x.strip() for x in row)
                quality=dict(columns=header,rows=rows,blank_cells=missing)
            meta=json.dumps(dict(manifest=m,quality=quality,review="pending"),sort_keys=True)
            key=digest(json.dumps([p,h,meta]).encode())
            db.execute("INSERT OR IGNORE INTO imported_assets VALUES(?,?,?,?,?,?,?)",(key,m["kind"],p,h,meta,raw,"quarantined"))
            for e in engines:db.execute("INSERT OR IGNORE INTO corpus_mapping VALUES(?,?)",(key,e))
            report.append(dict(id=key,sha256=h,kind=m["kind"],engines=engines,quality=quality))
        coverage={e:db.execute("SELECT COUNT(DISTINCT a.sha256) FROM imported_assets a JOIN corpus_mapping m ON a.id=m.asset_id WHERE m.engine=?",(e,)).fetchone()[0] for e in sorted(allowed)}
    return dict(assets=report,coverage=coverage,unique_content=len({r["sha256"] for r in report}),production_approvals=0,release_allowed=False)
