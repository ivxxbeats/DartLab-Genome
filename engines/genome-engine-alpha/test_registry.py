import json,unittest
from pathlib import Path
class RegistryTests(unittest.TestCase):
    def test_inventory(self):
        r=json.loads(Path(__file__).with_name("registry.json").read_text())
        self.assertEqual(r["frozen_bounty_tag"],"v0.1.0-preview")
        self.assertEqual(r["release_status"],"candidate_inventory_only")
        self.assertEqual({k:len(v) for k,v in r["groups"].items()},dict(bounty_capability_analogues=6,mathematics=15,networks=5,game_theory=4))
        ids=[x for v in r["groups"].values() for x in v]
        self.assertEqual(len(ids),30)
        self.assertEqual(len(set(ids)),30)
if __name__=="__main__":unittest.main()
