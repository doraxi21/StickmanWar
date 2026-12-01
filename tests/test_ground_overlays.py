import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class GroundOverlayContractTest(unittest.TestCase):
    def test_ember_contract(self):
        brief = (ROOT / "drafts/ground_overlays/source/ember_desert/brief.md").read_text(encoding="utf-8")
        state = (ROOT / "drafts/ground_overlays/source/ember_desert/STATE.md").read_text(encoding="utf-8")
        for token in ("2560x1440", "~40%", "assets/ground_overlays/ember_desert_ground.png", "không ghi đè"):
            self.assertIn(token, brief)
        self.assertIn("node_fsdq4sdhj1", state)
        self.assertIn("không ghi đè", state)

    def test_frostreach_contract(self):
        brief = (ROOT / "drafts/ground_overlays/source/frostreach/brief.md").read_text(encoding="utf-8")
        state = (ROOT / "drafts/ground_overlays/source/frostreach/STATE.md").read_text(encoding="utf-8")
        for token in ("2560x1440", "~40%", "assets/ground_overlays/frostreach_ground.png", "không ghi đè"):
            self.assertIn(token, brief)
        self.assertIn("node_dbn31qhbha", state)
        self.assertIn("không ghi đè", state)


if __name__ == "__main__":
    unittest.main()
