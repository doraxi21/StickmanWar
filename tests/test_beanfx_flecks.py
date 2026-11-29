import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FLECKS = ROOT / "drafts" / "metal_clash_spark_flecks"
TINY = ROOT / "drafts" / "metal_clash_spark_tiny"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class BeanfxFlecksTest(unittest.TestCase):
    def test_flecks_draft_builds_cleanly(self):
        result = subprocess.run(
            [sys.executable, "-B", str(FLECKS / "metal_clash_spark_flecks.py")],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("checks: ok", result.stdout)
        for name in ("contact.png", "preview.gif", "hit.gif", "peak_4x.png", "metal_clash_spark_flecks.json"):
            self.assertTrue((FLECKS / "out" / name).exists(), f"thiếu {name}")

    def test_no_core_and_fewer_pixels_than_draft_two(self):
        mod = load(FLECKS / "metal_clash_spark_flecks.py", "flecks_draft")
        tiny = load(TINY / "metal_clash_spark_tiny.py", "tiny_draft")

        for f in range(mod.FRAMES):
            shade = mod.shade_at(f)
            light = mod.light_at(f)
            self.assertFalse(shade[mod.PIVOT[1], mod.PIVOT[0]] >= 0, f"frame {f} có lõi màu")
            self.assertEqual(float(light[mod.PIVOT[1], mod.PIVOT[0]]), 0.0, f"frame {f} có sáng tâm")

        peak = mod.shade_at(1) >= 0
        radii = np.hypot(mod.X[peak], mod.Y[peak])
        self.assertGreater(float(radii.min()), 3.0)
        self.assertLess(int(peak.sum()), int((tiny.shade_at(1) >= 0).sum()))

        cols = [mod.pfx.paint(mod.shade_at(f), mod.PALETTE) for f in range(mod.FRAMES)]
        lights = [mod.light_at(f) for f in range(mod.FRAMES)]
        m = mod.metrics(cols, lights)
        self.assertGreaterEqual(m["mean"], 0.04)
        self.assertLessEqual(m["mean"], 0.07)
        self.assertLessEqual(m["last_share"], 0.05)


if __name__ == "__main__":
    unittest.main()
