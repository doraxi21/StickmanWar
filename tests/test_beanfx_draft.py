import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "drafts" / "metal_clash_spark"


def load_draft():
    path = DRAFT / "metal_clash_spark.py"
    spec = importlib.util.spec_from_file_location("metal_clash_spark_draft", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class BeanfxDraftTest(unittest.TestCase):
    def test_script_builds_a_clean_sheet(self):
        result = subprocess.run(
            [sys.executable, "-B", str(DRAFT / "metal_clash_spark.py")],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("checks: ok", result.stdout)
        for name in ("contact.png", "preview.gif", "hit.gif", "peak_4x.png", "metal_clash_spark.json"):
            self.assertTrue((DRAFT / "out" / name).exists(), f"thiếu {name}")

    def test_frames_and_metadata_contract(self):
        mod = load_draft()
        self.assertEqual((mod.W, mod.H, mod.FPS, mod.FRAMES), (96, 96, 12, 6))
        peak, parts, embers = mod.peak_maps()
        self.assertGreater(int((peak >= 0).sum()), 250)
        self.assertTrue((parts[peak >= 0] >= 0).any())
        self.assertEqual(len(embers), 12)

        shades = [mod.shade_at(f) for f in range(mod.FRAMES)]
        lights = [mod.light_at(f) for f in range(mod.FRAMES)]
        self.assertGreater(int((shades[1] >= 0).sum()), int((shades[5] >= 0).sum()) * 20)
        self.assertLessEqual(int((shades[5] >= 0).sum()), int((shades[1] >= 0).sum()) * 0.04)
        self.assertGreater(float(lights[1].max()), float(lights[5].max()))
        for f in range(mod.FRAMES):
            self.assertFalse((shades[f][[0, -1], :] >= 0).any() or (shades[f][:, [0, -1]] >= 0).any())


if __name__ == "__main__":
    unittest.main()
