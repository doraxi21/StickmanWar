import json
import unittest
from pathlib import Path

from PIL import Image, ImageStat

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "drafts" / "maps" / "campaign_5_bright_v2"

MAPS = {
    "pale_bastion": {
        "prompt": "prompt_01_pale_bastion.txt",
        "brief": "brief_pale_bastion.md",
        "node": "node_8xx2wjmn43",
        "file": "pale_bastion.png",
        "tokens": ("early dusk", "flat 2D", "edge-on", "no 3D perspective"),
    },
    "pale_marsh": {
        "prompt": "prompt_02_pale_marsh.txt",
        "brief": "brief_pale_marsh.md",
        "node": "node_3ptvj4vx3q",
        "file": "pale_marsh.png",
        "tokens": ("moonlit night", "moonlight", "deep blue", "flat 2D"),
    },
    "sunlit_steppe": {
        "prompt": "prompt_03_sunlit_steppe.txt",
        "brief": "brief_sunlit_steppe.md",
        "node": "node_j85zh6mcse",
        "file": "sunlit_steppe.png",
        "tokens": ("late afternoon", "not sunset", "golden", "flat 2D"),
    },
}


class MapCampaign5BrightV2Test(unittest.TestCase):
    def test_prompts_are_moderate_bright_and_unit_agnostic(self):
        for name, spec in MAPS.items():
            text = (BASE / spec["prompt"]).read_text(encoding="utf-8")
            for token in (
                "16:9",
                "16-bit",
                "No characters",
                "no UI",
                "no text",
                "165-180",
            ) + spec["tokens"]:
                self.assertIn(token, text, f"{name} thiếu {token}")
            for other in MAPS:
                if other != name:
                    self.assertNotIn(MAPS[other]["prompt"], text)

    def test_briefs_do_not_lock_a_unit_and_record_final_node(self):
        for name, spec in MAPS.items():
            text = (BASE / spec["brief"]).read_text(encoding="utf-8")
            self.assertIn("không gắn cố định với unit nào", text, name)
            self.assertIn("Gợi ý thế mạnh", text, name)
            self.assertIn(spec["node"], text, name)

    def test_readme_and_state_record_generation(self):
        readme = (BASE / "README.md").read_text(encoding="utf-8")
        for token in (
            "| 1 | Pale Bastion | Hoàng hôn sớm |",
            "| 2 | Pale Marsh | Đêm trăng |",
            "| 3 | Sunlit Steppe | Chiều muộn còn nắng |",
            "180,6",
            "178,7",
            "165,4",
            "drafts/image_recipes/map_campaign_5_bright_v2/provenance.json",
        ):
            self.assertIn(token, readme)

        state = (BASE / "STATE.md").read_text(encoding="utf-8")
        for token in (
            "node_8xx2wjmn43",
            "node_3ptvj4vx3q",
            "node_j85zh6mcse",
            "60",
            "assets/map_campaign_5_bright_v2/pale_bastion.png",
            "assets/map_campaign_5_bright_v2/pale_marsh.png",
            "assets/map_campaign_5_bright_v2/sunlit_steppe.png",
            "Generated media not committed",
            "grade_ground.py",
        ):
            self.assertIn(token, state)

    def test_create_nodes_targets_v2_set(self):
        text = (BASE / "create_nodes.py").read_text(encoding="utf-8")
        for token in (
            "map_concept_pale_bastion_v2",
            "map_concept_pale_marsh_v2",
            "map_concept_sunlit_steppe_v2",
            "dreamina_gpt_image_2_5_flare",
            '"16:9"',
            '"2K"',
        ):
            self.assertIn(token, text)

    def test_ground_grade_is_deterministic_and_local(self):
        text = (BASE / "grade_ground.py").read_text(encoding="utf-8")
        for token in ("GAMMA = 0.82", "FEATHER_START = 0.55", "FEATHER_END = 0.70", "ROOT ="):
            self.assertIn(token, text)

    def test_recipe_mirror_exists(self):
        path = ROOT / "drafts" / "image_recipes" / "map_campaign_5_bright_v2" / "provenance.json"
        self.assertTrue(path.exists())
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["credit_cost_total"], 60)
        self.assertEqual({m["name"] for m in data["maps"]}, set(MAPS))
        for item in data["maps"]:
            self.assertEqual(item["size"], [2560, 1440])
            self.assertGreaterEqual(item["band_luminance_75_100"], 164)
            self.assertLessEqual(item["band_luminance_75_100"], 182)
        self.assertEqual(
            {item["node_id"] for item in data["maps"]},
            {spec["node"] for spec in MAPS.values()},
        )
        self.assertEqual(len(data["discarded"]), 2)
        steppe = next(m for m in data["maps"] if m["name"] == "sunlit_steppe")
        self.assertEqual(steppe["post_process"]["gamma"], 0.82)

    def test_generated_maps_match_band_target_when_assets_exist(self):
        base = ROOT / "assets" / "map_campaign_5_bright_v2"
        if not base.exists():
            self.skipTest("assets/ is generated locally and not committed")
        for spec in MAPS.values():
            path = base / spec["file"]
            self.assertTrue(path.exists(), str(path))
            with Image.open(path) as img:
                gray = img.convert("L")
                width, height = gray.size
                band = gray.crop((0, int(height * 0.75), width, height))
                mean = ImageStat.Stat(band).mean[0]
                hist = band.histogram()
                dark = sum(hist[:80]) / (width * band.height) * 100
            self.assertGreaterEqual(mean, 164, f"{spec['file']} mean={mean:.1f}")
            self.assertLessEqual(mean, 182, f"{spec['file']} mean={mean:.1f}")
            self.assertLess(dark, 5, f"{spec['file']} dark={dark:.1f}%")


if __name__ == "__main__":
    unittest.main()
