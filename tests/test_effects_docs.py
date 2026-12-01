import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class EffectsDocsTest(unittest.TestCase):
    def test_approved_common_spark_is_documented(self):
        text = (ROOT / "docs" / "EFFECTS.md").read_text(encoding="utf-8")
        for token in (
            "## Effect chung đã duyệt",
            "`metal_clash_spark_flecks`",
            "96×96 px, 6 frame @ 12 fps",
            "pivot (48,48)",
            "drafts/metal_clash_spark_flecks/metal_clash_spark_flecks.py",
            "assets/metal_clash_spark_flecks/",
            "không có lõi ở giữa",
        ):
            self.assertIn(token, text, f"EFFECTS.md thiếu {token}")

        state = (ROOT / "drafts" / "metal_clash_spark_flecks" / "STATE.md").read_text(encoding="utf-8")
        self.assertIn("- Phase: export", state)
        self.assertIn("- review: approved by owner 2026-11-29", state)
        self.assertIn("- export: contract documented", state)


if __name__ == "__main__":
    unittest.main()
