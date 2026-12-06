import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "drafts" / "earth_rock_burst"


class ObjectIsolationTest(unittest.TestCase):
    def test_rule_is_persisted_in_project_policy(self):
        text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        for token in (
            "Mỗi đối tượng/effect là thực thể độc lập",
            "không tự động áp dụng",
            "Không dùng đối tượng/effect đã tạo làm mẫu, tham chiếu hay quy chuẩn chung",
        ):
            self.assertIn(token, text, f"AGENTS.md thiếu {token}")

        validator = (ROOT / "tests" / "Validate-ProjectRules.ps1").read_text(encoding="utf-8")
        self.assertIn("'object isolation'", validator)

    def test_earth_draft_does_not_reference_another_effect(self):
        for name in ("brief.md", "STATE.md", "earth_rock_burst.py"):
            text = (DRAFT / name).read_text(encoding="utf-8")
            for stale in ("metal_clash", "clash_spark", "clash-spark", "spark_flecks"):
                self.assertNotIn(stale, text, f"{name} vẫn tham chiếu {stale}")


if __name__ == "__main__":
    unittest.main()
