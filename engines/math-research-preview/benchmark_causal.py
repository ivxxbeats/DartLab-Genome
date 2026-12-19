"""Deterministic heterogeneous-effect causal fixtures; synthetic only."""
import random
import sys
import json
from fractions import Fraction
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"six-engine-preview"))
from causal import estimate

def run(seed=172027,count=1200):
    rng=random.Random(seed)
    p=dict(treatment="t",outcome="y",estimand="ATE",selection="unselected",
           confounders=["z"],mediators=[],colliders=[],adjust=["z"],
           observed=["t","y","z"],edges=[["z","t"],["z","y"],["t","y"]])
    p.update(dict.fromkeys(["consistency","exchangeability","measurement","temporal_order","no_interference","positivity"],True))
    records=[]
    for i in range(count):
        rows=[];truth=Fraction()
        for z in range(3):
            a,b=rng.randint(1,8),rng.randint(1,8)
            baseline=rng.randint(-100,100);effect=rng.randint(-20,20)
            truth+=(a+b)*effect
            rows.extend(dict(t=t,y=baseline+t*effect,z=z) for t,n in [(0,a),(1,b)] for _ in range(n))
        truth/=len(rows)
        result=estimate(p,rows)
        ok=result.get("estimate")==float(truth) and result.get("ipw")==float(truth)
        missing=[r for r in rows if not (r["z"]==0 and r["t"]==1)]
        negative=estimate(p,missing)
        unadjusted=estimate(dict(p,adjust=[]),rows)
        records.append(dict(index=i,rows=rows,truth=str(truth),result=result,pass_truth=ok,
                            positivity_control=negative,pass_positivity=negative["status"]=="ABSTAIN",
                            confounding_control=unadjusted,pass_confounding=unadjusted["status"]=="ABSTAIN"))
    return dict(seed=seed,protocol=p,records=records,scope="deterministic stratum-specific effects; no sampling uncertainty or empirical validity")

if __name__=="__main__":
    report=run()
    print(json.dumps(report,allow_nan=False))
    sys.exit(not all(r["pass_truth"] and r["pass_positivity"] and r["pass_confounding"] for r in report["records"]))
