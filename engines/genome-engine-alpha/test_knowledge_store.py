import json,tempfile
from knowledge_store import Store,SPECS,ENGINES,verify
with tempfile.TemporaryDirectory() as d:
    s=Store(d+"/knowledge.sqlite");s.seed();s.seed()
    counts=dict(s.db.execute("SELECT kind,count(*) FROM records GROUP BY kind"))
    assert counts==SPECS
    statuses=dict(s.db.execute("SELECT status,count(*) FROM records GROUP BY status"))
    assert statuses=={"machine_checked":10000},statuses
    assert not s.retrieve("math-bezout","math")
    ids=[r[0] for r in s.db.execute("SELECT id FROM records WHERE kind='math' ORDER BY id LIMIT 2")]
    s.link(ids[1],ids[0])
    try:s.link(ids[0],ids[1]);raise AssertionError("cycle accepted")
    except ValueError:pass
    s.approve(ids[0],"CI synthetic test approval only");s.approve(ids[1],"CI synthetic test approval only")
    assert len(s.retrieve("math-bezout","math"))==2
    assert not s.retrieve("graph-connectivity","math")
    s.revoke(ids[0],"test revocation");assert not s.retrieve("math-bezout","math")
    # Held-out exact fixture checks; no claims of agent utility.
    checks=[]
    for i in range(10000,10100):
        a=i+2;b=2*i+3
        checks.append(verify("math",[a,b],1))
    assert all(checks)
    with open("alpha-knowledge-b3.json","w") as f:json.dump(dict(counts=counts,statuses=statuses,heldout_checks=len(checks),approved_production=0,scope="synthetic reference corpus; test-only approvals; agent retrieval utility unmeasured"),f)
