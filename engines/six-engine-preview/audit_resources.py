"""Offline standalone Genome resource audit. Python 3.12+, standard library."""
import argparse, concurrent.futures, hashlib, json, math, os, platform, subprocess, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
ENGINES=('regret_matching','push_sum','ramsey','connectivity','queue_mm1','causal')
LEVELS=('small','medium','maximum')
def workload(name, level, oversized=False):
    i=LEVELS.index(level)
    if name=='regret_matching':
        from regret_matching import regret
        n=(2,8,16)[i]; steps=(100,1000,10000)[i]
        return regret,(dict(payoffs=[[((a*7+b*3)%11)-5 for b in range(n)] for a in range(n)],steps=10001 if oversized else steps),)
    if name=='push_sum':
        from push_sum import push_sum
        n=(4,32,128)[i]; degree=(2,8,32)[i]
        return push_sum,(dict(initial=list(range(n)),edges=[[a,(a+b)%n] for a in range(n) for b in range(degree)],steps=1001 if oversized else (10,100,1000)[i]),)
    if name=='ramsey':
        from ramsey import ramsey
        return ramsey,(dict(nodes=7 if oversized else (3,5,6)[i]),)
    if name=='connectivity':
        from connectivity import graph
        n=(100,1000,10000)[i]; degree=(1,5,10)[i]
        return graph,(dict(nodes=10001 if oversized else n,edges=[[a,(a+b)%n] for a in range(n) for b in range(1,degree+1)]),)
    if name=='queue_mm1':
        from queue_mm1 import queue
        return queue,(dict(arrival_rate=1e10 if oversized else (3.,.999,math.nextafter(1e9,0))[i],service_rate=(5.,1.,1e9)[i]),)
    from causal import estimate
    from test_strength import protocol
    n=10001 if oversized else (100,1000,10000)[i]
    return estimate,(protocol(),[dict(t=j%2,y=10*((j//2)%2)+3*(j%2),z=(j//2)%2) for j in range(n)])
def peak():
    if sys.platform=='win32':
        import ctypes as c
        from ctypes import wintypes as w
        class PMC(c.Structure):
            _fields_=[('cb',w.DWORD),('PageFaultCount',w.DWORD)]+[(k,c.c_size_t) for k in ('PeakWorkingSetSize','WorkingSetSize','QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage','QuotaPeakNonPagedPoolUsage','QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage')]
        k=c.WinDLL('kernel32',use_last_error=True); p=c.WinDLL('psapi',use_last_error=True)
        k.GetCurrentProcess.restype=w.HANDLE
        p.GetProcessMemoryInfo.argtypes=[w.HANDLE,c.POINTER(PMC),w.DWORD]; p.GetProcessMemoryInfo.restype=w.BOOL
        x=PMC();x.cb=c.sizeof(x)
        if not p.GetProcessMemoryInfo(k.GetCurrentProcess(),c.byref(x),x.cb): raise c.WinError(c.get_last_error())
        return x.PeakWorkingSetSize
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024)
def worker(name,level,oversized):
    f,args=workload(name,level,oversized); start=time.perf_counter(); cpu=time.process_time()
    try:
        out=f(*args); status='unexpected_acceptance' if oversized else 'ok'
    except ValueError as e:
        out={'error':str(e)};status='rejected' if oversized else 'error'
    elapsed=time.perf_counter()-start; cpu=time.process_time()-cpu
    digest=hashlib.sha256(json.dumps(out,sort_keys=True,allow_nan=False).encode()).hexdigest()
    return dict(engine=name,level=level,oversized=oversized,status=status,wall_seconds=elapsed,cpu_seconds=cpu,peak_process_bytes=peak(),output_sha256=digest)
def run(name,level,seed,oversized=False):
    env=dict(os.environ,PYTHONHASHSEED=str(seed)); start=time.perf_counter()
    try:
        p=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--worker','--engine',name,'--level',level]+(['--oversized'] if oversized else []),cwd=ROOT,env=env,capture_output=True,text=True,timeout=120)
        if p.returncode: raise RuntimeError(p.stderr[-2000:])
        r=json.loads(p.stdout);r['process_wall_seconds']=time.perf_counter()-start
    except Exception as e: r=dict(engine=name,level=level,oversized=oversized,status='error',error=str(e))
    r['hash_seed']=seed;return r
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--engine',choices=(*ENGINES,'all'),default='all');p.add_argument('--level',choices=(*LEVELS,'all'),default='all');p.add_argument('--repeats',type=int,choices=range(1,6),default=3);p.add_argument('--concurrent',action='store_true');p.add_argument('--worker',action='store_true');p.add_argument('--oversized',action='store_true');a=p.parse_args()
    if a.worker: print(json.dumps(worker(a.engine,a.level,a.oversized)));return
    names=ENGINES if a.engine=='all' else (a.engine,); levels=LEVELS if a.level=='all' else (a.level,); rows=[]
    for n in names:
        for l in levels:
            for j in range(a.repeats):
                r=run(n,l,(0,1,42,12345,99)[j]);rows.append(r);print(n,l,j+1,r['status'],flush=True)
        rows.append(run(n,'maximum',0,True))
    concurrent_rows=[]
    if a.concurrent:
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(6,len(names))) as pool:
            concurrent_rows=list(pool.map(lambda n:run(n,'maximum',42),names))
    groups=[dict(engine=n,level=l,matching=len({r.get('output_sha256') for r in rows if r['engine']==n and r['level']==l and not r['oversized']})==1) for n in names for l in levels]
    passed=all(r['status']==('rejected' if r['oversized'] else 'ok') for r in rows+concurrent_rows) and all(g['matching'] for g in groups)
    report=dict(scope='Synthetic selected workloads; peak process working set/RSS includes interpreter and input setup, not aggregate process-tree RAM. Queue levels vary numerical conditioning, not computational size. No hard memory isolation or external scientific validation.',python=sys.version,platform=platform.platform(),source_sha256={n:hashlib.sha256((ROOT/(n+'.py')).read_bytes()).hexdigest() for n in names},runs=rows,replay=groups,concurrent_runs=concurrent_rows,pass_checks=passed)
    path=ROOT/('RESOURCE-AUDIT-'+a.engine+'-'+a.level+('.concurrent' if a.concurrent else '')+'.json');path.write_text(json.dumps(report,indent=2),encoding='utf-8');print(path);print('pass_checks:',passed);sys.exit(0 if passed else 1)
if __name__=='__main__':main()
