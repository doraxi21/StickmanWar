import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "drafts" / "gold_mine_2x"


class GoldMine2xContractTest(unittest.TestCase):
    def test_contract_is_isolated_and_non_overwriting(self):
        brief = (DRAFT / "brief.md").read_text(encoding="utf-8")
        for token in ("192x128", "(96, 112)", "assets/gold_mine_2x", "not overwritten", "dreamina-canvas"):
            self.assertIn(token, brief, f"brief thiếu {token}")
        spec = json.loads((DRAFT / "spec.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["name"], "gold_mine_2x")
        state = (DRAFT / "STATE.md").read_text(encoding="utf-8")
        self.assertIn("node_enys8n2bec", state)
        self.assertIn("assets/gold_mine/` stays untouched", state)
        self.assertIn("rest-height", state)
        for stale in ("gold_mine/", "stone_stickman_statue", "metal_clash", "earth_rock_burst"):
            if stale == "gold_mine/":
                self.assertIn(stale, state)  # explicitly records original path stays intact
            else:
                self.assertNotIn(stale, brief + json.dumps(spec))


if __name__ == "__main__":
    unittest.main()
