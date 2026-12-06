import json
import pathlib
import subprocess
import sys

BASE = pathlib.Path(__file__).resolve().parent
PROMPTS = [
    ("map_concept_pale_bastion_v2", "prompt_01_pale_bastion.txt"),
    ("map_concept_pale_marsh_v2", "prompt_02_pale_marsh.txt"),
    ("map_concept_sunlit_steppe_v2", "prompt_03_sunlit_steppe.txt"),
]


def create(title, prompt):
    cmd = [
        "dreamina-canvas",
        "node",
        "create",
        "image",
        "--mode",
        "t2i",
        "--model",
        "dreamina_gpt_image_2_5_flare",
        "--prompt",
        prompt,
        "--ratio",
        "16:9",
        "--resolution",
        "2K",
        "--count",
        "1",
        "--title",
        title,
        "--format",
        "json",
    ]
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    sys.stdout.write(result.stdout or result.stderr)
    if result.returncode != 0:
        sys.exit(result.returncode)
    return json.loads(result.stdout)["data"]["node"]["nodeId"]


for title, name in PROMPTS:
    prompt = (BASE / name).read_text(encoding="utf-8")
    print(f"{title}={create(title, prompt)}")
