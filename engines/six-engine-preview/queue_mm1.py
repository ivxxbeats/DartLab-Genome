# Private preview extraction from cercl_domain_engines.py; redistribution review pending.
import math

def num(d,k,lo=0,hi=1e9):
    if type(d) is not dict or type(d.get(k)) not in (int,float) or abs(d[k])>hi: raise ValueError(f'Invalid {k}')
    x=float(d[k]);
    if not math.isfinite(x) or not lo<=x<=hi: raise ValueError(f'{k} outside [{lo}, {hi}]')
    return x

def queue(d):
    a=num(d,'arrival_rate'); m=num(d,'service_rate',1e-9); rho=a/m
    return {'utilization':rho,'stable':rho<1,'mean_wait_queue':rho/(m-a) if rho<1 else None,'mean_system_time':1/(m-a) if rho<1 else None,'model':'stationary M/M/1'}
