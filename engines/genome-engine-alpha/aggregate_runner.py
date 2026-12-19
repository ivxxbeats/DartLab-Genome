"""Linux cgroup v2 aggregate limits. Requires delegated writable cgroup.
Fail closed when unavailable. Trusted registered workloads only."""
import os,sys,json,subprocess,time,uuid
from pathlib import Path
def run(name,args,delegated,wall=10,memory=512*1024**2,cpu_seconds=5,cancel=lambda:False):
    if not 0<wall<=60 or not 0<memory<=512*1024**2 or not 0<cpu_seconds<=30:raise ValueError("limits")
    base=Path(delegated).resolve()
    if not (base/"cgroup.controllers").is_file():return {"status":"BLOCKED","reason":"cgroup v2 delegation required"}
    g=base/("alpha-"+uuid.uuid4().hex)
    p=None
    try:
        g.mkdir()
        for key,value in {"memory.max":memory,"memory.swap.max":0,"pids.max":32,"cpu.max":"100000 100000"}.items():(g/key).write_text(str(value))
        if not (g/"cgroup.kill").exists():return {"status":"BLOCKED","reason":"cgroup.kill unavailable"}
        # Child joins before executing any engine code or spawning descendants.
        def join():(g/"cgroup.procs").write_text(str(os.getpid()))
        import tempfile
        with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
            inp.write(json.dumps([name,args],allow_nan=False).encode());inp.seek(0)
            p=subprocess.Popen([sys.executable,str(Path(__file__).with_name("execution_registry.py"))],stdin=inp,stdout=out,stderr=err,preexec_fn=join)
            start=time.monotonic();status=None
            while p.poll() is None:
                usage=int(dict(line.split() for line in (g/"cpu.stat").read_text().splitlines())["usage_usec"])
                if cancel():status="CANCELLED"
                elif time.monotonic()-start>=wall:status="TIMEOUT"
                elif usage>=cpu_seconds*1e6:status="CPU_LIMIT"
                if status:break
                time.sleep(.01)
            (g/"cgroup.kill").write_text("1");p.wait()
            events=dict(line.split() for line in (g/"memory.events").read_text().splitlines())
            if status:return {"status":status}
            if int(events.get("oom_kill",0)):return {"status":"MEMORY_LIMIT"}
            if p.returncode:return {"status":"FAILED","returncode":p.returncode}
            if out.tell()>8_000_000:return {"status":"OUTPUT_LIMIT"}
            out.seek(0);return {"status":"OK","evidence":json.load(out),"resources":{"peak_memory_bytes":int((g/"memory.peak").read_text()),"cpu_usec":int(dict(line.split() for line in (g/"cpu.stat").read_text().splitlines())["usage_usec"])}}
    except (OSError,subprocess.SubprocessError) as e:return {"status":"BLOCKED","reason":str(e)}
    finally:
        if g.exists():
            if (g/"cgroup.kill").exists():(g/"cgroup.kill").write_text("1")
            if p is not None:p.wait()
            g.rmdir()
