"""Experimental graph research primitives; not a formal proof system."""
import itertools
import math
import networkx as nx

VERSION = "0.2.0-dev"

def graph(nodes, edges):
    if type(nodes) is not int or not 1 <= nodes <= 128:
        raise ValueError("nodes must be an integer in 1..128")
    g = nx.Graph()
    g.add_nodes_from(range(nodes))
    for i, (u,v) in enumerate(edges):
        if i >= 8128 or any(type(x) is not int or not 0 <= x < nodes for x in (u,v)) or u == v or g.has_edge(u,v):
            raise ValueError("invalid simple graph edge")
        g.add_edge(u,v)
    return g

def planarity(nodes, edges):
    g = graph(nodes, edges)
    ok, witness = nx.check_planarity(g, counterexample=True)
    if ok:
        witness.check_structure()
    return {"planar": ok, "certificate": witness.get_data() if ok else sorted(witness.edges()), "version": VERSION}

def verify_cover(base, lift, projection):
    if set(projection) != set(lift) or set(projection.values()) != set(base):
        return False
    for v in lift:
        images = [projection[w] for w in lift[v]]
        if len(images) != len(set(images)) or set(images) != set(base[projection[v]]):
            return False
    return True

def covers(nodes, edges, sheets, limit=1000):
    """Enumerate labeled permutation lifts, not isomorphism classes."""
    base = graph(nodes, edges)
    if type(sheets) is not int or not 1 <= sheets <= 4 or nodes*sheets > 128:
        raise ValueError("sheet budget")
    if type(limit) is not int or not 1 <= limit <= 10000:
        raise ValueError("candidate budget")
    es = sorted(base.edges())
    perms = list(itertools.permutations(range(sheets)))
    total = math.factorial(sheets)**len(es)
    projection = {v*sheets+i:v for v in base for i in range(sheets)}
    for assignment in itertools.islice(itertools.product(perms, repeat=len(es)), limit):
        lift = graph(nodes*sheets, [(u*sheets+i,v*sheets+p[i]) for (u,v),p in zip(es,assignment) for i in range(sheets)])
        if not verify_cover(base,lift,projection):
            raise RuntimeError("invalid generated cover")
        yield {"edges": sorted(lift.edges()), "projection": projection.copy(), "connected": nx.is_connected(lift), "planar": nx.check_planarity(lift)[0], "total_labeled_candidates": total, "version": VERSION}

def invariants(nodes, edges):
    g = graph(nodes,edges)
    return {"degrees": sorted(d for _,d in g.degree()), "components": sorted(map(len,nx.connected_components(g))), "triangles": sum(nx.triangles(g).values())//3, "version": VERSION}

def isomorphic(n1,e1,n2,e2):
    if max(n1,n2)>10:
        raise ValueError("isomorphism budget")
    return nx.is_isomorphic(graph(n1,e1),graph(n2,e2))
