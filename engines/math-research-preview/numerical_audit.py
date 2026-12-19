"""Independent numerical diagnostics; never changes original engine outputs."""
from fractions import Fraction
import math

def exact_sum_audit(values):
    if not isinstance(values,(list,tuple)) or not 1<=len(values)<=4096:
        raise ValueError("expected 1..4096 values")
    if any(type(x) is not float or not math.isfinite(x) for x in values):
        raise ValueError("finite binary64 floats required")
    exact=sum((Fraction.from_float(x) for x in values),Fraction())
    naive=0.0
    for x in values:
        naive+=x
    def assess(x):
        if not math.isfinite(x):
            return {"value":None,"status":"nonfinite","absolute_error":None}
        error=abs(Fraction.from_float(x)-exact)
        return {"value":x,"status":"false_zero" if x==0 and exact else ("exact" if not error else "rounded"),"absolute_error":str(error)}
    try:
        compensated=assess(math.fsum(values))
    except (OverflowError,ValueError):
        compensated={"value":None,"status":"nonfinite","absolute_error":None}
    return {"exact_binary_input_sum":str(exact),"naive":assess(naive),"compensated":compensated,"scope":"exact sum of supplied binary64 inputs, not intended decimal values"}

def product_audit(a,b):
    if any(type(x) is not float or not math.isfinite(x) for x in (a,b)):
        raise ValueError("finite binary64 floats required")
    exact=Fraction.from_float(a)*Fraction.from_float(b)
    value=a*b
    return {"exact":str(exact),"value":value if math.isfinite(value) else None,"status":"overflow" if not math.isfinite(value) else "underflow_to_zero" if value==0 and exact else "exact" if Fraction.from_float(value)==exact else "rounded"}

def sample_warning(n, minimum):
    if any(type(x) is not int for x in (n,minimum)) or n<0 or minimum<1:
        raise ValueError("invalid sample counts")
    return {"n":n,"declared_minimum":minimum,"status":"insufficient" if n<minimum else "count_threshold_met","scope":"count alone does not establish power, independence or validity"}
