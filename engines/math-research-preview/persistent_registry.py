"""SQLite-backed evidence registry, serialized writes and replay validation."""
import sqlite3
import json
from integrity_registry import Registry

class PersistentRegistry:
    def __init__(self,path):
        self.db=sqlite3.connect(path, isolation_level=None)
        self.db.execute("CREATE TABLE IF NOT EXISTS events (seq INTEGER PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL)")

    def _replay(self):
        r=Registry()
        for kind,payload in self.db.execute("SELECT kind,payload FROM events ORDER BY seq"):
            data=json.loads(payload)
            if kind=="add":
                r.add(data["envelope"],data["parents"])
            elif kind=="revoke":
                r.revoke(data["key"])
            else:
                raise ValueError("unknown event")
        return r

    def _write(self,kind,data):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            r=self._replay()
            if kind=="add":
                result=r.add(data["envelope"],data["parents"])
            else:
                result=r.revoke(data["key"])
            self.db.execute("INSERT INTO events(kind,payload) VALUES (?,?)",(kind,json.dumps(data,allow_nan=False)))
            self.db.execute("COMMIT")
            return result
        except BaseException:
            self.db.execute("ROLLBACK")
            raise

    def add(self,envelope,parents=()):
        return self._write("add",{"envelope":envelope,"parents":list(parents)})

    def revoke(self,key):
        self._write("revoke",{"key":key})

    def status(self,key):
        return self._replay().status(key)

    def close(self):
        self.db.close()
