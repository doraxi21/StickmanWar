import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TINY = ROOT / "drafts" / "metal_clash_spark_tiny"
BASE = ROOT / "drafts" / "metal_clash_spark"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class BeanfxTinyTest(unittest.TestCase):
    def test_tiny_draft_builds_cleanly(self):
        result = subprocess.run(
            [sys.executable, "-B", str(TINY / "metal_clash_spark_tiny.py")],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("checks: ok", result.stdout)
        for name in ("contact.png", "preview.gif", "hit.gif", "peak_4x.png", "metal_clash_spark_tiny.json"):
            self.assertTrue((TINY / "out" / name).exists(), f"thiếu {name}")

    def test_tiny_is_smaller_and_quieter_than_draft_one(self):
        tiny = load(TINY / "metal_clash_spark_tiny.py", "tiny_draft")
        base = load(BASE / "metal_clash_spark.py", "base_draft")
        tiny_peak = int((tiny.shade_at(1) >= 0).sum())
        base_peak = int((base.shade_at(1) >= 0).sum())
        self.assertLess(tiny_peak, base_peak)
        self.assertLessEqual(tiny_peak, 80)
        self.assertLess(float(tiny.light_at(1).max()), float(base.light_at(1).max()))

        cols = [tiny.pfx.paint(tiny.shade_at(f), tiny.PALETTE) for f in range(tiny.FRAMES)]
        lights = [tiny.light_at(f) for f in range(tiny.FRAMES)]
        m = tiny.metrics(cols, lights)
        self.assertGreaterEqual(m["mean"], 0.04)
        self.assertLessEqual(m["mean"], 0.07)
        self.assertLessEqual(m["last_share"], 0.05)
        self.assertGreater(m["peak_px"], 0)


if __name__ == "__main__":
    unittest.main()
