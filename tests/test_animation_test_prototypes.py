import json
import subprocess
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
TEST_ANIM = ROOT / "animation" / "test"
V1 = TEST_ANIM / "v1_vector"
V2 = TEST_ANIM / "v2_hibit"
V3 = TEST_ANIM / "v3"
PROTOTYPES = ROOT / "drafts" / "test_prototypes"


class AnimationTestPrototypesTest(unittest.TestCase):
    def test_top_level_test_folder_is_cleanly_split(self):
        self.assertTrue((TEST_ANIM / "index.html").exists())
        self.assertTrue((V1 / "index.html").exists())
        self.assertTrue((V2 / "index.html").exists())
        self.assertTrue((V3 / "index.html").exists())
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

    def test_v3_wide_frost_and_all_6_hibit_units(self):
        expected_units = {
            "miner": ([192, 160], [84, 142], ["idle", "walk", "mine", "die"], []),
            "sword": ([192, 160], [84, 142], ["idle", "run", "attack", "block", "leap_attack", "die"], []),
            "archer": ([192, 160], [84, 142], ["idle", "run", "attack", "die"], ["items/arrow.png"]),
            "sparta": (
                [192, 160],
                [84, 142],
                ["idle", "run", "block", "jab", "throw", "draw_sword", "slash_down", "slash_jab", "draw_spear", "die"],
                ["items/spear.png"],
            ),
            "mage": ([192, 160], [84, 142], ["idle", "walk", "fly", "cast_single", "cast_aoe", "die"], []),
            "giant": ([288, 240], [114, 214], ["idle", "walk", "smash", "stomp", "die"], []),
        }

        v3_prov = json.loads((PROTOTYPES / "v3_provenance.json").read_text(encoding="utf-8"))
        self.assertEqual(v3_prov["map"]["world_size"], [3200, 360])
        self.assertEqual(set(v3_prov["units"].keys()), set(expected_units.keys()))

        # Provenance recipes for extracted 2D side-view Frost props Pack 1 & Pack 2 + arrows
        for rname in ("v3_frost_props_and_items", "v3_frost_props_pack2"):
            recipe_p = ROOT / "drafts" / "image_recipes" / rname / "provenance.json"
            self.assertTrue(recipe_p.exists(), str(recipe_p))

        gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("animation/test/v3/**/*.png", gitignore)
        self.assertIn("animation/test/v3/**/*.gif", gitignore)

        # Wide HD 6400x720 (3200x360 logical) Frost map + template (960px wide Central Clash Zone!)
        m = V3 / "map_frost_wide"
        tpl = json.loads((m / "map_template_frost.json").read_text(encoding="utf-8"))
        self.assertEqual(tpl["world_size"], [3200, 360])
        self.assertEqual(tpl["render_world_size"], [6400, 720])
        self.assertEqual(tpl["render_viewport"], [1280, 720])
        self.assertEqual(tpl["screen_span"], 5.0)
        clash = tpl["horizontal_zones_px"]["central_clash_zone"]
        self.assertEqual(clash[1] - clash[0], 960)
        with Image.open(m / "plate_frost_6400.png") as plate:
            self.assertEqual(plate.size, (6400, 720))
        for lf in ("layer_sky_moon.png", "layer_mountains_3840.png", "layer_trees_4800.png", "layer_ground_6400.png"):
            self.assertTrue((m / lf).exists(), lf)

        # Clean v3 layout: zero intermediate finish.json / review-contact.png / per-action frames clutter
        self.assertEqual(list(V3.rglob("finish.json")), [], "v3 should stay clean without per-action finish.json dumps")
        self.assertEqual(list(V3.rglob("review-contact.png")), [], "v3 should stay clean without per-action review-contact.png")

        # Classic Player & Chaos Enemy base statues + HD 2D Side-View Frost props, 2 intact barricade variants & sleek HD arrows
        for prop_rel, exp_sz in [
            ("props/statue_default.png", (144, 156)),
            ("enemy/props/statue_enemy.png", (144, 156)),
            ("props/barricade_stakes.png", (157, 108)),
            ("props/barricade_stakes_alt.png", (141, 99)),
            ("props/ruin_arch.png", (174, 160)),
            ("props/runestone.png", (143, 132)),
            ("props/ice_crystals.png", (154, 136)),
            ("props/pine_grave.png", (169, 168)),
            ("props/watchtower.png", (200, 192)),
            ("props/viking_prow.png", (184, 172)),
            ("props/brazier_banner.png", (143, 156)),
            ("props/fallen_axe_log.png", (202, 108)),
            ("props/battle_relics.png", (189, 102)),
            ("props/winter_oak.png", (188, 184)),
            ("props/supply_parachute.png", (100, 128)),
            ("props/supply_landed.png", (54, 52)),
            ("archer/items/arrow.png", (48, 14)),
            ("enemy/archer/items/arrow.png", (48, 14)),
        ]:
            pp = V3 / prop_rel
            self.assertTrue(pp.exists(), str(pp))
            with Image.open(pp) as im:
                self.assertEqual(im.size, exp_sz, prop_rel)

        # pixelfx-rendered v3 Spell & Pickup VFX sheets (X-Stem Mushroom, Ice Spikes, Sky Lightning, Statue Shield, Chest Open)
        for vfx_name, exp_frames, fw, fh in [
            ("mushroom_explosion", 24, 360, 280),
            ("ice_spikes", 20, 264, 112),
            ("lightning_strike", 20, 240, 264),
            ("statue_shield", 16, 88, 84),
            ("chest_open", 18, 176, 112),
        ]:
            vdir = V3 / "vfx" / vfx_name
            meta = json.loads((vdir / "meta.json").read_text(encoding="utf-8"))
            self.assertEqual(meta["frames"], exp_frames)
            with Image.open(vdir / "sheet.png") as vsh:
                self.assertEqual(vsh.size, (fw * exp_frames, fh))
        self.assertTrue((V3 / "vfx" / "statue_shield" / "sheet_enemy.png").exists())

        # Verify BOTH Player (v3/) AND dedicated Enemy Faction (v3/enemy/) unit sets (70 animations, ZERO clipping!)
        for faction_prefix in ("", "enemy"):
            total_actions = 0
            base_dir = V3 / faction_prefix if faction_prefix else V3
            for unit, (cell_size, exp_anchor, exp_actions, exp_items) in expected_units.items():
                udir = base_dir / unit
                if not faction_prefix:
                    self.assertEqual(v3_prov["units"][unit]["actions"], exp_actions)
                self.assertTrue((udir / "palette.json").exists(), f"{udir}/palette.json")
                manifest = json.loads((udir / "manifest.json").read_text(encoding="utf-8"))
                self.assertEqual(manifest["palette"], "palette.json")
                self.assertEqual([a["action"] for a in manifest["actions"]], exp_actions)
                total_actions += len(exp_actions)
                cw, ch = cell_size
                for a in manifest["actions"]:
                    self.assertEqual(a["frameSize"], cell_size, f"{udir}/{a['action']}")
                    self.assertEqual(a["anchor"], exp_anchor, f"{udir}/{a['action']} anchor mismatch")
                    self.assertFalse((udir / a["action"] / "frames").exists(), f"{udir}/{a['action']}/frames should be purged")
                    sheet_p = udir / a["sheet"]
                    self.assertTrue(sheet_p.exists(), str(sheet_p))
                    with Image.open(sheet_p) as sh:
                        self.assertEqual(sh.size, (cw * a["frames"], ch), f"{udir}/{a['action']}")
                        alpha_vals = set(sh.getchannel("A").get_flattened_data())
                        self.assertTrue(alpha_vals.issubset({0, 255}), f"{udir}/{a['action']} non-binary alpha")
                        for fi in range(a["frames"]):
                            bb = sh.crop((fi * cw, 0, (fi + 1) * cw, ch)).getbbox()
                            self.assertIsNotNone(bb, f"{udir}/{a['action']} f{fi:02d} empty")
                            x0, y0, x1, y1 = bb
                            self.assertGreaterEqual(x0, 2, f"{udir}/{a['action']} f{fi:02d} left-clipped")
                            self.assertGreaterEqual(y0, 2, f"{udir}/{a['action']} f{fi:02d} top-clipped")
                            self.assertLessEqual(x1, cw - 2, f"{udir}/{a['action']} f{fi:02d} right-clipped")
                            self.assertLessEqual(y1, ch - 2, f"{udir}/{a['action']} f{fi:02d} bottom-clipped")
                for item_rel in exp_items:
                    self.assertTrue((udir / item_rel).exists(), f"{udir}/{item_rel}")
                self.assertTrue((udir / "all_actions_contact.png").exists(), f"{udir}/all_actions_contact.png")
                self.assertTrue((udir / "preview.html").exists(), f"{udir}/preview.html")
            self.assertEqual(total_actions, 35)

        # v3 battlefield + gallery HTML + gameplay contract + JS syntax check
        v3_html = (V3 / "index.html").read_text(encoding="utf-8")
        v3_js = (V3 / "v3_battlefield.js").read_text(encoding="utf-8")
        self.assertTrue((V3 / "units_gallery.html").exists())
        self.assertIn("../../../ui/fonts.css", v3_html)
        self.assertIn('width="1280" height="720"', v3_html)
        self.assertIn("UNIT <b id=\"pop\">0/24</b>", v3_html)
        for sp in ("shield", "statueShield", "slow", "lightning", "explosion"):
            self.assertIn(f'data-buy-spell="{sp}"', v3_html)
            self.assertIn(f'data-spell="{sp}"', v3_html)
        self.assertNotIn('id="fireBtn"', v3_html)
        self.assertIn('id="microBar"', v3_html)
        self.assertIn('id="microBtn"', v3_html)
        self.assertIn('id="crateTag"', v3_html)
        # Ensure dedicated enemy folder loading (NO runtime makeEnemyTint / drawZoneMarkers hacks!)
        self.assertNotIn("makeEnemyTint", v3_js)
        self.assertNotIn("drawZoneMarkers", v3_js)
        for token in (
            "RENDER_SCALE = 2", "WORLD_W = 3200", "GIANT_H = 96", "SWORD_BODY = 32", "ARROW_GRAVITY = 720",
            "SAFE_L = 120", "DEF_L = 640", "ATK_L = 1120", "ATK_R = 2080", "STATUE_L = 380",
            "MAX_POP = 24", "statueShield", "getSpellXBounds", "getDefenseFrontX",
            "hurtRetreatTimer", "committedAcross", "lowHpShouldRetreat",
            "foeThreateningDef", "supplyParachute", "forceRestart",
            "launchBallisticArrow", "getDiagonalStagingX", "isInActiveCombat",
            "botTierFreeSpellCd", "spawnSupplyCrate", "./enemy/",
        ):
            self.assertIn(token, v3_js)
        res = subprocess.run(["node", "--check", str(V3 / "v3_battlefield.js")], capture_output=True, text=True, check=False)
        self.assertEqual(res.returncode, 0, res.stderr)


if __name__ == "__main__":
    unittest.main()
