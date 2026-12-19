import tempfile,zipfile,sqlite3
from pathlib import Path
from final_corpus_ingest import ingest,digest,inventory
with tempfile.TemporaryDirectory() as d:
    z=Path(d)/"fixture.zip";db=Path(d)/"corpus.sqlite";raw=b"action,reward\n0,1\n1,\n"
    with zipfile.ZipFile(z,"w") as f:f.writestr("data/fixture.csv",raw)
    m=dict(path="data/fixture.csv",sha256=digest(raw),kind="synthetic_fixture",source="CI fixture",version="1",license="test only",license_url="local fixture",engines=["reward-misspecification","markov-decision-process"])
    assert len(inventory(z))==1
    for _ in range(2):
        r=ingest(z,[m],db);assert r["coverage"]["reward-misspecification"]==1 and r["assets"][0]["quality"]["blank_cells"]==1
    try:ingest(z,[dict(m,sha256="bad")],db)
    except ValueError:pass
    else:raise AssertionError("bad hash accepted")
    with sqlite3.connect(db) as c:assert c.execute("SELECT COUNT(*) FROM imported_assets WHERE status='quarantined'").fetchone()[0]==1
