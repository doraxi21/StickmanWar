import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "drafts" / "metal_clash_spark"


class BeanfxBriefTest(unittest.TestCase):
    def test_brief_and_state_are_complete(self):
        for name in ("brief.md", "STATE.md"):
            path = DRAFT / name
            self.assertTrue(path.exists(), f"thiếu {name}")
            self.assertGreater(len(path.read_text(encoding="utf-8")), 100, f"{name} quá ngắn")

        brief = (DRAFT / "brief.md").read_text(encoding="utf-8")
        for token in ("## Brief (6 lines)", "## Suggestions", "## States", "## Research",
                      "96x96", "12 fps", "warm ember ramp", "branching fan"):
            self.assertIn(token, brief, f"brief thiếu {token}")

        state = (DRAFT / "STATE.md").read_text(encoding="utf-8")
        self.assertIsNotNone(re.search(r"- Phase: (intake|plan|build|verify|review|export|retro|done)", state))
        self.assertIn("- intake: passed", state)
        for token in ("## Timeline", "| 1 | 0.083 | peak |", "## Act", "frame 0, weight light",
                      "Pivot: (48, 48)", "- plan: passed"):
            self.assertIn(token, state, f"STATE thiếu {token}")


if __name__ == "__main__":
    unittest.main()
