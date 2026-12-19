import tempfile
import unittest
from pathlib import Path
from evidence import record
from governance import checkpoint
from anchored_registry import AnchoredRegistry

class FailureTests(unittest.TestCase):
    def test_duplicate_and_concurrent_stale_writer(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"source.py";p.write_text("x")
            env=record(p,{"sources":{}},1)
            key=b"k"*32; initial=checkpoint([],key)
            a=AnchoredRegistry(Path(d)/"db",key)
            b=AnchoredRegistry(Path(d)/"db",key)
            try:
                head=a.register(initial,env)
                with self.assertRaises(ValueError):
                    b.register(initial,env)
                with self.assertRaises(ValueError):
                    a.register(head,env)
                self.assertEqual(b.status(head,env["sha256"]),"quarantined")
                a.db.execute("UPDATE chain SET event='{}' WHERE seq=1")
                with self.assertRaises((ValueError,KeyError)):
                    b.status(head,env["sha256"])
            finally:
                a.close();b.close()
