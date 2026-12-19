"""Independent graph reference comparisons on acquired observations.
No license approval, theorem certification or publication of raw data."""
import sqlite3,json,gzip,io,hashlib,time,sys
import networkx as nx
from execution_registry import execute
def audit(path):
    db=sqlite3.connect(path);results=[]
    for key,meta,raw,status in db.execute("SELECT * FROM acquired_assets"):
        m=json.loads(meta)
        if m["source"]!="snap":continue
        assert status=="quarantined" and hashlib.sha256(raw).hexdigest()==m["sha256"]
        with gzip.GzipFile(fileobj=io.BytesIO(raw)) as f:b=f.read(64*1024**2+1)
        assert len(b)<=64*1024**2
        edges=[tuple(map(int,l.split())) for l in b.decode().splitlines() if l.strip() and not l.startswith("#")]
        g=nx.Graph();g.add_edges_from(edges)
        # Bounded induced subgraphs avoid exceeding registered engine limits.
        nodes=sorted(g.nodes())
        for size in (10,25,50):
            for offset in range(0,min(len(nodes),size*5),size):
                chosen=nodes[offset:offset+size];h=g.subgraph(chosen);ids={n:i for i,n in enumerate(chosen)}
                args=[dict(nodes=len(chosen),edges=[[ids[a],ids[b]] for a,b in h.edges() if a!=b])]
                t=time.perf_counter_ns();r=execute("graph-connectivity",args)["result"];elapsed=time.perf_counter_ns()-t
                expected=sorted(map(len,nx.connected_components(h)),reverse=True)
                actual=sorted(r["component_sizes"],reverse=True)
                results.append(dict(asset=key,nodes=len(chosen),edges=len(args[0]["edges"]),expected=expected,actual=actual,match=expected==actual,elapsed_ns=elapsed))
    db.close()
    return results
if __name__=="__main__":
    rows=audit(sys.argv[1])
    with open("alpha-observed-network-audit.json","w") as f:json.dump(dict(records=rows,scope="undirected induced subgraphs; not full graph or directed consensus validation"),f)
    assert rows and all(r["match"] for r in rows)
