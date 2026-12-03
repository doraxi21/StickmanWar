import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / "ui"
DOCS = ROOT / "docs"
SCHEMAS = DOCS / "schemas"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class UiContractTest(unittest.TestCase):
    def test_phase_zero_files_exist(self):
        for rel in (
            "docs/UI.md",
            "docs/ASSET_PACKAGE.md",
            "docs/schemas/ui-kit.schema.json",
            "docs/schemas/asset-package.schema.json",
            "ui/manifest.json",
            "ui/fonts.css",
            "ui/font-spike.html",
            "ui/fonts/VT323-OFL.txt",
            "ui/fonts/Tiny5-OFL.txt",
            "ui/fonts/README.md",
        ):
            self.assertTrue((ROOT / rel).exists(), rel)

    def test_schema_identity(self):
        ui_schema = load_json(SCHEMAS / "ui-kit.schema.json")
        asset_schema = load_json(SCHEMAS / "asset-package.schema.json")
        self.assertEqual(ui_schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(asset_schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(
            ui_schema["properties"]["schema"]["const"], "stickman-war.ui-kit.v1"
        )
        self.assertEqual(
            asset_schema["properties"]["schema"]["const"],
            "stickman-war.asset-package.v1",
        )
        self.assertEqual(
            set(asset_schema["properties"]["kind"]["enum"]),
            {"prop", "fx", "illustration"},
        )
        layer = asset_schema["$defs"]["layer"]
        self.assertNotIn("fileOrPattern", layer.get("required", []))
        self.assertNotIn("statesOrFrames", layer.get("required", []))

    def test_manifest_scale_and_tokens(self):
        manifest = load_json(UI / "manifest.json")
        self.assertEqual(manifest["schema"], "stickman-war.ui-kit.v1")
        self.assertEqual(manifest["version"], 1)
        self.assertEqual(manifest["grid"]["artUnit"], "css-px")
        self.assertEqual(manifest["grid"]["iconSizes"], [16, 24, 32])
        self.assertEqual(manifest["grid"]["touchMin"], 44)
        self.assertEqual(manifest["world"], {
            "artSize": [640, 360],
            "renderScale": 2,
            "cssSize": [1280, 720],
            "canvasRendering": "pixelated",
        })
        self.assertEqual(manifest["colors"]["gold"], "#e8ba66")
        self.assertEqual(manifest["colors"]["teamBlue"], "#81c8cb")
        self.assertEqual(manifest["colors"]["teamRed"], "#e99981")

    def test_fonts_are_vendored_with_license(self):
        manifest = load_json(UI / "manifest.json")
        css = (UI / "fonts.css").read_text(encoding="utf-8")
        for name in ("body", "heading"):
            spec = manifest["fonts"][name]
            self.assertTrue(spec["family"] in ("VT323", "Tiny5"))
            for rel in spec["files"].values():
                path = ROOT / rel
                self.assertTrue(path.exists(), rel)
                self.assertGreater(path.stat().st_size, 0, rel)
                self.assertIn(Path(rel).name, css)
            license_path = ROOT / spec["license"]
            self.assertTrue(license_path.exists())
            self.assertIn("SIL OPEN FONT LICENSE", license_path.read_text(encoding="utf-8"))
        self.assertIn("font-family: 'VT323'", css)
        self.assertIn("font-family: 'Tiny5'", css)
        self.assertIn("U+1EA0-1EF9", css)

    def test_icon_registry_is_planned_and_unique(self):
        manifest = load_json(UI / "manifest.json")
        keys = [icon["key"] for icon in manifest["icons"]]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertGreaterEqual(len(keys), 35)
        self.assertTrue(all(icon["label"] for icon in manifest["icons"]))
        self.assertTrue(all(icon["status"] == "planned" for icon in manifest["icons"]))
        self.assertTrue(all("file" not in icon for icon in manifest["icons"]))
        for key in (
            "resource.gold",
            "order.attack",
            "unit.shield",
            "state.lowhp",
            "result.victory",
            "cursor.invalid",
        ):
            self.assertIn(key, keys)

    def test_screen_scope_and_result_art(self):
        manifest = load_json(UI / "manifest.json")
        self.assertEqual(set(manifest["screens"]), {"battle", "pause", "result"})
        self.assertIn("scoreboard", manifest["screens"]["battle"]["regions"])
        self.assertTrue(manifest["screens"]["pause"]["modal"])
        self.assertEqual(manifest["screens"]["result"]["art"], "result_pale_bastion")
        self.assertEqual(manifest["resultArt"]["package"], "result_pale_bastion")
        self.assertEqual(manifest["resultArt"]["variants"], ["victory", "defeat", "draw"])
        self.assertIn("12 credit", manifest["resultArt"]["note"])
        for key in ("default", "select", "attack", "defend", "mine", "invalid"):
            self.assertIn(key, manifest["cursors"])

    def test_docs_record_locked_decisions(self):
        ui = (DOCS / "UI.md").read_text(encoding="utf-8")
        asset = (DOCS / "ASSET_PACKAGE.md").read_text(encoding="utf-8")
        for token in (
            "640×360",
            "1280×720",
            "VT323",
            "Tiny5",
            "WOFF2",
            "OFL",
            "1 illustration",
            "3 state overlay",
            "12 credit",
            "object isolation",
            "DPR",
        ):
            self.assertIn(token, ui, token)
        for token in (
            "asset-package.v1",
            "self-contained",
            "extends",
            "inherits",
            "wood_barricade",
            "src/assets.mjs",
            "textSlots",
        ):
            self.assertIn(token, asset, token)

    def test_browser_checklist_covers_pixel_contract(self):
        text = (ROOT / "tests" / "Browser-Checklist.md").read_text(encoding="utf-8")
        for token in ("640×360", "1280×720", "DPR", "VT323", "Tiny5", "touch", "focus"):
            self.assertIn(token, text, token)


if __name__ == "__main__":
    unittest.main()
