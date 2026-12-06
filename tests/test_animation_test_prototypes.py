import json
import subprocess
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
TEST_ANIM = ROOT / "animation" / "test"
V1 = TEST_ANIM / "v1_vector"
V2 = TEST_ANIM / "v2_hibit"
PROTOTYPES = ROOT / "drafts" / "test_prototypes"


class AnimationTestPrototypesTest(unittest.TestCase):
    def test_top_level_test_folder_is_cleanly_split(self):
        self.assertTrue((TEST_ANIM / "index.html").exists())
        self.assertTrue((V1 / "index.html").exists())
        self.assertTrue((V2 / "index.html").exists())
        # No mixed prototype folders left at animation/test root
        for moved in (
            "ui_concepts",
            "sword_run_new",
            "vfx_fireball_straight",
            "vfx_explosion_burst",
            "hibit_ui_concepts",
            "hibit_maps",
            "hibit_sword_master",
            "hibit_sword_run",
            "pixelfx_fireball",
            "pixelfx_explosion",
        ):
            self.assertFalse((TEST_ANIM / moved).exists(), f"{moved} should be inside v1_vector or v2_hibit")

    def test_provenance_and_gitignore_protect_generated_media(self):
        prov = json.loads((PROTOTYPES / "provenance.json").read_text(encoding="utf-8"))
        self.assertEqual(prov["credit"], 0)
        self.assertEqual(
            {item["id"] for item in prov["items"]},
            {"ui_concepts", "sword_run_new", "vfx_fireball_straight", "vfx_explosion_burst"},
        )

        hprov = json.loads((PROTOTYPES / "hibit_provenance.json").read_text(encoding="utf-8"))
        self.assertEqual(hprov["world_resolution"], [640, 360])
        self.assertEqual(len(hprov["maps"]), 4)
        self.assertEqual(len(hprov["vfx_pixelfx"]), 2)

        gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        for pat in (
            "animation/test/v1_vector/**/*.png",
            "animation/test/v1_vector/**/*.gif",
            "animation/test/v2_hibit/**/*.png",
            "animation/test/v2_hibit/**/*.gif",
        ):
            self.assertIn(pat, gitignore)

    def test_v1_vector_ui_and_assets(self):
        ui_dir = V1 / "ui_concepts"
        for fname in (
            "index.html",
            "sandbox_core.js",
            "01_ink_parchment.html",
            "02_twilight_silhouette.html",
            "03_vector_legacy.html",
            "04_chalk_tactical.html",
        ):
            self.assertTrue((ui_dir / fname).exists(), fname)

        res = subprocess.run(["node", "--check", str(ui_dir / "sandbox_core.js")], capture_output=True, text=True, check=False)
        self.assertEqual(res.returncode, 0, res.stderr)

        # Sword run v1
        sw = V1 / "sword_run_new"
        meta = json.loads((sw / "metadata.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["frames"], 12)
        with Image.open(sw / "run_sheet.png") as sheet:
            self.assertEqual(sheet.size, (400 * 12, 400))

        # Fireball v1
        fb = V1 / "vfx_fireball_straight"
        with Image.open(fb / "fireball_sheet.png") as sheet:
            self.assertEqual(sheet.size, (256 * 10, 128))

        # Explosion v1
        ex = V1 / "vfx_explosion_burst"
        with Image.open(ex / "explosion_sheet.png") as sheet:
            self.assertEqual(sheet.size, (320 * 14, 256))
        with Image.open(ex / "explosion_13.png") as last_im:
            _, max_a = last_im.getchannel("A").getextrema()
            self.assertLessEqual(max_a, 10)

    def test_v2_hibit_maps_and_interactive_ui_concepts(self):
        maps_dir = V2 / "hibit_maps"
        for name in ("01_moonlit_meadow", "02_sunset_desert", "03_frost_night", "04_pale_bastion"):
            d = maps_dir / name
            with Image.open(d / "plate.png") as p1:
                self.assertEqual(p1.size, (640, 360))
            with Image.open(d / "plate-x2.png") as p2:
                self.assertEqual(p2.size, (1280, 720))
            self.assertTrue((d / "palette.json").exists())
            self.assertTrue((d / "plate.json").exists())

        ui_dir = V2 / "hibit_ui_concepts"
        for fname in (
            "index.html",
            "hibit_sandbox.js",
            "01_stickwar_wood_gold.html",
            "02_desert_iron_ember.html",
            "03_frost_arcane_slate.html",
            "04_bastion_tactical_rts.html",
        ):
            p = ui_dir / fname
            self.assertTrue(p.exists(), fname)
            if fname.startswith(("01_", "02_", "03_", "04_")):
                self.assertIn("../../../../ui/fonts.css", p.read_text(encoding="utf-8"))

        res = subprocess.run(["node", "--check", str(ui_dir / "hibit_sandbox.js")], capture_output=True, text=True, check=False)
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_v2_hibit_sword_and_pixelfx_outputs(self):
        master = V2 / "hibit_sword_master"
        self.assertTrue((master / "finish.json").exists())
        for sub in ("frames", "frames-2x", "frames-4x"):
            self.assertEqual(len(list((master / sub).glob("*.png"))), 1)

        run_dir = V2 / "hibit_sword_run"
        fin = json.loads((run_dir / "finish.json").read_text(encoding="utf-8"))
        self.assertEqual(fin["mode"], "hibit")
        self.assertEqual(len(fin["frames"]), 12)
        run_pngs = sorted((run_dir / "frames").glob("*.png"))
        self.assertEqual(len(run_pngs), 12)
        with Image.open(run_pngs[0]) as first:
            alpha_vals = set(first.getchannel("A").get_flattened_data())
            self.assertTrue(alpha_vals.issubset({0, 255}))

        fb = V2 / "pixelfx_fireball"
        fb_meta = json.loads((fb / "fx.json").read_text(encoding="utf-8"))
        self.assertEqual(fb_meta["effect"]["id"], "fire/fireball")
        self.assertEqual(fb_meta["effect"]["frames"], 29)
        for req in ("sheet.png", "sheet.json", "preview.gif", "CREDITS.txt"):
            self.assertTrue((fb / req).exists(), req)

        ex = V2 / "pixelfx_explosion"
        ex_meta = json.loads((ex / "fx.json").read_text(encoding="utf-8"))
        self.assertEqual(ex_meta["effect"]["id"], "explosions/small-explosion")
        self.assertEqual(ex_meta["effect"]["frames"], 131)
        for req in ("sheet.png", "sheet.json", "preview.gif", "CREDITS.txt", "preview.html"):
            self.assertTrue((ex / req).exists(), req)


if __name__ == "__main__":
    unittest.main()
