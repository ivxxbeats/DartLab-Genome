"""Sequential launcher; concurrent groups are separate launcher processes."""
import os,sys,json,time,subprocess,tempfile,uuid
from pathlib import Path
def measure(request):
    g=Path("/sys/fs/cgroup")/("alpha-b-"+uuid.uuid4().hex)
    g.mkdir();p=None
    try:
        for k,v in {"memory.max":512*1024**2,"memory.swap.max":0,"pids.max":32,"cpu.max":"100000 100000"}.items():(g/k).write_text(str(v))
        def join():(g/"cgroup.procs").write_text(str(os.getpid()))
        with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as out:
            inp.write(json.dumps(request).encode());inp.seek(0)
            start=time.monotonic_ns()
            p=subprocess.Popen([sys.executable,str(Path(__file__).with_name("resource_candidate_worker.py"))],stdin=inp,stdout=out,preexec_fn=join)
            try:p.wait(timeout=20)
            except subprocess.TimeoutExpired:raise RuntimeError("wall limit")
            elapsed=time.monotonic_ns()-start
            cpu=int(dict(x.split() for x in (g/"cpu.stat").read_text().splitlines())["usage_usec"])
            peak=int((g/"memory.peak").read_text())
            assert p.returncode==0 and cpu<=15000000 and out.tell()<=8000000
            out.seek(0);result=json.load(out)
            return dict(request=request,wall_ns=elapsed,cpu_usec=cpu,peak_memory_bytes=peak,evidence=result)
    finally:
        (g/"cgroup.kill").write_text("1")
        if p is not None:p.wait()
        g.rmdir()
if __name__=="__main__":print(json.dumps(measure(json.load(sys.stdin))))
