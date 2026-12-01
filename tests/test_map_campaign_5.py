import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "drafts" / "maps" / "campaign_5"

PROMPTS = {
    "rift_pass": (
        "prompt_03_rift_pass.txt",
        ("Rift Pass", "purple-grey stone", "central narrow pass", "gravel"),
    ),
    "sulfur_mire": (
        "prompt_04_sulfur_mire.txt",
        ("Sulfur Mire", "murky moss green", "raised peat islands", "dry mud"),
    ),
    "elderwood": (
        "prompt_05_elderwood.txt",
        ("Elderwood", "deep moss green", "enormous tree trunks", "decayed forest earth"),
    ),
}

SHARED_STYLE = ("16:9", "16-bit", "No characters", "no UI", "no text")


class MapCampaign5Test(unittest.TestCase):
    def test_each_prompt_has_its_own_subject_and_palette(self):
        for name, (filename, tokens) in PROMPTS.items():
            text = (BASE / filename).read_text(encoding="utf-8")
            for token in SHARED_STYLE + tokens:
                self.assertIn(token, text, f"{filename} thiếu {token}")
            for other in PROMPTS:
                if other == name:
                    continue
                self.assertNotIn(PROMPTS[other][1][0], text, f"{filename} lẫn map {other}")

    def test_prompts_are_separate_and_non_empty(self):
        contents = []
        for name, (filename, _) in PROMPTS.items():
            data = (BASE / filename).read_text(encoding="utf-8")
            self.assertGreater(len(data), 500, filename)
            contents.append(data)
        self.assertEqual(len(set(contents)), len(contents))

    def test_create_nodes_targets_three_maps(self):
        text = (BASE / "create_nodes.py").read_text(encoding="utf-8")
        for token in (
            "map_concept_rift_pass",
            "map_concept_sulfur_mire",
            "map_concept_elderwood",
            "dreamina_gpt_image_2_5_flare",
            "'16:9'",
            "'2K'",
        ):
            self.assertIn(token, text)

    def test_readme_marks_concepts_generated(self):
        text = (BASE / "README.md").read_text(encoding="utf-8")
        self.assertEqual(text.count("Concept đã sinh, chờ duyệt"), 3)
        self.assertIn("STATE.md", text)
        self.assertIn("assets/map_campaign_5/", text)
        self.assertIn("provenance.json", text)

    def test_state_records_nodes_credit_and_outputs(self):
        text = (BASE / "STATE.md").read_text(encoding="utf-8")
        for token in (
            "node_m5kxe6cwkh",
            "node_dzmvxw0td9",
            "node_b5zv6gn90b",
            "36 credits",
            "assets/map_campaign_5/rift_pass.png",
            "assets/map_campaign_5/sulfur_mire.png",
            "assets/map_campaign_5/elderwood.png",
            "Generated media not committed",
        ):
            self.assertIn(token, text)

    def test_briefs_point_to_generated_concepts(self):
        briefs = {
            "map_03_rift_pass.md": ("rift_pass.png", "node_m5kxe6cwkh"),
            "map_04_sulfur_mire.md": ("sulfur_mire.png", "node_dzmvxw0td9"),
            "map_05_elderwood.md": ("elderwood.png", "node_b5zv6gn90b"),
        }
        for filename, tokens in briefs.items():
            text = (BASE / filename).read_text(encoding="utf-8")
            self.assertNotIn("Chưa sinh ảnh", text, filename)
            for token in tokens:
                self.assertIn(token, text, f"{filename} thiếu {token}")

    def test_provenance_matches_state_when_assets_exist(self):
        provenance = ROOT / "assets" / "map_campaign_5" / "provenance.json"
        if not provenance.exists():
            self.skipTest("assets/ is generated locally and not committed")
        data = json.loads(provenance.read_text(encoding="utf-8"))
        self.assertEqual(data["credit_cost_total"], 36)
        self.assertEqual(len(data["maps"]), 3)
        for item in data["maps"]:
            self.assertEqual(item["size"], [2560, 1440])
            self.assertEqual(item["credits"], 12)
            self.assertTrue((ROOT / "assets" / "map_campaign_5" / item["file"]).exists())
            self.assertTrue((ROOT / item["prompt_file"]).exists())


if __name__ == "__main__":
    unittest.main()
