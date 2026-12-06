import importlib.util
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "drafts" / "ground_overlays" / "smooth" / "smooth_overlays.py"
spec = importlib.util.spec_from_file_location("smooth_overlays", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class GroundOverlaysSmoothTest(unittest.TestCase):
    def test_smooth_preserves_alpha_and_reduces_detail(self):
        rng = np.random.default_rng(7)
        rgba = np.zeros((32, 48, 4), dtype=np.uint8)
        rgba[12:, :, :3] = rng.integers(40, 240, size=(20, 48, 3), dtype=np.uint8)
        rgba[12:, :, 3] = 255
        source = Image.fromarray(rgba, "RGBA")

        result = mod.smooth_overlay(source)
        before = np.asarray(source)
        after = np.asarray(result)

        self.assertEqual(result.size, source.size)
        self.assertTrue(np.array_equal(before[..., 3], after[..., 3]))
        self.assertTrue(np.all(after[:12, :, 3] == 0))
        self.assertLessEqual(mod.unique_colours(after), mod.COLOURS)
        self.assertLess(mod.detail_ratio(after), mod.detail_ratio(before))

    def test_contract_docs(self):
        brief = (ROOT / "drafts/ground_overlays/smooth/brief.md").read_text(encoding="utf-8")
        state = (ROOT / "drafts/ground_overlays/smooth/STATE.md").read_text(encoding="utf-8")
        self.assertIn("2560x1440", brief)
        self.assertIn("không ghi đè", brief)
        self.assertIn("deterministic in-project", state)
        self.assertIn("median size 7", state)


if __name__ == "__main__":
    unittest.main()
