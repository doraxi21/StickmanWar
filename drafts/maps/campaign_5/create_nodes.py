import json, subprocess, sys, pathlib

BASE = pathlib.Path(__file__).resolve().parent
PROMPTS = [
    ("map_concept_rift_pass", "prompt_03_rift_pass.txt"),
    ("map_concept_sulfur_mire", "prompt_04_sulfur_mire.txt"),
    ("map_concept_elderwood", "prompt_05_elderwood.txt"),
]


def create(title, prompt):
    cmd = ['dreamina-canvas', 'node', 'create', 'image', '--mode', 't2i', '--model', 'dreamina_gpt_image_2_5_flare', '--prompt', prompt, '--ratio', '16:9', '--resolution', '2K', '--count', '1', '--title', title, '--format', 'json']
    r = subprocess.run(cmd, capture_output=True, text=True)
    sys.stdout.write(r.stdout or r.stderr)
    if r.returncode != 0:
        sys.exit(r.returncode)
    return json.loads(r.stdout)['data']['node']['nodeId']


for title, name in PROMPTS:
    prompt = (BASE / name).read_text(encoding='utf-8')
    print(f'{title}={create(title, prompt)}')
