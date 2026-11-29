import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "drafts" / "earth_rock_burst"
OUT = DRAFT / "out" / "samples"


def load():
    spec = importlib.util.spec_from_file_location("earth_samples", DRAFT / "samples.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class BeanfxEarthSamplesTest(unittest.TestCase):
    def test_samples_build_cleanly(self):
        result = subprocess.run(
            [sys.executable, "-B", str(DRAFT / "samples.py")],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("earth samples: 9 tiles", result.stdout)
        self.assertTrue((OUT / "samples.png").exists())
        for name in ("clod_current", "chip_angled", "dust_thin", "peak_crop"):
            self.assertTrue((OUT / f"{name}.png").exists(), f"thiếu {name}")

    def test_samples_are_visible_and_palette_only(self):
        mod = load()
        items = mod.samples()
        counts = [int((shade >= 0).sum()) for _, shade in items]
        self.assertEqual(len(items), 9)
        self.assertEqual(counts[:3], [3, 5, 7])
        self.assertTrue(all(counts))
        self.assertLess(counts[3], counts[4])
        self.assertLess(counts[4], counts[5])

        palette = {
            tuple(int(v) for v in mod.pfx.paint(
                np.full((1, 1), i, int), mod.earth.PALETTE)[0, 0, :3])
            for i in range(len(mod.earth.PALETTE))
        }
        used = set()
        for _, shade in items:
            used.update(tuple(int(v) for v in px[:3]) for px in mod.rgba(shade)[shade >= 0])
        self.assertTrue(used <= palette)

        size = Image.open(OUT / "samples.png").size
        self.assertEqual(size[1], mod.CELL * mod.SCALE + mod.LABEL + 2 * mod.GAP)

    def test_samples_do_not_reference_another_effect(self):
        text = (DRAFT / "samples.py").read_text(encoding="utf-8")
        for stale in ("metal_clash", "clash_spark", "spark_flecks"):
            self.assertNotIn(stale, text)


if __name__ == "__main__":
    unittest.main()
