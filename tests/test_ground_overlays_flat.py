import importlib.util
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


FLAT = load("flatten_overlays", ROOT / "drafts/ground_overlays/flat/flatten_overlays.py")
SMOOTH = load("smooth_overlays", ROOT / "drafts/ground_overlays/smooth/smooth_overlays.py")


class GroundOverlaysFlatTest(unittest.TestCase):
    def test_flat_is_flatter_than_smooth_and_keeps_alpha(self):
        rng = np.random.default_rng(11)
        rgba = np.zeros((36, 52, 4), dtype=np.uint8)
        rgba[14:, :, :3] = rng.integers(30, 230, size=(22, 52, 3), dtype=np.uint8)
        rgba[14:, :, 3] = 255
        source = Image.fromarray(rgba, "RGBA")

        smooth = np.asarray(SMOOTH.smooth_overlay(source))
        flat = np.asarray(FLAT.make_flat(source))
        original = np.asarray(source)

        self.assertEqual(flat.shape, original.shape)
        self.assertTrue(np.array_equal(flat[..., 3], original[..., 3]))
        self.assertLessEqual(SMOOTH.unique_colours(flat), FLAT.COLOURS)
        self.assertLess(SMOOTH.detail_ratio(flat), SMOOTH.detail_ratio(smooth))

    def test_contract_docs(self):
        brief = (ROOT / "drafts/ground_overlays/flat/brief.md").read_text(encoding="utf-8")
        state = (ROOT / "drafts/ground_overlays/flat/STATE.md").read_text(encoding="utf-8")
        self.assertIn("2560x1440", brief)
        self.assertIn("không ghi đè", brief)
        self.assertIn("median 15", state)
        self.assertIn("wide blur 14", state)


if __name__ == "__main__":
    unittest.main()
