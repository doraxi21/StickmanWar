import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ImageRecipeBackupTest(unittest.TestCase):
    def test_rules_require_prompt_and_recipe_without_committing_images(self):
        text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("Không commit ảnh/generated media", text)
        self.assertIn("prompt + recipe/provenance", text)
        self.assertIn("drafts/image_recipes/", text)

    def test_recipe_index_and_active_v3_recipes_exist(self):
        base = ROOT / "drafts" / "image_recipes"
        text = (base / "README.md").read_text(encoding="utf-8")
        self.assertIn("Không lưu PNG/GIF/generated media", text)
        self.assertIn("assets/", text)

        for rel in (
            "v3_main_provenance.json",
            "v3_frost_props_and_items/provenance.json",
            "v3_frost_props_pack2/provenance.json",
            "gold_mine_2x/provenance.json",
        ):
            self.assertTrue((base / rel).exists(), f"Missing committed provenance recipe: {rel}")


if __name__ == "__main__":
    unittest.main()
