"""Controlled evidence-context experiment; not an agent reasoning benchmark."""
import tempfile,json,time,math
from reviewed_corpus import ReviewedCorpus
from knowledge_execution import execute_with_knowledge
with tempfile.TemporaryDirectory() as d:
    c=ReviewedCorpus(d+"/test.db",b"t"*32)
    c.db.execute("CREATE TABLE imported_assets(id TEXT PRIMARY KEY,metadata TEXT,content BLOB,status TEXT)")
    records=[]
    for condition in ("none","relevant","irrelevant","conflicting"):
        c.db.execute("DELETE FROM asset_reviews")
        c.db.execute("DELETE FROM imported_assets")
        c.db.execute("INSERT INTO imported_assets VALUES(?,?,?,?)",("fixture","{}",b"gcd reference" if condition!="conflicting" else b"incorrect gcd claim","quarantined"))
        if condition in ("relevant","irrelevant"):
            c.approve("imported_assets","fixture","math-bezout" if condition=="relevant" else "graph-connectivity","test-only license","test-only evidence","fixture")
        for i in range(1,101):
            start=time.perf_counter_ns()
            r=execute_with_knowledge(c,"math-bezout",[i+1,2*i+3])
            elapsed=time.perf_counter_ns()-start
            refs=len(r["knowledge"]["references"])
            assert refs==int(condition=="relevant")
            records.append(dict(condition=condition,inputs=r["inputs"],result=r["result"],references=refs,elapsed_ns=elapsed))
    baseline={tuple(r["inputs"]):r["result"] for r in records if r["condition"]=="none"}
    assert all(r["result"]==baseline[tuple(r["inputs"])] for r in records)
    with open("alpha-knowledge-context.json","w") as f:json.dump(dict(records=records,scope="test-only review; output invariance and isolation, not scientific utility",production_approvals=0),f,default=str)
