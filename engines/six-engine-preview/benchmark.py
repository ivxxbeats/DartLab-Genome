"""Small synthetic smoke benchmark, not a performance certification."""
import hashlib,json,platform,statistics,time,tracemalloc,sys
from pathlib import Path
from examples import cases

def run():
    result={}
    for name,(fn,args) in cases().items():
        times=[]; hashes=[]
        for _ in range(5):
            start=time.perf_counter(); output=fn(*args); times.append(time.perf_counter()-start)
            hashes.append(hashlib.sha256(json.dumps(output,sort_keys=True,allow_nan=False).encode()).hexdigest())
        tracemalloc.start()
        try:
            fn(*args); _,peak=tracemalloc.get_traced_memory()
        finally: tracemalloc.stop()
        result[name]={'seconds':times,'median_seconds':statistics.median(times),'python_allocation_peak_bytes':peak,'output_sha256':hashes[0],'same_process_replay':len(set(hashes))==1}
    return {'scope':'synthetic smoke workloads; Python traced allocations, not process RSS','python':sys.version,'platform':platform.platform(),'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(__file__).parent.glob('*.py'))},'results':result}

if __name__=='__main__':
    receipt=run(); print(json.dumps(receipt,indent=2,allow_nan=False)); sys.exit(not all(r['same_process_replay'] for r in receipt['results'].values()))
