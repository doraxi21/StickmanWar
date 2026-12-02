"""Lift only the lower playable band of a generated map.

Deterministic, no credits. Used for Sunlit Steppe v2, whose generated lower
band was 153/255 after the late-afternoon prompt. The sky and upper layers are
left untouched; the ground band gets a gentle gamma lift with a soft vertical
blend to avoid a visible seam.
"""

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
ASSETS = ROOT / "assets" / "map_campaign_5_bright_v2"
DEFAULT_INPUT = ASSETS / "raw" / "sunlit_steppe_v2b.png"
DEFAULT_OUTPUT = ASSETS / "sunlit_steppe.png"

GAMMA = 0.82
FEATHER_START = 0.55
FEATHER_END = 0.70


def lift_ground(src: Path, dst: Path) -> None:
    with Image.open(src) as image:
        rgb = np.asarray(image.convert("RGB"), dtype=np.float32) / 255.0
    height = rgb.shape[0]
    lifted = np.power(rgb, GAMMA) * 255.0
    base = rgb * 255.0

    y = np.arange(height, dtype=np.float32)[:, None, None]
    start = height * FEATHER_START
    end = height * FEATHER_END
    weight = np.clip((y - start) / (end - start), 0.0, 1.0)
    mixed = base * (1.0 - weight) + lifted * weight
    dst.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(mixed, 0, 255).astype(np.uint8), "RGB").save(dst)


if __name__ == "__main__":
    lift_ground(DEFAULT_INPUT, DEFAULT_OUTPUT)
    print(DEFAULT_OUTPUT)
