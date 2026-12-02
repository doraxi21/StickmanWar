import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

EXPECTED = {
    "gold_mine": ["node_m167qj4gw5", "9"],
    "gold_mine_2x": ["node_enys8n2bec", "9"],
    "stone_stickman_statue": ["node_5ekkafm527", "9"],
    "stone_stickman_statue_2x": ["node_k6d8cch0sd", "9"],
    "map_concepts": ["node_eab4g54h94", "node_rbkbem114w", "24"],
    "map_campaign_5": ["node_m5kxe6cwkh", "node_dzmvxw0td9", "node_b5zv6gn90b", "36"],
    "map_campaign_5_bright": ["node_1fp3kk67xp", "node_vg4btgqdbw", "node_w9y16brqj9", "36"],
    "map_campaign_5_bright_v2": ["node_8xx2wjmn43", "node_3ptvj4vx3q", "node_j85zh6mcse", "60"],
    "pale_bastion_defense/wood_barricade": ["node_yy543vrmqw", "12"],
}


class ImageRecipeBackupTest(unittest.TestCase):
    def test_rules_require_prompt_and_recipe_without_committing_images(self):
        text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("Không commit ảnh/generated media", text)
        self.assertIn("prompt + recipe/provenance", text)
        self.assertIn("drafts/image_recipes/", text)

    def test_recipe_index_exists(self):
        text = (ROOT / "drafts" / "image_recipes" / "README.md").read_text(encoding="utf-8")
        self.assertIn("Không lưu PNG/GIF/generated media", text)
        self.assertIn("assets/", text)
        self.assertIn("dreamina-canvas", text)

    def test_all_dreamina_generators_have_committed_provenance_mirror(self):
        base = ROOT / "drafts" / "image_recipes"
        for name, tokens in EXPECTED.items():
            path = base / name / "provenance.json"
            self.assertTrue(path.exists(), str(path))
            text = path.read_text(encoding="utf-8")
            for token in tokens:
                self.assertIn(token, text, f"{name} thiếu {token}")

    def test_prompt_files_are_tracked_for_each_generation_group(self):
        prompts = {
            "drafts/gold_mine/prompt/prompt.txt": ("magenta", "pickaxe"),
            "drafts/gold_mine_2x/prompt/prompt.txt": ("magenta", "pickaxe"),
            "drafts/stone_stickman_statue/prompt/prompt.txt": ("magenta", "statue"),
            "drafts/stone_stickman_statue_2x/prompt/prompt.txt": ("magenta", "statue"),
            "drafts/maps/concepts/prompt_ember_desert.txt": ("Ember Desert", "16:9"),
            "drafts/maps/concepts/prompt_frostreach.txt": ("Frostreach", "16:9"),
            "drafts/maps/campaign_5/prompt_03_rift_pass.txt": ("Rift Pass", "16:9"),
            "drafts/maps/campaign_5/prompt_04_sulfur_mire.txt": ("Sulfur Mire", "16:9"),
            "drafts/maps/campaign_5/prompt_05_elderwood.txt": ("Elderwood", "16:9"),
            "drafts/maps/campaign_5_bright_v2/prompt_01_pale_bastion.txt": ("Pale Bastion", "16:9"),
            "drafts/maps/campaign_5_bright_v2/prompt_02_pale_marsh.txt": ("Pale Marsh", "16:9"),
            "drafts/maps/campaign_5_bright_v2/prompt_03_sunlit_steppe.txt": ("Sunlit Steppe", "16:9"),
            "drafts/pale_bastion_defense/wood_barricade/prompt/prompt.txt": ("barricade", "magenta"),
            "drafts/ground_overlays/source/ember_desert/prompt.txt": ("Ember Desert", "magenta"),
            "drafts/ground_overlays/source/frostreach/prompt.txt": ("Frostreach", "magenta"),
        }
        for rel, tokens in prompts.items():
            path = ROOT / rel
            self.assertTrue(path.exists(), rel)
            text = path.read_text(encoding="utf-8")
            for token in tokens:
                self.assertIn(token, text, f"{rel} thiếu {token}")

    def test_ground_overlay_recipes_exist(self):
        base = ROOT / "drafts" / "image_recipes"
        for name, node in (
            ("ground_overlays/ember_desert_ground", "node_fsdq4sdhj1"),
            ("ground_overlays/frostreach_ground", "node_dbn31qhbha"),
        ):
            path = base / name / "provenance.json"
            self.assertTrue(path.exists(), str(path))
            self.assertIn(node, path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
