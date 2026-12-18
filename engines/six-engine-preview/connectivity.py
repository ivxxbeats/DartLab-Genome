# Private preview extraction from cercl_v178.py; redistribution review pending.


def graph(d):
    if type(d) is not dict: raise ValueError('Expected mapping')
    if type(d.get('nodes')) is not int or type(d.get('edges')) is not list or type(d.get('removed',[])) is not list: raise ValueError('Invalid graph input')
    if len(d['edges'])>100000 or len(d.get('removed',[]))>10000: raise ValueError('Graph budget')
    if any(type(e) is not list or len(e)!=2 or any(type(v) is not int for v in e) for e in d['edges']) or any(type(v) is not int for v in d.get('removed',[])): raise ValueError('Integer endpoints required')
    n=int(d['nodes']); edges=d['edges']; removed=set(d.get('removed',[]))
    if not 1<=n<=10000 or len(edges)>100000 or any(not 0<=v<n for e in edges for v in e) or any(not 0<=v<n for v in removed): raise ValueError('Invalid graph')
    adj=[set() for _ in range(n)]
    for a,b in edges:
        if a!=b and a not in removed and b not in removed: adj[a].add(b); adj[b].add(a)
    unseen=set(range(n))-removed; sizes=[]
    while unseen:
        stack=[unseen.pop()]; count=0
        while stack:
            v=stack.pop(); count+=1; new=adj[v]&unseen; unseen-=new; stack.extend(new)
        sizes.append(count)
    return {'component_sizes':sorted(sizes,reverse=True),'largest_component_fraction_original':max(sizes,default=0)/n,'scope':'undirected static connectivity, not service availability'}
