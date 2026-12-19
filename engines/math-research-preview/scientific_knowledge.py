"""Independently authored bounded reference helpers; no private knowledge imported."""
from fractions import Fraction
from itertools import product

def screen(assumptions):
    if not isinstance(assumptions,dict) or not assumptions or any(type(v) is not bool for v in assumptions.values()):
        raise ValueError("explicit boolean assumptions required")
    failed=sorted(k for k,v in assumptions.items() if not v)
    return {"status":"ABSTAIN" if failed else "ASSUMPTIONS_DECLARED","failed":failed}

def rational(x):
    if type(x) not in (int,str) or len(str(x))>80:
        raise ValueError("bounded exact rational required")
    return Fraction(x)

def queue_reference(arrival,service):
    a,b=map(rational,(arrival,service))
    if not 0<=a<b:
        return {"status":"ABSTAIN"}
    return {"status":"reference","rho":str(a/b),"W":str(1/(b-a)),"L":str(a/(b-a))}

def dimensions(terms):
    if not terms or len(terms)>64 or any(len(t)!=7 or any(type(x) is not int or abs(x)>32 for x in t) for t in terms):
        raise ValueError("seven SI exponents required")
    return {"compatible":all(tuple(t)==tuple(terms[0]) for t in terms)}

def model_analysis(arrival,service):
    ref=queue_reference(arrival,service)
    return {"model":"stationary M/M/1","reference":ref,"assumptions":["Poisson arrivals","exponential service","single server","stationarity"],"boundary":"mean delay diverges as arrival approaches service from below"}

def theorem_search(coefficients,constant,domain):
    """Check a linear equality over a finite integer box, not a general proof."""
    if not 1<=len(coefficients)<=4 or not 1<=len(domain)<=10 or any(type(x) is not int or abs(x)>1000 for x in domain):
        raise ValueError("bounded domain")
    c=list(map(rational,coefficients)); b=rational(constant)
    count=0
    for xs in product(domain,repeat=len(c)):
        count+=1
        if sum(a*x for a,x in zip(c,xs))!=b:
            return {"status":"counterexample","witness":xs,"checked":count}
    return {"status":"finite_domain_verified","checked":count}

REFERENCES=(
    {"id":"queue","tags":["queue","stationarity"],"source":"standard M/M/1 birth-death balance identity","scope":"stationary M/M/1","status":"quarantined"},
    {"id":"dimension","tags":["units","dimension"],"source":"SI base dimension exponent algebra","scope":"addition compatibility only","status":"quarantined"},
    {"id":"finite","tags":["theorem","counterexample"],"source":"exhaustive finite Cartesian product enumeration","scope":"bounded linear equalities","status":"quarantined"},
)
def retrieve(tags):
    return [dict(r) for r in REFERENCES if set(tags)&set(r["tags"])]

def invalidated(records,changed):
    if len(records)>10000:
        raise ValueError("record budget")
    stale=set(changed)
    while True:
        new=stale|{k for k,v in records.items() if set(v)&stale}
        if new==stale:return sorted(new)
        stale=new

def strategy_summary(trials):
    """Descriptive only; no causal or generalization claim."""
    out={}
    for t in trials:
        if type(t["success"]) is not bool or not t.get("evidence_id"):
            raise ValueError("evidence reference required")
        row=out.setdefault(t["strategy"],{"trials":0,"successes":0})
        row["trials"]+=1;row["successes"]+=int(t["success"])
    return {"status":"quarantined_descriptive","strategies":out}
