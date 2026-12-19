import json,random,time
from engine_gates import execute
from persistent_registry import PersistentRegistry
from examples import cases
def run():
    rng=random.Random(172031);rows=[];start=time.perf_counter()
    db=PersistentRegistry("all-gates.sqlite")
    def check(name,d,expected):
        r=execute(name,d,db,str(len(rows)))
        rows.append(dict(engine=name,inputs=d,expected=expected,actual=r,passed=r["output"]["status"]==expected and not r["release_allowed"]))
    try:
        p=cases()["causal"][1][0]
        for i in range(50):
            a=rng.randint(1,100)
            check("regret_matching",dict(payoffs=[[a,-a],[-a,a]],steps=20),"quarantined")
            check("push_sum",dict(initial=[a,0,-a],edges=[[0,1],[1,2],[2,0]] if i%2 else [],steps=100),"quarantined" if i%2 else "ABSTAIN")
            check("connectivity",dict(nodes=12,edges=[[j,k] for j in range(12) for k in range(j+1,12) if rng.random()<.2],removed=[i%12]),"quarantined")
            check("ramsey",dict(nodes=3+i%4),"quarantined")
            check("causal",dict(protocol=dict(p,exchangeability=bool(i%2)),rows=[dict(t=0,y=a),dict(t=1,y=a+3)]),"quarantined" if i%2 else "ABSTAIN")
        check("causal",dict(protocol=p,rows=[dict(t=0,y=1)]),"ABSTAIN")
    finally:db.close()
    with open("all-gates.json","w") as f:json.dump(dict(seed=172031,seconds=time.perf_counter()-start,records=rows),f)
    return all(r["passed"] for r in rows)
if __name__=="__main__":raise SystemExit(not run())
