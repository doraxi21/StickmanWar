import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "drafts" / "dusk_dust_wind"


def load_draft():
    path = DRAFT / "dusk_dust_wind.py"
    spec = importlib.util.spec_from_file_location("dusk_dust_wind_draft", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class DuskDustWindTest(unittest.TestCase):
    def test_script_builds_a_clean_sheet(self):
        result = subprocess.run(
            [sys.executable, "-B", str(DRAFT / "dusk_dust_wind.py")],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("checks: ok", result.stdout)
        for name in ("contact.png", "preview.gif", "peak_4x.png", "peak_base.png",
                     "strip.png", "dusk_dust_wind.json", "dusk_dust_wind_light.png",
                     "dusk_dust_wind_color.png"):
            self.assertTrue((DRAFT / "out" / name).exists(), f"thiếu {name}")

    def test_contract(self):
        mod = load_draft()
        self.assertEqual((mod.W, mod.H, mod.FPS, mod.FRAMES), (192, 108, 24, 48))
        self.assertTrue(mod.LOOP)
        self.assertEqual(mod.PIVOT, (0, 108))
        self.assertEqual(len(mod.PALETTE), 10)
        self.assertEqual(mod.PALETTE[:5], ["#3a2438", "#6b4630", "#a9713f", "#d9a45f", "#f2d7a2"])
        self.assertEqual(mod.PALETTE[6], "#fff1cf")
        for haze in mod.PALETTE[7:]:
            self.assertEqual(len(haze), 9, "haze phải có alpha 8 chữ số")

    def test_frame_edges_are_clear(self):
        mod = load_draft()
        for f in range(mod.FRAMES):
            shade = mod.shade_at(f)
            on = shade >= 0
            self.assertFalse(on[[0, -1], :].any() or on[:, [0, -1]].any(), f"frame {f} chạm biên")
            light = mod.light_at(f)
            edge = np.zeros((mod.H, mod.W), bool)
            edge[[0, -1], :] = True
            edge[:, [0, -1]] = True
            self.assertLessEqual(float(light.max(axis=-1)[edge].max()), 0.02, f"light frame {f} chạm biên")

    def test_loop_seam_and_peak_window(self):
        mod = load_draft()
        cols, lights = [], []
        for f in range(mod.FRAMES):
            col, light, _ = mod.render(f)
            cols.append(col)
            lights.append(light)
        self.assertEqual(mod.ex.check(cols, lights, loop=True, src=DRAFT / "dusk_dust_wind.py"), [])
        cover = [int((c[..., 3] > 0).sum()) for c in cols]
        peak = int(np.argmax(cover))
        self.assertGreaterEqual(peak, 24)
        self.assertLessEqual(peak, 35)
        self.assertGreaterEqual(float(np.median(cover)) / (mod.W * mod.H), 0.08)
        self.assertLessEqual(float(np.median(cover)) / (mod.W * mod.H), 0.18)
        steps = [int(np.any(cols[i] != cols[i + 1], axis=-1).sum()) for i in range(mod.FRAMES - 1)]
        seam = int(np.any(cols[-1] != cols[0], axis=-1).sum())
        self.assertLessEqual(seam, max(2 * int(np.median(steps)), 12))

    def test_subtle_light_target(self):
        mod = load_draft()
        means, covers = [], []
        for f in range(mod.FRAMES):
            col, light, _ = mod.render(f)
            ys, xs = np.nonzero(col[..., 3] > 0)
            box = np.clip(light.max(axis=-1)[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 0.0, 1.0)
            sel = box > 0.03
            self.assertTrue(sel.any())
            means.append(float(box[sel].mean()))
            covers.append(float(sel.mean()))
        self.assertGreaterEqual(float(np.median(means)), 0.04)
        self.assertLessEqual(float(np.median(means)), 0.07)
        self.assertLessEqual(float(np.median(covers)), 0.08)

    def test_deterministic_frames(self):
        mod = load_draft()
        for f in (0, 17, 30, 47):
            a = mod.render(f)[0]
            b = mod.render(f)[0]
            self.assertTrue(np.array_equal(a, b), f"frame {f} không deterministic")

    def test_brief_and_state_documents(self):
        brief = (DRAFT / "brief.md").read_text(encoding="utf-8")
        state = (DRAFT / "STATE.md").read_text(encoding="utf-8")
        self.assertIn("Pale Bastion", brief)
        self.assertIn("visual-only", brief)
        self.assertIn("ambient loop", brief)
        self.assertIn("192×108", brief)
        self.assertIn("Phase:", state)
        self.assertIn("dusk_dust_wind", state)

    def test_metadata_contract(self):
        import json
        data = json.loads((DRAFT / "out" / "dusk_dust_wind.json").read_text(encoding="utf-8"))
        meta = data["meta"]["beanfx"]
        self.assertEqual(meta["fps"], 24)
        self.assertTrue(meta["loop"])
        self.assertEqual(meta["frames"], 48)
        self.assertEqual(meta["frameSize"], [192, 108])
        self.assertEqual(meta["states"], {"loop": [0, 47]})
        self.assertTrue(meta["ambient"])
        self.assertFalse(meta["runtime_mirror"])
        self.assertEqual(meta["pivot"], [0, 108])


if __name__ == "__main__":
    unittest.main()
