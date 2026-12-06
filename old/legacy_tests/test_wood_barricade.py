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


def solid_frame() -> Image.Image:
    """A crude barricade footprint wide enough for the state masks."""
    frame = Image.new("RGBA", (96, 64), (0, 0, 0, 0))
    arr = np.zeros((64, 96, 4), dtype=np.uint8)
    # two posts
    arr[6:58, 13:26] = (119, 59, 11, 255)
    arr[6:58, 67:84] = (97, 48, 12, 255)
    # three planks
    arr[15:25, 15:80] = (183, 96, 2, 255)
    arr[27:39, 14:83] = (139, 70, 11, 255)
    arr[39:49, 12:84] = (156, 81, 6, 255)
    return Image.fromarray(arr, "RGBA")


class WoodBarricadeTest(unittest.TestCase):
    def test_draft_files_exist(self):
        for rel in (
            "brief.md",
            "spec.json",
            "STATE.md",
            "create_node.py",
            "prepare_frames.py",
            "states.py",
            "export.py",
            "prompt/prompt.txt",
            "prompt/spec.json",
            "prompt/run.json",
        ):
            self.assertTrue((BASE / rel).exists(), rel)

    def test_committed_package_matches_generic_schema(self):
        package = json.loads((BASE / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(package["schema"], "stickman-war.asset-package.v1")
        self.assertEqual(package["id"], "wood_barricade")
        self.assertEqual(package["kind"], "prop")
        self.assertEqual(package["cell"], [96, 64])
        self.assertEqual(package["pivot"], [48, 58])
        self.assertEqual(package["layers"][0]["states"], {"intact": 0, "damaged": 1, "destroyed": 2})
        self.assertEqual(package["provenance"]["credit"], 12)
        self.assertNotIn("extends", package)
        self.assertNotIn("inherits", package)
        self.assertEqual(len(package["palette"]), 14)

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

    def test_states_are_deterministic_and_stay_in_palette(self):
        mod = load("wood_states", BASE / "states.py")
        intact = solid_frame()
        damaged = mod.make_damaged(intact)
        destroyed = mod.make_destroyed(intact)

        for state in (damaged, destroyed):
            self.assertEqual(state.size, (96, 64))
            arr = np.asarray(state)
            self.assertTrue(np.all(np.isin(arr[..., 3], (0, 255))))

        allowed = {tuple(int(c) for c in row) for row in np.asarray(intact)[np.asarray(intact)[..., 3] > 0][:, :3].tolist()}
        for state in (damaged, destroyed):
            visible = np.asarray(state)[np.asarray(state)[..., 3] > 0][:, :3]
            colours = {tuple(int(c) for c in row) for row in visible.tolist()}
            self.assertLessEqual(colours, allowed)

        again = mod.make_damaged(intact)
        self.assertTrue(np.array_equal(np.asarray(again), np.asarray(damaged)))

        def area(image):
            return int((np.asarray(image)[..., 3] > 0).sum())

        self.assertLess(area(damaged), area(intact))
        self.assertLess(area(destroyed), area(damaged))
        ys, _ = np.where(np.asarray(destroyed)[..., 3] > 0)
        self.assertGreaterEqual(int(ys.min()), 48)

    def test_export_builds_three_state_contract(self):
        mod = load("wood_export", BASE / "export.py")
        states_mod = load("wood_states_export", BASE / "states.py")
        intact = solid_frame()
        states = {
            "intact": intact,
            "damaged": states_mod.make_damaged(intact),
            "destroyed": states_mod.make_destroyed(intact),
        }

        with tempfile.TemporaryDirectory() as tmp:
            states_dir = Path(tmp) / "states"
            states_dir.mkdir()
            for name, frame in states.items():
                frame.save(states_dir / f"{name}.png")
            out = Path(tmp) / "out"
            manifest = mod.build(states_dir, out)

            self.assertEqual(manifest["schema"], "stickman-war.asset-package.v1")
            self.assertEqual(manifest["id"], "wood_barricade")
            self.assertEqual(manifest["kind"], "prop")
            self.assertEqual(manifest["cell"], [96, 64])
            self.assertEqual(manifest["pivot"], [48, 58])
            self.assertEqual(manifest["baseline"], 58)
            base = manifest["layers"][0]
            self.assertEqual(base["id"], "base")
            self.assertEqual(base["role"], "base")
            self.assertEqual(base["pattern"], "wood_barricade_{state}.png")
            self.assertEqual(base["states"], {"intact": 0, "damaged": 1, "destroyed": 2})
            self.assertNotIn("extends", manifest)
            self.assertNotIn("inherits", manifest)
            for state in ("intact", "damaged", "destroyed"):
                path = out / f"wood_barricade_{state}.png"
                self.assertTrue(path.exists(), path.name)
                self.assertTrue((out / f"preview_{state}_1x.png").exists())
                self.assertTrue((out / f"preview_{state}_4x.png").exists())
                with Image.open(path) as exported:
                    self.assertEqual(exported.size, (96, 64))
                    self.assertEqual(exported.text.get("state"), state)
                    self.assertEqual(exported.text.get("pivot"), "48,58")
                    alpha = np.asarray(exported.convert("RGBA"))[..., 3]
                    self.assertTrue(np.all(np.isin(alpha, (0, 255))))
            self.assertTrue((out / "states_sheet_4x.png").exists())

            provenance = json.loads((out / "provenance.json").read_text(encoding="utf-8"))
            self.assertEqual(provenance["node_id"], "node_yy543vrmqw")
            self.assertEqual(provenance["credit_cost"], 12)
            self.assertIn("largest 4-connected component", provenance["cleanup"])
            self.assertEqual(set(provenance["states"]), {"intact", "damaged", "destroyed"})

    def test_generated_asset_contract_when_present(self):
        if not ASSET.exists():
            self.skipTest("assets/ is generated locally and not committed")
        manifest = json.loads((ASSET / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["schema"], "stickman-war.asset-package.v1")
        self.assertEqual(manifest["id"], "wood_barricade")
        self.assertEqual(manifest["kind"], "prop")
        self.assertEqual(manifest["cell"], [96, 64])
        self.assertEqual(manifest["pivot"], [48, 58])
        self.assertEqual(manifest["baseline"], 58)
        base = manifest["layers"][0]
        self.assertEqual(base["role"], "base")
        self.assertEqual(base["states"], {"intact": 0, "damaged": 1, "destroyed": 2})

        for state in ("intact", "damaged", "destroyed"):
            path = ASSET / f"wood_barricade_{state}.png"
            self.assertTrue(path.exists(), path.name)
            with Image.open(path) as image:
                self.assertEqual(image.size, (96, 64))
                self.assertEqual(image.text.get("pivot"), "48,58")
                self.assertEqual(image.text.get("state"), state)
                arr = np.asarray(image.convert("RGBA"))
                self.assertTrue(np.all(np.isin(arr[..., 3], (0, 255))))
                visible = arr[arr[..., 3] > 0]
                self.assertLessEqual(len(np.unique(visible[:, :3], axis=0)), 16)
                ys, xs = np.where(arr[..., 3] > 0)
                self.assertGreaterEqual(xs.min(), 4)
                self.assertGreaterEqual(ys.min(), 4)
                self.assertGreaterEqual(95 - xs.max(), 4)
                self.assertGreaterEqual(63 - ys.max(), 4)

        intact = np.asarray(Image.open(ASSET / "wood_barricade_intact.png").convert("RGBA"))
        damaged = np.asarray(Image.open(ASSET / "wood_barricade_damaged.png").convert("RGBA"))
        destroyed = np.asarray(Image.open(ASSET / "wood_barricade_destroyed.png").convert("RGBA"))
        self.assertLess(int((damaged[..., 3] > 0).sum()), int((intact[..., 3] > 0).sum()))
        self.assertLess(int((destroyed[..., 3] > 0).sum()), int((damaged[..., 3] > 0).sum()))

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
