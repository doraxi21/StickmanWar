import importlib.util
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "drafts" / "gold_mine" / "make_variant.py"


def load_module():
    spec = importlib.util.spec_from_file_location("gold_mine_make_variant", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class GoldMineAssetTest(unittest.TestCase):
    def setUp(self):
        self.module = load_module()

    def synthetic_base(self):
        base = Image.new("RGBA", (96, 64), (0, 0, 0, 0))
        groups = (
            ((20, 40), (21, 40), (21, 41), (22, 41)),
            ((40, 44), (41, 44), (41, 45)),
            ((62, 38), (63, 38), (63, 39)),
        )
        for index, group in enumerate(groups):
            colour = self.module.GOLD_COLOURS[-index - 1]
            for x, y in group:
                base.putpixel((x, y), (*self.module.rgb(colour), 255))
        for x in range(18, 66):
            base.putpixel((x, 50), (*self.module.rgb("#2c0606"), 255))
        return base

    def test_glint_preserves_silhouette_alpha_and_colour_discipline(self):
        base = self.synthetic_base()
        glint, picks = self.module.make_glint(base)

        self.assertEqual(glint.size, (96, 64))
        self.assertTrue(1 <= len(picks) <= self.module.MAX_GLINTS)
        self.assertEqual(base.getbbox(), glint.getbbox())
        before = np.asarray(base)
        after = np.asarray(glint)
        self.assertTrue(np.array_equal(before[..., 3], after[..., 3]))

        changed = np.any(before != after, axis=2)
        self.assertEqual(int(changed.sum()), len(picks))
        ys, xs = np.nonzero(changed)
        for y, x in zip(ys, xs):
            self.assertEqual(tuple(after[y, x, :3]), self.module.rgb(self.module.GLINT))
            self.assertIn(
                tuple(before[y, x, :3]),
                [self.module.rgb(colour) for colour in self.module.GOLD_COLOURS],
            )

    def test_build_writes_contract_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp) / "gold_mine"
            output_dir.mkdir(parents=True, exist_ok=True)
            source = output_dir / "source.png"
            self.synthetic_base().save(source)
            manifest = self.module.build(source, output_dir)

            self.assertEqual(manifest["cell"], [96, 64])
            self.assertEqual(manifest["pivot"], [48, 56])
            self.assertEqual(manifest["fps"], None)
            self.assertFalse(manifest["loop"])
            self.assertEqual(manifest["glint_colour"], "#fff0b0")
            self.assertEqual(
                sorted(p.name for p in output_dir.iterdir()),
                sorted([
                    "gold_mine_base.png",
                    "gold_mine_glint.png",
                    "manifest.json",
                    "preview_1x.png",
                    "preview_4x.png",
                    "provenance.json",
                    "source.png",
                ]),
            )
            with Image.open(output_dir / "preview_1x.png") as preview:
                self.assertEqual(preview.size, (196, 64))
            with Image.open(output_dir / "preview_4x.png") as preview:
                self.assertEqual(preview.size, (784, 256))
            with Image.open(output_dir / "gold_mine_base.png") as image:
                self.assertEqual(image.info["pivot"], "48,56")

    def test_route_record_matches_owner_choice(self):
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp) / "gold_mine"
            output_dir.mkdir(parents=True, exist_ok=True)
            source = output_dir / "source.png"
            self.synthetic_base().save(source)
            self.module.build(source, output_dir)
            provenance = (output_dir / "provenance.json").read_text(encoding="utf-8")
            for token in ("dreamina-canvas", "dreamina_gpt_image_2_5_flare", "credit_cost"):
                self.assertIn(token, provenance)
            self.assertNotIn("host_image", provenance)


if __name__ == "__main__":
    unittest.main()
