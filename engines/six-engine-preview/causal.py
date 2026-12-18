# Private preview extraction from kernel/causal_xiv.py; redistribution review pending.
from graphlib import TopologicalSorter,CycleError
from fractions import Fraction
from collections import defaultdict
from itertools import combinations
import math

def validate_protocol(p):
    if type(p) is not dict: raise ValueError('Protocol must be a mapping')
    def name(x): return type(x) is str and 0 < len(x) <= 128
    for k in ('treatment','outcome','estimand','selection'):
        if not name(p.get(k)): raise ValueError('Invalid protocol field: '+k)
    for k in ('confounders','mediators','colliders','adjust','observed'):
        v=p.get(k)
        if type(v) is not list or len(v)>128 or not all(map(name,v)) or len(set(v))!=len(v):
            raise ValueError('Invalid node list: '+k)
    e=p.get('edges')
    if type(e) is not list or len(e)>128 or any(type(x) is not list or len(x)!=2 or not all(map(name,x)) for x in e):
        raise ValueError('Invalid edge list')
    if len(set(map(tuple,e)))!=len(e): raise ValueError('Duplicate edges')

def identify(p):
    validate_protocol(p)
    def no(reason):return dict(status='ABSTAIN',reason=reason)
    t,y=p['treatment'],p['outcome']
    if t==y or p['estimand']!='ATE':return no('unsupported contrast')
    if p['selection']!='unselected':return no('selection mechanism unresolved')
    if not all(p.get(k) is True for k in ('consistency','exchangeability','measurement','temporal_order','no_interference','positivity')):
        return no('unsupported assumptions')
    if not all(k in p for k in ('confounders','mediators','colliders','adjust','observed','edges')):
        return no('incomplete causal description')
    z=set(p['adjust'])
    if not {t,y,*z}<=set(p['observed']):return no('latent measurement')
    if z & ({t,y}|set(p['mediators'])|set(p['colliders'])):return no('invalid adjustment')
    parents=defaultdict(set)
    if len(p['edges'])>128 or len(z)>8:return no('graph budget')
    for u,v in p['edges']:
        parents[v].add(u);parents[u]
    try:order=list(TopologicalSorter(parents).static_order())
    except CycleError:return no('cycle')
    if not {t,y,*z,*p['confounders'],*p['mediators'],*p['colliders']}<=set(order):return no('unknown node')
    desc={t}
    for v in order:
        if desc & parents[v]:desc.add(v)
    if z & desc:
        return no('post-treatment adjustment')
    if y in ancestors(parents,{t}):return no('reverse temporal order')
    # Delete outgoing treatment edges, restrict to ancestors and marry co-parents.
    g={v:ps-{t} for v,ps in parents.items()}
    keep=ancestors(g,{t,y}|z)
    adj=defaultdict(set)
    for v in keep:
        for u,w in combinations({v}|g[v],2):
            adj[u].add(w);adj[w].add(u)
    seen=set();stack=[t]
    while stack:
        v=stack.pop()
        if v==y:return no('open backdoor')
        if v in seen or v in z:continue
        seen.add(v);stack.extend(adj[v]-seen)
    return dict(status='IDENTIFIED_UNDER_ASSUMPTIONS',method='backdoor',adjust=sorted(z))

def ancestors(graph,seeds):
    s=set(seeds)
    for _ in range(len(graph)):
        prev=len(s)
        for v in tuple(s):s.update(graph[v])
        if len(s)==prev:break
    return s

def estimate(p,rows):
    decision=identify(p)
    if decision['status']=='ABSTAIN':return decision
    if type(rows) is not list or not 1<=len(rows)<=10000:raise ValueError('sample budget')
    strata=defaultdict(lambda:[[],[]])
    for row in rows:
        if type(row) is not dict or not {p['treatment'],p['outcome'],*decision['adjust']} <= row.keys(): raise ValueError('Missing row fields')
        t,y=row[p['treatment']],row[p['outcome']]
        if type(t)!=int or t not in (0,1) or type(y) not in (int,float) or abs(y)>1e12 or not math.isfinite(y):
            raise ValueError('binary treatment and finite outcome required')
        keys=tuple(row[k] for k in decision['adjust'])
        if any(not (type(v) is str and 0<len(v)<=128 or type(v) is int and abs(v)<=10**12) for v in keys): raise ValueError('Adjustment values must be bounded categorical strings or integers')
        strata[keys][t].append(y)
    if any(not a or not b for a,b in strata.values()):
        return dict(status='ABSTAIN',reason='empirical positivity violation')
    ate=sum((len(a)+len(b))*(sum(map(Fraction,b))/len(b)-sum(map(Fraction,a))/len(a)) for a,b in strata.values())/len(rows)
    ipw=sum(Fraction(y)*(1 if t else -1)*(len(a)+len(b))/len(group)
            for a,b in strata.values() for t,group in enumerate((a,b)) for y in group)/len(rows)
    return dict(**decision,estimate=float(ate),ipw=float(ipw),scope='sample distribution under declared DAG and assumptions only')
