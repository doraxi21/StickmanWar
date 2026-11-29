import importlib.util
import math
import os
import pathlib
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "animation" / "test" / "sword" / "add_sword_effects.py"
spec = importlib.util.spec_from_file_location("add_sword_effects", SCRIPT)
fx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fx)

ATTACK_MAP = {4: (2, 1.2, 90, -12), 5: (4, 1.2, 100, -5), 6: (6, 1.2, 108, 2)}
LEAP_MAP = {6: (2, 1.2, 85, -18), 7: (4, 1.2, 95, -8), 8: (6, 1.2, 105, 2)}
MAPS = {"attack": ATTACK_MAP, "leap_attack": LEAP_MAP}


def load(path):
    return np.array(Image.open(path).convert("RGBA"))


def gold_count(arr):
    return int(((arr[:, :, 3] > 20) & (arr[:, :, 0] > 120) & (arr[:, :, 1] > 60) & (arr[:, :, 2] < 60)).sum())


class SwordEffectsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        src = str(ROOT / "animation" / "black" / "sword")
        frames = fx.load_slash_frames()
        styles = {"attack": "region", "leap_attack": "legacy"}
        for name, mapping in MAPS.items():
            fx.process_animation(
                name, mapping, src_dir=src, out_dir=str(cls.out),
                slash_frames=frames, arm_style=styles[name],
            )

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def frame_paths(self, anim):
        return sorted(p for p in (self.out / anim).glob(f"{anim}_*.png") if not p.name.endswith("_sheet.png"))

    def test_effect_stays_inside_canvas(self):
        for anim, mapping in MAPS.items():
            for idx in mapping:
                arr = load(self.out / anim / f"{anim}_{idx:02d}.png")
                ys, xs = np.where(arr[:, :, 3] > 20)
                self.assertEqual(arr.shape[:2], (400, 400))
                self.assertGreaterEqual(xs.min(), 2, f"{anim}_{idx}: trái")
                self.assertLessEqual(xs.max(), 397, f"{anim}_{idx}: phải")
                self.assertGreaterEqual(ys.min(), 2, f"{anim}_{idx}: trên")
                self.assertLessEqual(ys.max(), 397, f"{anim}_{idx}: dưới")

    def test_weapon_details_are_preserved(self):
        src_root = ROOT / "animation" / "black" / "sword"
        for anim in MAPS:
            for path in self.frame_paths(anim):
                before = load(src_root / anim / path.name)
                after = load(path)
                self.assertEqual(gold_count(after), gold_count(before), f"{path.name}: mất chi tiết vàng")
                dark_before = (before[:, :, 3] > 20) & (before[:, :, 0] < 30) & (before[:, :, 1] < 30) & (before[:, :, 2] < 30)
                colored_before = (before[:, :, 3] > 20) & ~dark_before
                self.assertTrue(np.array_equal(after[colored_before], before[colored_before]), f"{path.name}: chi tiết màu gốc bị đè")

    def test_second_hand_is_visible(self):
        src_root = ROOT / "animation" / "black" / "sword"
        for anim in MAPS:
            for path in self.frame_paths(anim):
                before = load(src_root / anim / path.name)
                after = load(path)
                new_dark = ((before[:, :, 3] <= 20) & (after[:, :, 3] > 20) & (after[:, :, 0] < 30) & (after[:, :, 1] < 30) & (after[:, :, 2] < 30))
                self.assertGreater(int(new_dark.sum()), 0, f"{path.name}: tay thứ 2 không hiện")

    def test_attack_body_parts_are_detected(self):
        src_root = ROOT / "animation" / "black" / "sword"
        for idx in range(10):
            name = f"attack_{idx:02d}.png"
            img = Image.open(src_root / "attack" / name).convert("RGBA")
            parts = fx.find_body_parts(img)
            self.assertIsNotNone(parts, name)
            self.assertIsNotNone(parts["hilt"], name)
            self.assertIsNotNone(parts["sword_tip"], name)
            self.assertLess(math.hypot(parts["shoulder"][0] - parts["head"][0],
                                       parts["shoulder"][1] - parts["head"][1]), 30, name)
            self.assertGreater(parts["hip"][1], parts["shoulder"][1], name)
            self.assertGreaterEqual(len(parts["feet"]), 2, name)

    def test_attack_second_arm_is_bent(self):
        src_root = ROOT / "animation" / "black" / "sword"
        with tempfile.TemporaryDirectory() as arm_dir:
            fx.process_animation("attack", {}, src_dir=str(src_root), out_dir=arm_dir,
                                 slash_frames=fx.load_slash_frames(), arm_style="region")
            for idx in range(10):
                name = f"attack_{idx:02d}.png"
                img = Image.open(src_root / "attack" / name).convert("RGBA")
                parts = fx.find_body_parts(img)
                before = load(src_root / "attack" / name)
                after = load(pathlib.Path(arm_dir) / "attack" / name)
                new_dark = ((before[:, :, 3] <= 20) & (after[:, :, 3] > 20)
                            & (after[:, :, 0] < 30) & (after[:, :, 1] < 30) & (after[:, :, 2] < 30))
                ys, xs = np.where(new_dark)
                self.assertGreater(len(xs), 20, f"{name}: tay thứ 2 không hiện")
                sx, sy = parts["shoulder"]
                hx, hy = parts["hilt"]
                length = math.hypot(hx - sx, hy - sy)
                off = np.abs((hx - sx) * (ys - sy) - (hy - sy) * (xs - sx)) / length
                self.assertGreater(float(off.max()), 8.0, f"{name}: tay không gập khúc")
                self.assertLess(float(off.max()), 40.0, f"{name}: tay bị đẩy quá xa kiếm")


if __name__ == "__main__":
    unittest.main()
