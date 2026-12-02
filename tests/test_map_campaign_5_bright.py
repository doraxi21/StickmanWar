import json
import unittest
from pathlib import Path

from PIL import Image, ImageStat

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "drafts" / "maps" / "campaign_5_bright"

MAPS = {
    "pale_bastion": {
        "prompt": "prompt_01_pale_bastion.txt",
        "brief": "brief_pale_bastion.md",
        "node": "node_1fp3kk67xp",
        "file": "pale_bastion.png",
        "tokens": ("Pale Bastion", "ivory", "chalk-white", "high overall luminance"),
    },
    "pale_marsh": {
        "prompt": "prompt_02_pale_marsh.txt",
        "brief": "brief_pale_marsh.md",
        "node": "node_vg4btgqdbw",
        "file": "pale_marsh.png",
        "tokens": ("Pale Marsh", "chalk white", "light aqua-teal", "high overall luminance"),
    },
    "sunlit_steppe": {
        "prompt": "prompt_03_sunlit_steppe.txt",
        "brief": "brief_sunlit_steppe.md",
        "node": "node_w9y16brqj9",
        "file": "sunlit_steppe.png",
        "tokens": ("Sunlit Steppe", "fresh grass green", "pale blue sky", "high overall luminance"),
    },
}


class MapCampaign5BrightTest(unittest.TestCase):
    def test_prompts_are_bright_and_unit_agnostic(self):
        for name, spec in MAPS.items():
            text = (BASE / spec["prompt"]).read_text(encoding="utf-8")
            for token in ("16:9", "16-bit", "No characters", "no UI", "no text") + spec["tokens"]:
                self.assertIn(token, text, f"{name} thiếu {token}")
            for other in MAPS:
                if other != name:
                    self.assertNotIn(MAPS[other]["prompt"], text)

    def test_briefs_do_not_lock_a_unit(self):
        for name, spec in MAPS.items():
            text = (BASE / spec["brief"]).read_text(encoding="utf-8")
            self.assertIn("không gắn cố định với unit nào", text, name)
            self.assertIn("Gợi ý thế mạnh", text, name)
            self.assertIn(spec["node"], text, name)

    def test_readme_and_state_record_generation(self):
        readme = (BASE / "README.md").read_text(encoding="utf-8")
        self.assertEqual(readme.count("| 1 | Pale Bastion"), 1)
        self.assertIn("195,2", readme)
        self.assertIn("224,5", readme)
        self.assertIn("190,1", readme)
        self.assertIn("drafts/image_recipes/map_campaign_5_bright/provenance.json", readme)

        state = (BASE / "STATE.md").read_text(encoding="utf-8")
        for token in (
            "node_1fp3kk67xp",
            "node_vg4btgqdbw",
            "node_w9y16brqj9",
            "36 credits",
            "assets/map_campaign_5_bright/pale_bastion.png",
            "assets/map_campaign_5_bright/pale_marsh.png",
            "assets/map_campaign_5_bright/sunlit_steppe.png",
            "Generated media not committed",
        ):
            self.assertIn(token, state)

    def test_create_nodes_targets_bright_set(self):
        text = (BASE / "create_nodes.py").read_text(encoding="utf-8")
        for token in (
            "map_concept_pale_bastion",
            "map_concept_pale_marsh",
            "map_concept_sunlit_steppe",
            "dreamina_gpt_image_2_5_flare",
            "'16:9'",
            "'2K'",
        ):
            self.assertIn(token, text)

    def test_recipe_mirror_exists(self):
        path = ROOT / "drafts" / "image_recipes" / "map_campaign_5_bright" / "provenance.json"
        self.assertTrue(path.exists())
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["credit_cost_total"], 36)
        self.assertEqual({m["name"] for m in data["maps"]}, set(MAPS))
        for item in data["maps"]:
            self.assertEqual(item["size"], [2560, 1440])
            self.assertGreaterEqual(item["band_luminance"], 150)

    def test_generated_maps_are_bright_when_assets_exist(self):
        base = ROOT / "assets" / "map_campaign_5_bright"
        if not base.exists():
            self.skipTest("assets/ is generated locally and not committed")
        for spec in MAPS.values():
            path = base / spec["file"]
            self.assertTrue(path.exists(), str(path))
            with Image.open(path) as img:
                gray = img.convert("L")
                width, height = gray.size
                band = ImageStat.Stat(gray.crop((0, int(height * 0.6), width, height))).mean[0]
                hist = gray.histogram()
                dark = sum(hist[:80]) / (width * height) * 100
            self.assertGreaterEqual(band, 150, f"{spec['file']} band={band:.1f}")
            self.assertLess(dark, 5, f"{spec['file']} dark={dark:.1f}%")


if __name__ == "__main__":
    unittest.main()
