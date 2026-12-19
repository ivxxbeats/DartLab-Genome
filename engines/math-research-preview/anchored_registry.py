"""Transactional local registry with externally supplied trusted checkpoint.
A caller must publish each returned checkpoint to trusted monotonic storage.
A crash before publication fails closed; no automatic recovery is authorized.
"""
import json
import sqlite3
from governance import append,checkpoint,verify,stale_records
from integrity_registry import Registry

class AnchoredRegistry:
    def __init__(self,path,key):
        self.key=key
        self.db=sqlite3.connect(path,isolation_level=None)
        self.db.execute("CREATE TABLE IF NOT EXISTS chain (seq INTEGER PRIMARY KEY, event TEXT NOT NULL)")
    def _events(self):
        return [json.loads(x[0]) for x in self.db.execute("SELECT event FROM chain ORDER BY seq")]
    def _state(self,events):
        registry=Registry()
        records={}
        for e in events:
            p=e["payload"]
            if e["kind"]=="register":
                k=registry.add(p["envelope"],p["parents"])
                records[k]=dict(sources=p["envelope"]["record"]["inputs"]["sources"],parents=p["parents"])
            elif e["kind"]=="revoke":
                registry.revoke(p["key"])
            else:
                raise ValueError("unsupported event")
        return registry,records
    def _transaction(self,anchor,operation):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            events=self._events()
            verify(events,anchor,self.key)
            registry,records=self._state(events)
            additions=operation(registry,records)
            for kind,payload in additions:
                events=append(events,kind,payload)
                self.db.execute("INSERT INTO chain VALUES (?,?)",(len(events),json.dumps(events[-1],allow_nan=False)))
            self._state(events)
            new=checkpoint(events,self.key)
            self.db.execute("COMMIT")
            return new
        except BaseException:
            self.db.execute("ROLLBACK")
            raise
    def register(self,anchor,envelope,parents=()):
        return self._transaction(anchor,lambda r,s:[("register",dict(envelope=envelope,parents=list(parents)))])
    def revoke_stale(self,anchor,root):
        return self._transaction(anchor,lambda r,s:[("revoke",dict(key=k)) for k in sorted(stale_records(s,root)) if r.status(k)!="revoked"])
    def status(self,anchor,key):
        events=self._events()
        verify(events,anchor,self.key)
        return self._state(events)[0].status(key)
    def close(self):
        self.db.close()
