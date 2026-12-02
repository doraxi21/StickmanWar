"""Create and run the wood_barricade master still on the Dreamina canvas."""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys

BASE = pathlib.Path(__file__).resolve().parent
PROMPT = (BASE / "prompt" / "prompt.txt").read_text(encoding="utf-8")
TITLE = "prop_wood_barricade"
MODEL = "dreamina_gpt_image_2_5_flare"


def main() -> None:
    cmd = [
        "dreamina-canvas",
        "node",
        "create",
        "image",
        "--mode",
        "t2i",
        "--model",
        MODEL,
        "--prompt",
        PROMPT,
        "--ratio",
        "1:1",
        "--resolution",
        "2K",
        "--count",
        "1",
        "--title",
        TITLE,
        "--run",
        "--wait",
        "--timeout",
        "10m",
        "--format",
        "json",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    sys.stdout.write(result.stdout or result.stderr)
    if result.returncode != 0:
        sys.exit(result.returncode)
    data = json.loads(result.stdout)
    node = data["data"]["node"]
    print(f"node={node['nodeId']} submit={data['data'].get('submission', {}).get('submitId')}")


if __name__ == "__main__":
    main()
