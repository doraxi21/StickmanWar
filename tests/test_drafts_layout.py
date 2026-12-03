import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DRAFTS = ROOT / "drafts"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

NEW_PATHS = (
    "README.md",
    "maps/README.md",
    "maps/concepts/brief.md",
    "maps/concepts/create_nodes.py",
    "maps/campaign_5/README.md",
    "maps/campaign_5/STATE.md",
    "maps/campaign_5/create_nodes.py",
    "maps/campaign_5/prompt_03_rift_pass.txt",
    "maps/campaign_5/prompt_04_sulfur_mire.txt",
    "maps/campaign_5/prompt_05_elderwood.txt",
    "maps/campaign_5/map_03_rift_pass.md",
    "maps/campaign_5/map_04_sulfur_mire.md",
    "maps/campaign_5/map_05_elderwood.md",
    "maps/campaign_5_bright/README.md",
    "maps/campaign_5_bright/STATE.md",
    "maps/campaign_5_bright/create_nodes.py",
    "maps/campaign_5_bright/brief_pale_bastion.md",
    "maps/campaign_5_bright/brief_pale_marsh.md",
    "maps/campaign_5_bright/brief_sunlit_steppe.md",
    "maps/campaign_5_bright/prompt_01_pale_bastion.txt",
    "maps/campaign_5_bright/prompt_02_pale_marsh.txt",
    "maps/campaign_5_bright/prompt_03_sunlit_steppe.txt",
    "maps/campaign_5_bright_v2/README.md",
    "maps/campaign_5_bright_v2/STATE.md",
    "maps/campaign_5_bright_v2/create_nodes.py",
    "maps/campaign_5_bright_v2/grade_ground.py",
    "maps/campaign_5_bright_v2/brief_pale_bastion.md",
    "maps/campaign_5_bright_v2/brief_pale_marsh.md",
    "maps/campaign_5_bright_v2/brief_sunlit_steppe.md",
    "maps/campaign_5_bright_v2/prompt_01_pale_bastion.txt",
    "maps/campaign_5_bright_v2/prompt_02_pale_marsh.txt",
    "maps/campaign_5_bright_v2/prompt_03_sunlit_steppe.txt",
    "pale_bastion_defense/README.md",
    "pale_bastion_defense/wood_barricade/brief.md",
    "pale_bastion_defense/wood_barricade/package.json",
    "pale_bastion_defense/wood_barricade/spec.json",
    "pale_bastion_defense/wood_barricade/STATE.md",
    "pale_bastion_defense/wood_barricade/create_node.py",
    "pale_bastion_defense/wood_barricade/prepare_frames.py",
    "pale_bastion_defense/wood_barricade/states.py",
    "pale_bastion_defense/wood_barricade/export.py",
    "pale_bastion_defense/wood_barricade/prompt/prompt.txt",
    "pale_bastion_defense/wood_barricade/prompt/spec.json",
    "pale_bastion_defense/wood_barricade/prompt/run.json",
    "dusk_dust_wind/brief.md",
    "dusk_dust_wind/STATE.md",
    "dusk_dust_wind/dusk_dust_wind.py",
    "ground_overlays/README.md",
    "ground_overlays/source/ember_desert/export_overlay.py",
    "ground_overlays/source/ember_desert/raw/ground.png",
    "ground_overlays/source/frostreach/export_overlay.py",
    "ground_overlays/source/frostreach/raw/ground.png",
    "ground_overlays/smooth/smooth_overlays.py",
    "ground_overlays/flat/flatten_overlays.py",
    "ground_overlays/create_ground_overlays.py",
    "ground_overlays/ground_overlay_prompts.py",
    "ground_overlays/run_ground_overlays.py",
)

OLD_PATHS = (
    "map_concepts",
    "map_campaign_5",
    "ground_overlays_smooth",
    "ground_overlays_flat",
    "ground_overlay_ember_desert",
    "ground_overlay_frostreach",
    "create_ground_overlays.py",
    "ground_overlay_prompts.py",
    "run_ground_overlays.py",
)


class DraftsLayoutTest(unittest.TestCase):
    def test_grouped_paths_exist(self):
        for rel in NEW_PATHS:
            self.assertTrue((DRAFTS / rel).exists(), rel)

    def test_old_root_entries_are_gone(self):
        for name in OLD_PATHS:
            self.assertFalse((DRAFTS / name).exists(), name)

    def test_moved_scripts_resolve_project_root_and_source(self):
        for rel in (
            "ground_overlays/source/ember_desert/export_overlay.py",
            "ground_overlays/source/frostreach/export_overlay.py",
        ):
            script = DRAFTS / rel
            mod = load(script.stem, script)
            self.assertEqual(mod.ROOT, ROOT, rel)
            self.assertTrue(mod.SRC.exists(), rel)

        for rel in (
            "ground_overlays/smooth/smooth_overlays.py",
            "ground_overlays/flat/flatten_overlays.py",
        ):
            script = DRAFTS / rel
            mod = load(rel.replace("/", "_"), script)
            self.assertEqual(mod.ROOT, ROOT, rel)

    def test_no_stale_paths_in_drafts_or_tests(self):
        stale = (
            "drafts/ground_overlays_smooth",
            "drafts/ground_overlays_flat",
            "drafts/ground_overlay_ember_desert",
            "drafts/ground_overlay_frostreach",
            "drafts/map_concepts",
            "drafts/map_campaign_5",
        )
        files = list(DRAFTS.rglob("*.py")) + list(DRAFTS.rglob("*.md"))
        files += list((ROOT / "tests").glob("*.py"))
        provenance = ROOT / "assets/map_concepts/provenance.json"
        if provenance.exists():
            files.append(provenance)
        for path in files:
            if path.resolve() == Path(__file__).resolve():
                continue
            text = path.read_text(encoding="utf-8")
            for token in stale:
                self.assertNotIn(token, text, f"{token} still in {path.relative_to(ROOT)}")


if __name__ == "__main__":
    unittest.main()
