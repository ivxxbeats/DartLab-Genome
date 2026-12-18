"""Bounded exact greedy sequence experiments."""
from fractions import Fraction
from itertools import combinations
VERSION = "0.2.0-dev"

def greedy(limit, rule="sum_free"):
    if type(limit) is not int or not 1 <= limit <= 5000:
        raise ValueError("limit must be 1..5000")
    if rule not in ("sum_free", "three_ap_free"):
        raise ValueError("unknown rule")
    selected = []
    forbidden = set()
    for x in range(1, limit+1):
        if x in forbidden:
            continue
        for a in selected:
            y = a+x if rule == "sum_free" else 2*x-a
            if y <= limit:
                forbidden.add(y)
        if rule == "sum_free" and 2*x <= limit:
            forbidden.add(2*x)
        selected.append(x)
    return {"terms": selected, "limit": limit, "rule": rule, "density": str(Fraction(len(selected),limit)), "version": VERSION, "scope": "finite prefix only"}

def verify(terms, rule):
    if rule not in ("sum_free","three_ap_free") or len(terms)>5000:
        raise ValueError("invalid rule or budget")
    if any(type(x) is not int or not 1<=x<=5000 for x in terms) or terms != sorted(set(terms)):
        return False
    s = set(terms)
    if rule == "sum_free":
        return all(a+b not in s for a in terms for b in terms if a<=b)
    return all(2*b-a not in s for a,b in combinations(terms,2))

def analyze(terms, limit):
    if type(limit) is not int or not 1<=limit<=5000 or len(terms)>limit or any(type(x) is not int or not 1<=x<=limit for x in terms) or terms != sorted(set(terms)):
        raise ValueError("invalid prefix")
    s=set(terms)
    count=0
    checkpoints=[]
    for x in range(1,limit+1):
        count+=x in s
        if x==limit or x & (x-1)==0:
            checkpoints.append({"n":x,"count":count,"density":str(Fraction(count,x))})
    return {"checkpoints":checkpoints,"scope":"finite observations, no asymptotic claim","version":VERSION}
