import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "drafts" / "gold_mine"


class GoldMineBriefTest(unittest.TestCase):
    def test_contract_is_isolated_and_explicit(self):
        brief = (DRAFT / "brief.md").read_text(encoding="utf-8")
        for token in ("96x64", "pivot (48, 56)", "one static frame plus one glint variant",
                      "pixel art at 1x", "not a VFX effect", "dreamina-canvas",
                      "brighter", "stone", "loose gold", "No other object's size, palette, timing"):
            self.assertIn(token, brief, f"brief thiếu {token}")

        spec = json.loads((DRAFT / "spec.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["name"], "gold_mine")
        self.assertEqual(spec["class"], "prop")
        self.assertEqual(spec["finish"], "pixel")
        self.assertEqual(spec["facing"], "none")
        for token in ("eight to eleven", "grey-brown stone chunks", "loose gold nuggets"):
            self.assertIn(token, spec["identity"], f"spec thiếu {token}")

        prompt = (DRAFT / "prompt_v2" / "prompt.txt").read_text(encoding="utf-8")
        self.assertIn("76 percent", prompt)

        state = (DRAFT / "STATE.md").read_text(encoding="utf-8")
        self.assertIn("- Phase: verify", state)
        self.assertIn("Insufficient balance", state)
        self.assertIn("dreamina-canvas", state)
        self.assertIn("canvas-fit", state)
        self.assertIn("rest-height", state)
        self.assertIn("node_m167qj4gw5", state)
        for stale in ("metal_clash", "earth_rock_burst", "clash spark", "earth burst"):
            for text in (brief, state, json.dumps(spec)):
                self.assertNotIn(stale, text, f"vẫn tham chiếu {stale}")


if __name__ == "__main__":
    unittest.main()
