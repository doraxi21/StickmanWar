import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "drafts" / "maps" / "campaign_5"

NEW_MAPS = (
    ("map_03_rift_pass.md", "Giáo khiên", "xám tím"),
    ("map_04_sulfur_mire.md", "Pháp sư", "vàng phèn"),
    ("map_05_elderwood.md", "Khổng lồ", "hổ phách"),
)


class MapCampaign5BriefsTest(unittest.TestCase):
    def test_readme_lists_five_units_and_two_approved_maps(self):
        text = (PLAN / "README.md").read_text(encoding="utf-8")
        for unit in ("Kiếm sĩ", "Cung thủ", "Giáo khiên", "Pháp sư", "Khổng lồ"):
            self.assertIn(unit, text)
        self.assertIn("Ember Desert", text)
        self.assertIn("Frostreach", text)
        self.assertIn("Thợ mỏ", text)
        self.assertEqual(text.count("| Đã duyệt"), 2)
        self.assertEqual(text.count("| Concept đã sinh, chờ duyệt"), 3)

    def test_new_briefs_are_independent(self):
        palettes = []
        for filename, unit, palette_token in NEW_MAPS:
            text = (PLAN / filename).read_text(encoding="utf-8")
            self.assertIn(unit, text)
            self.assertIn(palette_token, text)
            self.assertIn("Palette riêng", text)
            self.assertIn("không dùng", text.lower())
            self.assertIn("Đang chờ duyệt trực quan", text)
            self.assertIn("node_", text)
            palettes.append(palette_token)
        self.assertEqual(len(set(palettes)), len(NEW_MAPS))

    def test_no_new_map_reuses_approved_palette_tokens_as_its_own(self):
        for filename, _, _ in NEW_MAPS:
            text = (PLAN / filename).read_text(encoding="utf-8")
            palette_section = text.split("## Palette riêng", 1)[1].split("## ", 1)[0]
            own_palette = "\n".join(
                line for line in palette_section.splitlines()
                if line.startswith("- ") and "Không dùng" not in line
            )
            self.assertNotIn("sand beige", own_palette)
            self.assertNotIn("ice blue", own_palette)


if __name__ == "__main__":
    unittest.main()
