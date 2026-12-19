"""Local acquisition staging. No automatic publication or approval."""
import hashlib,json,sqlite3,urllib.request,urllib.parse
from pathlib import Path
SOURCES={
"world_bank":("api.worldbank.org","data.worldbank.org"),
"uci":("archive.ics.uci.edu",),
"openml":("www.openml.org","openml.org"),
"snap":("snap.stanford.edu",),
"mathlib":("raw.githubusercontent.com",),
"open_spiel":("raw.githubusercontent.com",),
"oeis":("oeis.org",),
"network_repository":("networkrepository.com",),
"suitesparse":("sparse.tamu.edu",),
}
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):raise ValueError("redirect requires separate review")
def validate(m):
    required={"source","url","license","license_url","attribution","classification","engine_ids","version","sha256"}
    if not required<=set(m):raise ValueError("missing provenance")
    u=urllib.parse.urlsplit(m["url"])
    if u.scheme!="https" or u.hostname not in SOURCES.get(m["source"],()) or u.username or u.password or u.port not in (None,443):raise ValueError("source URL")
    if m["source"]=="mathlib" and not u.path.startswith("/leanprover-community/mathlib4/"):raise ValueError("repository scope")
    if m["source"]=="open_spiel" and not u.path.startswith("/google-deepmind/open_spiel/"):raise ValueError("repository scope")
    if m["classification"] not in ("observational","formal","constructed_benchmark","experimental"):raise ValueError("classification")
    if not all(isinstance(m[k],str) and m[k].strip() for k in ("license","license_url","attribution","version")):raise ValueError("metadata")
    if len(m["sha256"])!=64 or any(c not in "0123456789abcdef" for c in m["sha256"]):raise ValueError("expected digest")
    registry=json.loads(Path(__file__).with_name("registry.json").read_text())
    allowed={x for g in registry["groups"].values() for x in g}
    if not isinstance(m["engine_ids"],list) or not m["engine_ids"] or not set(m["engine_ids"])<=allowed:raise ValueError("engine mapping")
def stage(db,m,raw):
    validate(m)
    if len(raw)>32*1024**2 or hashlib.sha256(raw).hexdigest()!=m["sha256"]:raise ValueError("asset integrity")
    db.execute("CREATE TABLE IF NOT EXISTS acquired_assets(id TEXT PRIMARY KEY,metadata TEXT,content BLOB,status TEXT)")
    meta=json.dumps(m,sort_keys=True);key=hashlib.sha256(meta.encode()).hexdigest()
    with db:db.execute("INSERT OR IGNORE INTO acquired_assets VALUES(?,?,?,?)",(key,meta,raw,"quarantined"))
    return key
def acquire(db,m):
    validate(m)
    opener=urllib.request.build_opener(NoRedirect())
    with opener.open(urllib.request.Request(m["url"],headers={"User-Agent":"GenomeAlpha/0.2"}),timeout=20) as r:raw=r.read(32*1024**2+1)
    return stage(db,m,raw)
def inventory(db):
    tables={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    return {t:dict(db.execute("SELECT status,count(*) FROM "+t+" GROUP BY status")) for t in ("imported_assets","acquired_assets","records") if t in tables}
