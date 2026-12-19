"""Independent full graph comparisons and bounded game certificates."""
import json,sqlite3,gzip,sys,time
from fractions import Fraction as F
import networkx as nx
from scipy.optimize import linprog
from execution_registry import execute
def audit(path):
    db=sqlite3.connect(path);rows=[]
    for key,meta,raw,status in db.execute("SELECT * FROM acquired_assets"):
        if json.loads(meta)["source"]!="snap":continue
        g=nx.DiGraph()
        for l in gzip.decompress(raw).decode().splitlines():
            if l.strip() and not l.startswith("#"):g.add_edge(*map(int,l.split()))
        nodes=sorted(g);ids={v:i for i,v in enumerate(nodes)}
        edges=[[ids[a],ids[b]] for a,b in g.edges()]
        if len(nodes)>10000 or len(edges)>100000:
            rows.append(dict(asset=key,status="blocked_engine_budget",nodes=len(nodes),edges=len(edges)));continue
        r=execute("graph-connectivity",[dict(nodes=len(nodes),edges=edges)])["result"]
        expected=sorted(map(len,nx.weakly_connected_components(g)),reverse=True)
        assert r["component_sizes"]==expected
        rows.append(dict(asset=key,status="matched",nodes=len(nodes),edges=len(edges),components=expected))
    db.close();return rows
def games():
    import random
    rng=random.Random(273099);rows=[]
    for i in range(120):
        n=2+i%4;m=2+(i//4)%4
        a=[[rng.randint(-20,20) for j in range(m)] for k in range(n)]
        ref=linprog([0]*n+[-1],A_ub=[[-a[k][j] for k in range(n)]+[1] for j in range(m)],b_ub=[0]*m,A_eq=[[1]*n+[0]],b_eq=[1],bounds=[(0,None)]*n+[(None,None)],method="highs")
        assert ref.success
        r=execute("ai-regret-matching",[a,512])["result"]
        p=list(map(F,r["row_policy_exact"]));q=list(map(F,r["column_policy_exact"]))
        lo=min(sum(p[k]*a[k][j] for k in range(n)) for j in range(m));hi=max(sum(q[j]*a[k][j] for j in range(m)) for k in range(n))
        assert sum(p)==sum(q)==1 and min(p+q)>=0 and hi-lo==F(r["gap_exact"]) and float(lo)-1e-7<=-ref.fun<=float(hi)+1e-7
        rows.append(dict(matrix=a,lower=str(lo),upper=str(hi),reference=-ref.fun,status=r["status"]))
    return rows
if __name__=="__main__":
    report=dict(networks=audit(sys.argv[1]),games=games(),scope="full undirected connectivity within existing budget; constructed zero-sum games, not OpenSpiel reproduction")
    with open("alpha-b3-reference.json","w") as f:json.dump(report,f)
