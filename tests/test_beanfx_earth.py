import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "drafts" / "earth_rock_burst"


def load():
    spec = importlib.util.spec_from_file_location(
        "earth_draft", DRAFT / "earth_rock_burst.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class BeanfxEarthTest(unittest.TestCase):
    def test_earth_draft_builds_cleanly(self):
        result = subprocess.run(
            [sys.executable, "-B", str(DRAFT / "earth_rock_burst.py")],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("checks: ok", result.stdout)
        for name in ("contact.png", "preview.gif", "hit.gif", "peak_4x.png", "earth_rock_burst.json"):
            self.assertTrue((DRAFT / "out" / name).exists(), f"thiếu {name}")

    def test_side_view_upward_no_light_and_clean_edges(self):
        mod = load()

        # No emissive light: a dirt/rock burst is not a light source.
        for f in range(mod.FRAMES):
            self.assertFalse(mod.light_at(f).any(), f"frame {f} có light")

        # Every frame is non-empty and the last one stays under the 5% limit.
        shades = [mod.shade_at(f) >= 0 for f in range(mod.FRAMES)]
        counts = [int(a.sum()) for a in shades]
        self.assertTrue(all(counts), f"có frame trống: {counts}")
        self.assertLessEqual(counts[-1] / counts[2], 0.05)

        # Peak fan rises clearly above the ground pivot and stays off the edge.
        ys, xs = np.nonzero(shades[2])
        self.assertGreater(mod.ANCHOR[1] - ys.min(), 30)
        self.assertLess(xs.max() - xs.min(), mod.W - 12)
        for sh in shades:
            self.assertFalse(sh[0].any() or sh[-1].any() or sh[:, 0].any() or sh[:, -1].any())

    def test_brief_and_state_match_contract(self):
        brief = (DRAFT / "brief.md").read_text(encoding="utf-8")
        state = (DRAFT / "STATE.md").read_text(encoding="utf-8")
        for token in ("96x96", "8 frames", "12 fps", "side view", "no emissive light"):
            self.assertIn(token, brief, f"brief thiếu {token}")
        self.assertIn("- Phase: build", state)
        self.assertIn("- review: pending owner visual verdict", state)


if __name__ == "__main__":
    unittest.main()
