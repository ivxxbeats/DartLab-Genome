"""Replay original audit RNG, retaining certificates; not original historical outputs."""
import json,runpy
from fractions import Fraction
import math_expansion as E
original=E.interpolate
certificates=[]
def capture(xs,ys):
    c=original(xs,ys)
    for x,y in zip(xs,ys):
        v=Fraction(0)
        for j in range(len(c)-1,-1,-1):
            v=c[j]+(x-xs[j])*v if j<len(c)-1 else c[j]
        assert v==y
    certificates.append(dict(inputs=[xs,ys],coefficients=list(map(str,c))))
    return c
E.interpolate=capture
try:
    runpy.run_module("audit_math_expansion",run_name="__main__")
finally:
    E.interpolate=original
assert len(certificates)==200
with open("alpha-interpolation-replay.json","w") as f:
    json.dump(dict(seed=27101,status="replayed_not_original",records=certificates),f)
