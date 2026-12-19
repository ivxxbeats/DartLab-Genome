"""Bounded offline pilot: no autonomous execution or knowledge release."""
import sqlite3,json
from scientific_knowledge import retrieve
from evidence import digest

class Pilot:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS plans (id TEXT PRIMARY KEY, payload TEXT NOT NULL)")
    def plan(self,engine,tags):
        if engine not in ("queue_mm1","ramsey") or type(tags) is not list or len(tags)>8 or any(type(t) is not str or not 1<=len(t)<=64 for t in tags):
            raise ValueError("pilot scope exceeded")
        allowed={"queue_mm1":{"queue","stationarity"},"ramsey":{"theorem","counterexample"}}[engine]
        refs=retrieve(sorted(set(tags)&allowed))
        plan=dict(engine=engine,references=refs,action="human_review" if refs else "ABSTAIN",status="quarantined",execution_allowed=False)
        key=digest(plan)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if self.db.execute("SELECT 1 FROM plans WHERE id=?",(key,)).fetchone():return key,plan
            if self.db.execute("SELECT count(*) FROM plans").fetchone()[0]>=20:raise ValueError("pilot plan budget")
            self.db.execute("INSERT INTO plans VALUES (?,?)",(key,json.dumps(plan)))
        return key,plan
    def close(self):self.db.close()
