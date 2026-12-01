import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "drafts" / "stone_stickman_statue_2x"


class StoneStickmanStatue2xContractTest(unittest.TestCase):
    def test_contract_is_isolated_and_non_overwriting(self):
        brief = (DRAFT / "brief.md").read_text(encoding="utf-8")
        for token in ("192x192", "(96, 184)", "not overwritten", "dreamina-canvas"):
            self.assertIn(token, brief, f"brief thiếu {token}")
        spec = json.loads((DRAFT / "spec.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["name"], "stone_stickman_statue_2x")
        self.assertEqual(spec["facing"], "right")
        state = (DRAFT / "STATE.md").read_text(encoding="utf-8")
        self.assertIn("node_k6d8cch0sd", state)
        self.assertIn("output/stone_stickman_statue_2x/", state)
        self.assertIn("output/stone_stickman_statue/` stays untouched", state)
        self.assertIn("pixel-reduction", state)
        for stale in ("gold_mine", "metal_clash", "earth_rock_burst"):
            self.assertNotIn(stale, brief + state + json.dumps(spec))


if __name__ == "__main__":
    unittest.main()
