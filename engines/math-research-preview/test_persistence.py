import tempfile
import unittest
from pathlib import Path
from evidence import record
from persistent_registry import PersistentRegistry

class PersistenceTests(unittest.TestCase):
    def test_restart(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"evidence.sqlite"
            r=PersistentRegistry(path)
            a=r.add(record(__file__,1,2))
            b=r.add(record(__file__,2,3),[a])
            r.revoke(a)
            r.close()
            r=PersistentRegistry(path)
            try:
                self.assertEqual(r.status(b),"revoked")
                with self.assertRaises(ValueError):
                    r.add(record(__file__,3,4),[b])
            finally:
                r.close()
