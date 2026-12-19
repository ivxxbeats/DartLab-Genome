"""Registered concurrent execution under a single shared cgroup.
Linux delegated cgroup required; no arbitrary executable or candidate promotion.
"""
import json,os,sys,time,uuid,subprocess,tempfile
from pathlib import Path
from contextlib import ExitStack
from execution_registry import MAP
def run_group(requests,delegated,wall=20,cpu_seconds=10,memory=256*1024**2,cancel=lambda:False):
    if type(requests) is not list or not 1<=len(requests)<=4 or not 0<wall<=60 or not 0<cpu_seconds<=30 or not 0<memory<=512*1024**2:raise ValueError("group bounds")
    for r in requests:
        if type(r) is not list or len(r)!=2 or r[0] not in MAP or type(r[1]) is not list:raise ValueError("registered requests only")
    raw=[json.dumps(r,allow_nan=False).encode() for r in requests]
    if sum(map(len,raw))>2000000:raise ValueError("input budget")
    base=Path(delegated).resolve()
    if not (base/"cgroup.controllers").is_file():return dict(status="BLOCKED",reason="delegation unavailable")
    g=base/("alpha-group-"+uuid.uuid4().hex);ps=[];created=False
    def stat(f):return dict(x.split() for x in (g/f).read_text().splitlines())
    try:
        g.mkdir();created=True
        for k,v in {"memory.max":memory,"memory.swap.max":0,"pids.max":32,"cpu.max":"100000 100000"}.items():(g/k).write_text(str(v))
        if not (g/"cgroup.kill").exists():return dict(status="BLOCKED",reason="kill unavailable")
        def join():(g/"cgroup.procs").write_text(str(os.getpid()))
        with ExitStack() as stack:
            outputs=[];start=time.monotonic()
            for data in raw:
                if cancel():return dict(status="CANCELLED")
                inp=stack.enter_context(tempfile.TemporaryFile());out=stack.enter_context(tempfile.TemporaryFile())
                inp.write(data);inp.seek(0);outputs.append(out)
                ps.append(subprocess.Popen([sys.executable,str(Path(__file__).with_name("execution_registry.py"))],stdin=inp,stdout=out,preexec_fn=join))
            status=None
            while True:
                cpu=int(stat("cpu.stat")["usage_usec"])
                if cancel():status="CANCELLED"
                elif int(stat("memory.events").get("oom_kill",0)):status="MEMORY_LIMIT"
                elif cpu>=cpu_seconds*1e6:status="CPU_LIMIT"
                elif time.monotonic()-start>=wall:status="TIMEOUT"
                elif all(p.poll() is not None for p in ps):break
                if status:break
                time.sleep(.005)
            (g/"cgroup.kill").write_text("1")
            for p in ps:p.wait()
            resources=dict(cpu_usec=int(stat("cpu.stat")["usage_usec"]),peak_memory_bytes=int((g/"memory.peak").read_text()),wall_seconds=time.monotonic()-start)
            if status:return dict(status=status,resources=resources)
            if any(p.returncode for p in ps):return dict(status="FAILED",resources=resources)
            if sum(o.tell() for o in outputs)>8000000:return dict(status="OUTPUT_LIMIT",resources=resources)
            evidence=[]
            for o in outputs:o.seek(0);evidence.append(json.load(o))
            return dict(status="OK",resources=resources,evidence=evidence)
    except (OSError,subprocess.SubprocessError) as e:return dict(status="BLOCKED",reason=str(e))
    finally:
        if created:
            if (g/"cgroup.kill").exists():(g/"cgroup.kill").write_text("1")
            for p in ps:p.wait()
            deadline=time.monotonic()+2
            while (g/"cgroup.procs").read_text().strip() and time.monotonic()<deadline:time.sleep(.01)
            g.rmdir()
