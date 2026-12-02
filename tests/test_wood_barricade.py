import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "drafts" / "pale_bastion_defense" / "wood_barricade"
ASSET = ROOT / "assets" / "pale_bastion_defense" / "wood_barricade"
MIRROR = ROOT / "drafts" / "image_recipes" / "pale_bastion_defense" / "wood_barricade"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class WoodBarricadeTest(unittest.TestCase):
    def test_draft_files_exist(self):
        for rel in (
            "brief.md",
            "spec.json",
            "STATE.md",
            "create_node.py",
            "prepare_frames.py",
            "export.py",
            "prompt/prompt.txt",
            "prompt/spec.json",
            "prompt/run.json",
        ):
            self.assertTrue((BASE / rel).exists(), rel)

    def test_brief_is_standalone_and_states_are_staged(self):
        text = (BASE / "brief.md").read_text(encoding="utf-8")
        for token in (
            "prop chiến trường độc lập",
            "Không gắn với unit nào",
            "damaged",
            "destroyed",
            "96x64",
            "(48, 58)",
            "Object isolation",
        ):
            self.assertIn(token, text, token)

    def test_spec_is_a_keyed_side_view_prop(self):
        spec = json.loads((BASE / "spec.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["name"], "wood_barricade")
        self.assertEqual(spec["class"], "prop")
        self.assertEqual(spec["finish"], "pixel")
        self.assertEqual(spec["facing"], "none")
        self.assertEqual(spec["key"], "#FF00FF")
        self.assertIn("strict 2D side view", spec["view"])
        self.assertIn("low wide barrier", spec["extra"])
        self.assertIn("No spikes, no stone", spec["identity"])

    def test_prompt_and_runner_target_one_square_still(self):
        prompt = (BASE / "prompt" / "prompt.txt").read_text(encoding="utf-8")
        for token in (
            "Create exactly ONE square image",
            "wooden barricade",
            "strict 2D side view",
            "solid flat pure magenta #FF00FF",
            "No text",
        ):
            self.assertIn(token, prompt, token)

        runner = (BASE / "create_node.py").read_text(encoding="utf-8")
        for token in (
            "dreamina_gpt_image_2_5_flare",
            "prop_wood_barricade",
            '"1:1"',
            '"2K"',
            '"t2i"',
        ):
            self.assertIn(token, runner, token)

    def test_prepare_frames_keeps_only_the_largest_component(self):
        mod = load("wood_prepare", BASE / "prepare_frames.py")
        alpha = np.zeros((6, 6), dtype=bool)
        alpha[1:4, 1:4] = True
        alpha[5, 5] = True
        keep = mod.largest_component(alpha)
        self.assertEqual(int(keep.sum()), 9)
        self.assertTrue(keep[1:4, 1:4].all())
        self.assertFalse(keep[5, 5])

    def test_export_builds_contract(self):
        mod = load("wood_export", BASE / "export.py")
        frame = Image.new("RGBA", (96, 64), (0, 0, 0, 0))
        block = Image.new("RGBA", (72, 52), (119, 59, 11, 255))
        frame.alpha_composite(block, (12, 6))

        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "base.png"
            frame.save(source)
            out = Path(tmp) / "out"
            manifest = mod.build(source, out)

            self.assertEqual(manifest["cell"], [96, 64])
            self.assertEqual(manifest["pivot"], [48, 58])
            self.assertEqual(manifest["frames"][0]["id"], "intact")
            self.assertTrue((out / "wood_barricade_base.png").exists())
            self.assertTrue((out / "preview_1x.png").exists())
            self.assertTrue((out / "preview_4x.png").exists())

            exported = Image.open(out / "wood_barricade_base.png")
            self.assertEqual(exported.size, (96, 64))
            self.assertEqual(exported.text.get("pivot"), "48,58")
            alpha = np.asarray(exported.convert("RGBA"))[..., 3]
            self.assertTrue(np.all(np.isin(alpha, (0, 255))))

            provenance = json.loads((out / "provenance.json").read_text(encoding="utf-8"))
            self.assertEqual(provenance["node_id"], "node_yy543vrmqw")
            self.assertEqual(provenance["credit_cost"], 12)
            self.assertIn("largest 4-connected component", provenance["cleanup"])

    def test_generated_asset_contract_when_present(self):
        if not ASSET.exists():
            self.skipTest("assets/ is generated locally and not committed")
        path = ASSET / "wood_barricade_base.png"
        self.assertTrue(path.exists())
        with Image.open(path) as image:
            self.assertEqual(image.size, (96, 64))
            self.assertEqual(image.text.get("pivot"), "48,58")
            arr = np.asarray(image.convert("RGBA"))
            self.assertTrue(np.all(np.isin(arr[..., 3], (0, 255))))
            visible = arr[arr[..., 3] > 0]
            self.assertLessEqual(len(np.unique(visible[:, :3], axis=0)), 16)
            ys, xs = np.where(arr[..., 3] > 0)
            self.assertGreaterEqual(xs.min(), 4)
            self.assertGreaterEqual(ys.min(), 4)
            self.assertGreaterEqual(95 - xs.max(), 4)
            self.assertGreaterEqual(63 - ys.max(), 4)
            self.assertGreaterEqual(xs.max() - xs.min() + 1, 60)
            self.assertLessEqual(xs.max() - xs.min() + 1, 80)
            self.assertGreaterEqual(ys.max() - ys.min() + 1, 40)
            self.assertLessEqual(ys.max() - ys.min() + 1, 56)

        manifest = json.loads((ASSET / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["object"], "wood_barricade")
        self.assertEqual(manifest["cell"], [96, 64])
        self.assertEqual(manifest["pivot"], [48, 58])
        self.assertFalse(manifest["loop"])

    def test_recipe_mirror_exists(self):
        path = MIRROR / "provenance.json"
        self.assertTrue(path.exists())
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["object"], "wood_barricade")
        self.assertEqual(data["credit_cost"], 12)
        self.assertEqual(data["node_id"], "node_yy543vrmqw")
        self.assertEqual(data["resource_id"], "05db6f6e-4743-4459-8ef4-3b49b34e390c")
        self.assertTrue((ROOT / data["prompt_file"]).exists())


if __name__ == "__main__":
    unittest.main()
