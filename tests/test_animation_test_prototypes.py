import json
import subprocess
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
TEST_ANIM = ROOT / "animation" / "test"
PROTOTYPES = ROOT / "drafts" / "test_prototypes"


class AnimationTestPrototypesTest(unittest.TestCase):
    def test_provenance_and_gitignore_protect_generated_media(self):
        prov_path = PROTOTYPES / "provenance.json"
        self.assertTrue(prov_path.exists())
        prov = json.loads(prov_path.read_text(encoding="utf-8"))
        self.assertEqual(prov["credit"], 0)
        ids = {item["id"] for item in prov["items"]}
        self.assertEqual(
            ids,
            {"ui_concepts", "sword_run_new", "vfx_fireball_straight", "vfx_explosion_burst"},
        )

        gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        for pattern in (
            "animation/test/sword_run_new/*.png",
            "animation/test/sword_run_new/*.gif",
            "animation/test/vfx_fireball_straight/*.png",
            "animation/test/vfx_fireball_straight/*.gif",
            "animation/test/vfx_explosion_burst/*.png",
            "animation/test/vfx_explosion_burst/*.gif",
        ):
            self.assertIn(pattern, gitignore)

    def test_interactive_ui_concepts_exist_and_js_syntax_valid(self):
        ui_dir = TEST_ANIM / "ui_concepts"
        required = (
            TEST_ANIM / "index.html",
            ui_dir / "index.html",
            ui_dir / "sandbox_core.js",
            ui_dir / "01_ink_parchment.html",
            ui_dir / "02_twilight_silhouette.html",
            ui_dir / "03_vector_legacy.html",
            ui_dir / "04_chalk_tactical.html",
        )
        for path in required:
            self.assertTrue(path.exists(), f"Missing {path}")
            text = path.read_text(encoding="utf-8")
            self.assertGreater(len(text), 200)

        res = subprocess.run(
            ["node", "--check", str(ui_dir / "sandbox_core.js")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_sword_run_new_outputs(self):
        out = TEST_ANIM / "sword_run_new"
        meta = json.loads((out / "metadata.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["unit"], "sword")
        self.assertEqual(meta["action"], "run")
        self.assertEqual(meta["frames"], 12)
        self.assertEqual(meta["canvas"], [400, 400])
        self.assertEqual(meta["pivot"], [200, 330])

        for i in range(12):
            p = out / f"run_{i:02d}.png"
            self.assertTrue(p.exists(), str(p))
            with Image.open(p) as im:
                self.assertEqual(im.size, (400, 400))
                self.assertEqual(im.mode, "RGBA")
                self.assertIsNotNone(im.getbbox(), f"Empty frame {p}")

        with Image.open(out / "run_sheet.png") as sheet:
            self.assertEqual(sheet.size, (400 * 12, 400))

        for extra in ("run.gif", "contact.png", "preview.html"):
            self.assertTrue((out / extra).exists(), extra)

    def test_vfx_fireball_straight_outputs(self):
        out = TEST_ANIM / "vfx_fireball_straight"
        meta = json.loads((out / "metadata.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["frames"], 10)
        self.assertEqual(meta["canvas"], [256, 128])
        self.assertTrue(meta["loop"])

        for i in range(10):
            p = out / f"fireball_{i:02d}.png"
            self.assertTrue(p.exists(), str(p))
            with Image.open(p) as im:
                self.assertEqual(im.size, (256, 128))
                self.assertEqual(im.mode, "RGBA")
                self.assertIsNotNone(im.getbbox(), f"Empty frame {p}")

        with Image.open(out / "fireball_sheet.png") as sheet:
            self.assertEqual(sheet.size, (256 * 10, 128))

        for extra in ("fireball.gif", "fireball_preview_dark.gif", "contact.png", "preview.html"):
            self.assertTrue((out / extra).exists(), extra)

    def test_vfx_explosion_burst_outputs(self):
        out = TEST_ANIM / "vfx_explosion_burst"
        meta = json.loads((out / "metadata.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["frames"], 14)
        self.assertEqual(meta["canvas"], [320, 256])
        self.assertFalse(meta["loop"])

        for i in range(14):
            p = out / f"explosion_{i:02d}.png"
            self.assertTrue(p.exists(), str(p))
            with Image.open(p) as im:
                self.assertEqual(im.size, (320, 256))
                self.assertEqual(im.mode, "RGBA")
                if i < 11:
                    self.assertIsNotNone(im.getbbox(), f"Expected visible blast in frame {i}")

        # Final frame should be cleanly dissipated (very low max alpha)
        with Image.open(out / "explosion_13.png") as last_im:
            _, max_a = last_im.getchannel("A").getextrema()
            self.assertLessEqual(max_a, 10, f"Final explosion frame did not dissipate cleanly (max alpha={max_a})")

        with Image.open(out / "explosion_sheet.png") as sheet:
            self.assertEqual(sheet.size, (320 * 14, 256))

        for extra in ("explosion.gif", "explosion_preview_dark.gif", "contact.png", "preview.html"):
            self.assertTrue((out / extra).exists(), extra)


if __name__ == "__main__":
    unittest.main()
