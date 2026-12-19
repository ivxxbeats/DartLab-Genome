"""Scoped normal-mean interval calibration, independent of causal engine."""
import json
import math
import random
import statistics
import sys

# Prespecified known-variance Gaussian model; no claim for unknown variance.
def run(seed=172028, trials=2000):
    rng=random.Random(seed)
    results=[]
    for n in (10,30,100):
        for level,z in ((.90,1.6448536269514722),(.95,1.959963984540054),(.99,2.5758293035489004)):
            covered=0
            records=[]
            for _ in range(trials):
                values=[rng.gauss(2,3) for _ in range(n)]
                mean=statistics.mean(values)
                half=z*3/math.sqrt(n)
                hit=mean-half<=2<=mean+half
                covered+=hit
                records.append(dict(mean=mean,lower=mean-half,upper=mean+half,covered=hit))
            rate=covered/trials
            # Hoeffding bound, Bonferroni across nine prespecified cells.
            tolerance=math.sqrt(math.log(2*9/.01)/(2*trials))
            results.append(dict(n=n,level=level,covered=covered,trials=trials,rate=rate,
                                tolerance=tolerance,passed=abs(rate-level)<=tolerance,records=records))
    return dict(seed=seed,results=results,scope="known variance independent Gaussian observations; not causal confidence intervals",
                familywise_alpha=.01)

if __name__=="__main__":
    report=run()
    print(json.dumps(report,allow_nan=False))
    sys.exit(not all(r["passed"] for r in report["results"]))
