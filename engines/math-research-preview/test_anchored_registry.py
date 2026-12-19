import tempfile
import unittest
from pathlib import Path
from hashlib import sha256
from evidence import record
from governance import checkpoint
from anchored_registry import AnchoredRegistry

class IntegrationTests(unittest.TestCase):
    def test_restart_stale_and_rollback(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); source=root/"engine.py"; source.write_text("original")
            key=b"t"*32; empty=checkpoint([],key)
            env=record(source,{"sources":{"engine.py":sha256(source.read_bytes()).hexdigest()}},1)
            child=record(source,{"sources":{}},2)
            db=AnchoredRegistry(root/"registry.db",key)
            a=db.register(empty,env)
            b=db.register(a,child,[env["sha256"]])
            db.close()
            db=AnchoredRegistry(root/"registry.db",key)
            self.assertEqual(db.status(b,child["sha256"]),"quarantined")
            with self.assertRaises(ValueError):
                db.status(a,env["sha256"])
            source.write_text("changed")
            c=db.revoke_stale(b,root)
            self.assertEqual(db.status(c,env["sha256"]),"revoked")
            self.assertEqual(db.status(c,child["sha256"]),"revoked")
            db.close()
