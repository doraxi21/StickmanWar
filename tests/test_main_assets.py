import json
import unittest
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


class MainProjectAssetsTest(unittest.TestCase):
    def test_clean_root_structure_and_gitignore(self):
        self.assertTrue((ROOT / "index.html").exists())
        self.assertTrue((ROOT / "style.css").exists())
        self.assertTrue((ROOT / "src" / "main.js").exists())
        self.assertTrue((ROOT / "old" / "legacy_code").is_dir())
        self.assertTrue((ROOT / "old" / "legacy_animation").is_dir())
        self.assertTrue((ROOT / "old" / "legacy_assets").is_dir())
        self.assertTrue((ROOT / "old" / "legacy_drafts").is_dir())
        self.assertTrue((ROOT / "old" / "legacy_tests").is_dir())
        self.assertFalse((ROOT / "animation").exists(), "Legacy animation/ should be archived into old/legacy_animation/")

        gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("assets/", gitignore)
        self.assertIn("old/legacy_assets/", gitignore)
        self.assertTrue((ROOT / "docs" / "SETUP.md").exists())
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("docs/SETUP.md", readme)
        self.assertNotIn("Hi-Bit", readme)

    def test_runtime_assets_units_maps_props_and_vfx(self):
        # 1. All 5 Campaign Maps HD 6400x720 layers + dual Offline/Online map JSON
        map_checks = (
            ("01_meadow_dawn", "layer_sky.png", "plate_6400.png"),
            ("02_canyon_dusk", "layer_sky.png", "plate_6400.png"),
            ("03_frost", "layer_sky_moon.png", "plate_frost_6400.png"),
            ("04_arcane_ruins", "layer_sky.png", "plate_6400.png"),
            ("05_volcanic_citadel", "layer_sky.png", "plate_6400.png"),
        )
        for map_id, sky_file, plate_file in map_checks:
            m = ASSETS / "maps" / map_id
            for lf in (
                sky_file,
                "layer_mountains_3840.png",
                "layer_trees_4800.png",
                "layer_ground_6400.png",
                plate_file,
                "map.offline.json",
                "map.online.json",
            ):
                self.assertTrue((m / lf).exists(), f"{map_id}/{lf}")
            with Image.open(m / plate_file) as im:
                self.assertEqual(im.size, (6400, 720), map_id)

            off_map = json.loads((m / "map.offline.json").read_text(encoding="utf-8"))
            on_map = json.loads((m / "map.online.json").read_text(encoding="utf-8"))
            self.assertEqual(off_map["mode"], "offline")
            self.assertFalse(off_map["symmetric"])
            self.assertEqual(off_map["mine_slots"][4]["zone"], "safe")
            self.assertEqual(on_map["mode"], "online")
            self.assertTrue(on_map["symmetric"])
            self.assertTrue(on_map["pack_exclusivity"])
            self.assertEqual(on_map["mine_slots"][4]["zone"], "behind_statue")
            self.assertEqual(on_map["mine_slots"][0]["x"] + on_map["mine_slots"][4]["x"], 3200)

        # 2. Common & Frost props + All 4 Faction Statues
        for rel in (
            "props/common/gold_mine_2x/gold_mine_2x_base.png",
            "props/common/gold_mine_2x/gold_mine_2x_glint.png",
            "props/common/barricade_stakes.png",
            "props/common/barricade_stakes_alt.png",
            "props/common/supply_parachute.png",
            "props/common/supply_landed.png",
            "props/statues/statue_order.png",
            "props/statues/statue_chaos.png",
            "props/statues/statue_sylvan.png",
            "props/statues/statue_inferno.png",
            "props/03_frost/ruin_arch.png",
            "props/03_frost/runestone.png",
            "props/03_frost/ice_crystals.png",
            "props/03_frost/pine_grave.png",
            "props/03_frost/watchtower.png",
            "props/03_frost/viking_prow.png",
            "props/03_frost/brazier_banner.png",
            "props/03_frost/fallen_axe_log.png",
            "props/03_frost/battle_relics.png",
            "props/03_frost/winter_oak.png",
            "props/01_meadow_dawn/stone_keep.png",
            "props/01_meadow_dawn/wood_watchtower.png",
            "props/01_meadow_dawn/stone_bridge_arch.png",
            "props/01_meadow_dawn/oak_tree.png",
            "props/02_canyon_dusk/canyon_arch.png",
            "props/02_canyon_dusk/archer_outpost.png",
            "props/02_canyon_dusk/mesa_totem.png",
            "props/02_canyon_dusk/saguaro_cactus.png",
            "props/04_arcane_ruins/floating_obelisk.png",
            "props/04_arcane_ruins/broken_aqueduct.png",
            "props/04_arcane_ruins/mossy_archway.png",
            "props/04_arcane_ruins/astral_orrery.png",
            "props/05_volcanic_citadel/horned_bastion_gate.png",
            "props/05_volcanic_citadel/chained_iron_pylon.png",
            "props/05_volcanic_citadel/obsidian_spire.png",
            "props/05_volcanic_citadel/forged_anvil_shrine.png",
            "ui/home_bg_midnight.png",
            "ui/home_bg_golden_dawn.png",
            "ui/page_bg_01_frost.png",
            "ui/page_bg_02_volcanic.png",
            "ui/page_bg_03_sylvan.png",
            "ui/page_bg_04_dusk.png",
            "ui/logo_stickmanwar.png",
            "ui/pack_card_order.png",
            "ui/pack_card_chaos.png",
            "ui/pack_card_sylvan.png",
            "ui/pack_card_inferno.png",
        ):
            self.assertTrue((ASSETS / rel).exists(), rel)

        # 3. All 4 Playable Unit Packs (Order, Chaos, Sylvan, Inferno — 6 units x 4 packs = 24 unit sets, 140 animations!)
        for pack in ("order", "chaos", "sylvan", "inferno"):
            for unit in ("miner", "sword", "archer", "sparta", "mage", "giant"):
                udir = ASSETS / "units" / pack / unit
                manifest = json.loads((udir / "manifest.json").read_text(encoding="utf-8"))
                if pack in ("sylvan", "inferno"):
                    self.assertEqual(manifest.get("version"), "v8_order_ik_dreamina_hybrid", f"{pack}/{unit}")
                    self.assertEqual(manifest.get("art_source"), "order_ik_skeleton_with_dreamina_4k_parts", f"{pack}/{unit}")
                    # Verify every Sylvan & Inferno action matches Order's exact frame count (no blank tail frames)
                    ord_manifest = json.loads((ASSETS / "units" / "order" / unit / "manifest.json").read_text(encoding="utf-8"))
                    ord_counts = {oa["action"]: oa["frames"] for oa in ord_manifest["actions"]}
                    pack_counts = {pa["action"]: pa["frames"] for pa in manifest["actions"]}
                    self.assertEqual(pack_counts, ord_counts, f"{pack}/{unit} frame counts must match order/{unit}")
                for a in manifest["actions"]:
                    sheet_path = udir / a["sheet"]
                    self.assertTrue(sheet_path.exists(), f"{pack}/{unit}/{a['sheet']}")
                    if pack in ("sylvan", "inferno"):
                        with Image.open(sheet_path) as sim:
                            self.assertEqual(
                                sim.size,
                                (a["frameSize"][0] * a["frames"], a["frameSize"][1]),
                                f"{pack}/{unit}/{a['action']}",
                            )
                            self.assertIsNotNone(sim.getbbox(), f"Empty sheet {pack}/{unit}/{a['action']}")
            self.assertTrue((ASSETS / "units" / pack / "archer" / "items" / "arrow.png").exists())
            self.assertTrue((ASSETS / "units" / pack / "sparta" / "items" / "spear.png").exists())

        # 3b. Dreamina provenance recipe covers all 12 Sylvan/Inferno masters + 36 4K sprite sheets
        job_state = json.loads((ROOT / "drafts" / "image_recipes" / "dreamina_packs" / "job_state.json").read_text(encoding="utf-8"))
        self.assertEqual(len(job_state["masters"]), 12)
        self.assertEqual(len(job_state["sheets"]), 36)

        # 3b2. Neutral Chaos Event Demon artwork & provenance
        demon_dir = ASSETS / "units" / "event_demon"
        demon_manifest = json.loads((demon_dir / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(demon_manifest.get("unit"), "demon")
        self.assertTrue((ROOT / "drafts" / "image_recipes" / "event_demon" / "provenance.json").exists())
        for da in demon_manifest["actions"]:
            dsheet = demon_dir / da["sheet"]
            self.assertTrue(dsheet.exists(), f"event_demon/{da['sheet']}")
            with Image.open(dsheet) as dim:
                self.assertEqual(dim.size, (da["frameSize"][0] * da["frames"], da["frameSize"][1]))
                self.assertIsNotNone(dim.getbbox())

        # 3c. Regression guard: Sylvan Giant idle/walk/stomp match smash height and have connected silhouettes (no sheared waist)
        sg_dir = ASSETS / "units" / "sylvan" / "giant"
        with Image.open(sg_dir / "smash" / "smash_sheet_1x.png") as sm_im:
            sm_bb = sm_im.crop((0, 0, 288, 240)).getbbox()
            self.assertIsNotNone(sm_bb)
            sm_h = sm_bb[3] - sm_bb[1]
        for act in ("idle", "walk", "stomp"):
            with Image.open(sg_dir / act / f"{act}_sheet_1x.png") as aim:
                n_fr = aim.width // 288
                for fi in range(n_fr):
                    fr = aim.crop((fi * 288, 0, (fi + 1) * 288, 240))
                    bb = fr.getbbox()
                    self.assertIsNotNone(bb, f"Empty sylvan/giant/{act} f{fi}")
                    self.assertLessEqual(abs((bb[3] - bb[1]) - sm_h), 12, f"sylvan/giant/{act} f{fi} height mismatch vs smash")
                    # Ensure body stays continuous across the hip/waist band (no transparent horizontal cut splitting upper & lower body)
                    alpha = fr.getchannel("A")
                    mid_y0 = bb[1] + int((bb[3] - bb[1]) * 0.45)
                    mid_y1 = bb[1] + int((bb[3] - bb[1]) * 0.78)
                    for row_y in range(mid_y0, mid_y1):
                        row_px = sum(1 for x in range(bb[0], bb[2]) if alpha.getpixel((x, row_y)) > 64)
                        self.assertGreaterEqual(row_px, 12, f"sylvan/giant/{act} f{fi} waist gap at y={row_y}")

        # 4. VFX sheets
        for vfx_rel in (
            "vfx/mushroom_explosion/sheet.png",
            "vfx/ice_spikes/sheet.png",
            "vfx/lightning_strike/sheet.png",
            "vfx/statue_shield/sheet.png",
            "vfx/statue_shield/sheet_enemy.png",
            "vfx/statue_shield/sheet_sylvan.png",
            "vfx/statue_shield/sheet_inferno.png",
            "vfx/chest_open/sheet.png",
            "vfx/mage_fireball/sheet.png",
            "vfx/mage_explosion/sheet.png",
        ):
            self.assertTrue((ASSETS / vfx_rel).exists(), vfx_rel)

    def test_root_html_uses_clean_module_entry_and_hd_canvas(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('width="1280" height="720"', html)
        self.assertIn('<title>StickmanWar', html)
        self.assertIn('StickmanWar</h1>', html)
        self.assertIn('id="pageBackdrop"', html)
        for bg in (
            'src="./assets/ui/page_bg_01_frost.png"',
            'src="./assets/ui/page_bg_02_volcanic.png"',
            'src="./assets/ui/page_bg_03_sylvan.png"',
            'src="./assets/ui/page_bg_04_dusk.png"',
        ):
            self.assertIn(bg, html, bg)
        self.assertIn('id="menuBackdrop"', html)
        self.assertIn('id="menuBackdropFx"', html)
        self.assertIn('src="./assets/ui/home_bg_midnight.png"', html)
        self.assertIn('src="./assets/ui/home_bg_golden_dawn.png"', html)
        self.assertIn('src="./assets/ui/logo_stickmanwar.png"', html)
        self.assertIn('src="./assets/ui/pack_card_sylvan.png"', html)
        self.assertIn('src="./assets/ui/pack_card_inferno.png"', html)
        self.assertIn('<script type="module" src="./src/main.js"></script>', html)
        self.assertIn('class="top-split"', html)
        self.assertIn('class="action-row"', html)
        self.assertIn('class="build-col"', html)
        self.assertEqual(html.count('class="px-panel dock-row"'), 2)
        self.assertNotIn('class="meta"', html)
        self.assertIn('UNIT <b id="pop">0/24</b>', html)
        self.assertIn('UNIT <b id="enemyPop">0/24</b>', html)
        self.assertIn('id="rightSideTag"', html)
        for screen_id in (
            'id="screenHome"',
            'id="screenStages"',
            'id="screenPacks"',
            'id="modalSetting"',
            'id="modalPause"',
            'id="btnOffline"',
            'id="btnOnline"',
            'id="btnPacks"',
            'id="stageStartBtn"',
            'id="stageHomeBtn"',
            'id="bgmSlider"',
            'id="sfxSlider"',
        ):
            self.assertIn(screen_id, html, screen_id)
        for sp in ("shield", "statueShield", "slow", "lightning", "explosion"):
            self.assertIn(f'data-spell="{sp}"', html)


if __name__ == "__main__":
    unittest.main()
