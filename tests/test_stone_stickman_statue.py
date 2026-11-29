import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "drafts" / "stone_stickman_statue"
EXPORT = DRAFT / "export.py"


def load_module():
    spec = importlib.util.spec_from_file_location("stone_stickman_statue_export", EXPORT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class StoneStickmanStatueContractTest(unittest.TestCase):
    def test_contract_is_isolated_and_explicit(self):
        brief = (DRAFT / "brief.md").read_text(encoding="utf-8")
        for token in ("96x96", "(48, 92)", "one static frame", "granite",
                      "right arm raised", "no pedestal", "no dependence on any other object"):
            self.assertIn(token, brief, f"brief thiếu {token}")

        spec = json.loads((DRAFT / "spec.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["name"], "stone_stickman_statue")
        self.assertEqual(spec["class"], "prop")
        self.assertEqual(spec["finish"], "pixel")
        self.assertEqual(spec["facing"], "right")
        self.assertIn("raised diagonally forward", spec["pose"])

        prompt = (DRAFT / "prompt" / "prompt.txt").read_text(encoding="utf-8")
        self.assertIn("FACING RIGHT", prompt)
        self.assertIn("right arm is raised diagonally forward", prompt)

        state = (DRAFT / "STATE.md").read_text(encoding="utf-8")
        self.assertIn("- Phase: verify", state)
        self.assertIn("node_5ekkafm527", state)
        self.assertIn("canvas-fit", state)
        self.assertIn("rest-height", state)
        for stale in ("gold_mine", "metal_clash", "earth_rock_burst"):
            for text in (brief, state, json.dumps(spec)):
                self.assertNotIn(stale, text, f"vẫn tham chiếu {stale}")


class StoneStickmanStatueExportTest(unittest.TestCase):
    def setUp(self):
        self.module = load_module()

    def synthetic_base(self):
        base = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
        for y in range(20, 81):
            for x in range(30, 61):
                shade = (109, 119, 124, 255) if (x + y) % 3 else (53, 65, 70, 255)
                base.putpixel((x, y), shade)
        return base

    def test_build_writes_contract_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp) / "stone_stickman_statue"
            output_dir.mkdir(parents=True, exist_ok=True)
            source = output_dir / "source.png"
            self.synthetic_base().save(source)
            manifest = self.module.build(source, output_dir)

            self.assertEqual(manifest["cell"], [96, 96])
            self.assertEqual(manifest["pivot"], [48, 92])
            self.assertEqual(manifest["facing"], "right")
            self.assertEqual(manifest["fps"], None)
            self.assertFalse(manifest["loop"])
            self.assertEqual(manifest["bbox"], [30, 20, 60, 80])
            self.assertEqual(
                sorted(p.name for p in output_dir.iterdir()),
                sorted([
                    "manifest.json",
                    "preview_1x.png",
                    "preview_4x.png",
                    "provenance.json",
                    "source.png",
                    "stone_stickman_statue_base.png",
                ]),
            )
            with Image.open(output_dir / "preview_1x.png") as preview:
                self.assertEqual(preview.size, (96, 96))
            with Image.open(output_dir / "preview_4x.png") as preview:
                self.assertEqual(preview.size, (384, 384))
            with Image.open(output_dir / "stone_stickman_statue_base.png") as image:
                self.assertEqual(image.info["pivot"], "48,92")

            array = np.asarray(Image.open(output_dir / "stone_stickman_statue_base.png").convert("RGBA"))
            self.assertTrue(np.all(np.isin(array[..., 3], (0, 255))))

    def test_provenance_records_this_object_route(self):
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp) / "stone_stickman_statue"
            output_dir.mkdir(parents=True, exist_ok=True)
            source = output_dir / "source.png"
            self.synthetic_base().save(source)
            self.module.build(source, output_dir)
            provenance = (output_dir / "provenance.json").read_text(encoding="utf-8")
            for token in ("dreamina-canvas", "node_5ekkafm527", "credit_cost"):
                self.assertIn(token, provenance)
            self.assertNotIn("host_image", provenance)


if __name__ == "__main__":
    unittest.main()
