"""Export Frostreach ground overlay: key magenta to transparent, keep bottom ~40% ground."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "drafts" / "ground_overlays" / "source" / "frostreach" / "raw" / "ground.png"
OUT = ROOT / "assets" / "ground_overlays"
NAME = "frostreach_ground"


def key_magenta(img: Image.Image, thr: int = 60) -> Image.Image:
    arr = np.array(img.convert("RGBA"))
    r, g, b = arr[..., 0].astype(np.int16), arr[..., 1].astype(np.int16), arr[..., 2].astype(np.int16)
    mask = (r > 255 - thr) & (b > 255 - thr) & (g < thr)
    arr[mask, 3] = 0
    fringe = (r > 180) & (b > 180) & (g < 120) & (~mask)
    arr[fringe, 3] = 0
    return Image.fromarray(arr, "RGBA")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    img = Image.open(SRC).convert("RGBA")
    out = key_magenta(img)
    arr = np.asarray(out)
    ys, xs = np.nonzero(arr[..., 3] > 0)
    bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None
    ground_rows = int(arr.shape[0] - (ys.min() if len(ys) else arr.shape[0]))
    path = OUT / f"{NAME}.png"
    out.save(path)
    manifest = {
        "schema": "stickman-war.ground_overlay.v1",
        "name": NAME,
        "source_background": "assets/map_concepts/frostreach.png",
        "size": [out.width, out.height],
        "ground_bbox": bbox,
        "ground_height_px": ground_rows,
        "ground_height_ratio": round(ground_rows / out.height, 4),
        "alpha": "keyed-magenta",
        "file": path.name,
    }
    (OUT / f"{NAME}.manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    prov = {
        "schema": "stickman-war.ground_overlay.provenance.v1",
        "name": NAME,
        "image_route": "dreamina-canvas",
        "model": "dreamina_gpt_image_2_5_flare",
        "node_id": "node_dbn31qhbha",
        "submit_id": "714fa80c-3f53-4a5b-944f-b7b3e493bf1f",
        "resource_id": "d8529ada-d7eb-429f-92b4-fbf545507c8c",
        "source_sha256": "2c64b8fe6e30a1ce63dd3267c23000fd58705d61907544d03103021e78be1ea8",
        "credit_cost": 12,
        "postprocess": "magenta keyed to transparent in-project",
    }
    (OUT / f"{NAME}.provenance.json").write_text(json.dumps(prov, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest))


if __name__ == "__main__":
    main()
