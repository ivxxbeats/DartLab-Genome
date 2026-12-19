import unittest
import tempfile
from pathlib import Path
from governance import append,checkpoint,verify,review_mac,stale_records,release_decision
from hashlib import sha256

class GovernanceTests(unittest.TestCase):
    def test_anchor(self):
        key=b"x"*32
        events=append(append([],"register",{"id":"a"}),"review",{"id":"a"})
        anchor=checkpoint(events,key)
        self.assertTrue(verify(events,anchor,key))
        for bad in (events[:-1],events[::-1],append(events,"revoke",{"id":"a"}),append(append([],"register",{"id":"b"}),"review",{"id":"a"})):
            with self.assertRaises(ValueError):
                verify(bad,anchor,key)
        with self.assertRaises(ValueError):
            verify(events,anchor,b"y"*32)
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"engine.py";p.write_bytes(b"a")
            records={"a":{"sources":{"engine.py":sha256(b"a").hexdigest()},"parents":[]},"b":{"sources":{},"parents":["a"]}}
            self.assertEqual(stale_records(records,d),set())
            p.write_bytes(b"b")
            self.assertEqual(stale_records(records,d),{"a","b"})
    def test_review_and_release(self):
        self.assertNotEqual(review_mac("a","r","approve",b"x"*32),review_mac("b","r","approve",b"x"*32))
        self.assertFalse(release_decision()["allowed"])
