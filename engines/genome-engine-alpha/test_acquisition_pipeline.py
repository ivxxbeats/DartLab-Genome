import sqlite3,hashlib
from acquisition_pipeline import stage,inventory
raw=b"test fixture only"
m=dict(source="uci",url="https://archive.ics.uci.edu/test",license="UNKNOWN",license_url="https://archive.ics.uci.edu/",attribution="test only",classification="constructed_benchmark",engine_ids=["graph-connectivity"],version="test",sha256=hashlib.sha256(raw).hexdigest())
db=sqlite3.connect(":memory:")
assert stage(db,m,raw)==stage(db,m,raw)
assert inventory(db)=={"acquired_assets":{"quarantined":1}}
for change in (dict(url="http://archive.ics.uci.edu/test"),dict(url="https://example.org/test"),dict(sha256="0"*64),dict(engine_ids=["unknown"])):
    try:stage(db,m|change,raw);raise AssertionError("invalid accepted")
    except ValueError:pass
