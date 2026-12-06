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

    def test_hibit_provenance_and_gitignore(self):
        prov_path = PROTOTYPES / "hibit_provenance.json"
        self.assertTrue(prov_path.exists())
        prov = json.loads(prov_path.read_text(encoding="utf-8"))
        self.assertEqual(prov["world_resolution"], [640, 360])
        self.assertEqual(len(prov["maps"]), 4)
        self.assertEqual(len(prov["vfx_pixelfx"]), 2)

        gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        for pat in (
            "animation/test/hibit_maps/**/*.png",
            "animation/test/hibit_sword_master/**/*.png",
            "animation/test/hibit_sword_run/**/*.png",
            "animation/test/pixelfx_fireball/**/*.png",
            "animation/test/pixelfx_explosion/**/*.png",
        ):
            self.assertIn(pat, gitignore)

    def test_hibit_maps_and_interactive_ui_concepts(self):
        maps_dir = TEST_ANIM / "hibit_maps"
        for name in ("01_moonlit_meadow", "02_sunset_desert", "03_frost_night", "04_pale_bastion"):
            d = maps_dir / name
            with Image.open(d / "plate.png") as p1:
                self.assertEqual(p1.size, (640, 360))
            with Image.open(d / "plate-x2.png") as p2:
                self.assertEqual(p2.size, (1280, 720))
            self.assertTrue((d / "palette.json").exists())
            self.assertTrue((d / "plate.json").exists())

        ui_dir = TEST_ANIM / "hibit_ui_concepts"
        for fname in (
            "index.html",
            "hibit_sandbox.js",
            "01_stickwar_wood_gold.html",
            "02_desert_iron_ember.html",
            "03_frost_arcane_slate.html",
            "04_bastion_tactical_rts.html",
        ):
            self.assertTrue((ui_dir / fname).exists(), fname)

        res = subprocess.run(
            ["node", "--check", str(ui_dir / "hibit_sandbox.js")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_hibit_sword_master_and_run_outputs(self):
        master = TEST_ANIM / "hibit_sword_master"
        self.assertTrue((master / "finish.json").exists())
        self.assertTrue((master / "palette.json").exists())
        for sub in ("frames", "frames-2x", "frames-4x"):
            pngs = list((master / sub).glob("*.png"))
            self.assertEqual(len(pngs), 1)

        run_dir = TEST_ANIM / "hibit_sword_run"
        fin = json.loads((run_dir / "finish.json").read_text(encoding="utf-8"))
        self.assertEqual(fin["mode"], "hibit")
        self.assertEqual(len(fin["frames"]), 12)
        run_pngs = sorted((run_dir / "frames").glob("*.png"))
        self.assertEqual(len(run_pngs), 12)
        with Image.open(run_pngs[0]) as first:
            self.assertTrue(set(first.getchannel("A").getdata()).issubset({0, 255}))
        for extra in ("run_sheet_1x.png", "run_sheet_2x.png", "run_3x.gif", "contact.png", "preview.html"):
            self.assertTrue((run_dir / extra).exists(), extra)

    def test_pixelfx_fireball_and_explosion_outputs(self):
        fb = TEST_ANIM / "pixelfx_fireball"
        fb_meta = json.loads((fb / "fx.json").read_text(encoding="utf-8"))
        self.assertEqual(fb_meta["effect"]["id"], "fire/fireball")
        self.assertEqual(fb_meta["effect"]["frames"], 29)
        for req in ("sheet.png", "sheet.json", "preview.gif", "CREDITS.txt"):
            self.assertTrue((fb / req).exists(), req)

        ex = TEST_ANIM / "pixelfx_explosion"
        ex_meta = json.loads((ex / "fx.json").read_text(encoding="utf-8"))
        self.assertEqual(ex_meta["effect"]["id"], "explosions/small-explosion")
        self.assertEqual(ex_meta["effect"]["frames"], 131)
        for req in ("sheet.png", "sheet.json", "preview.gif", "CREDITS.txt", "preview.html"):
            self.assertTrue((ex / req).exists(), req)


if __name__ == "__main__":
    unittest.main()
