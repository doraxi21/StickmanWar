import json, subprocess, sys, pathlib

BASE = pathlib.Path(__file__).resolve().parent
p1 = (BASE / 'prompt_ember_desert.txt').read_text(encoding='utf-8')
p2 = (BASE / 'prompt_frostreach.txt').read_text(encoding='utf-8')


def create(title, prompt):
    cmd = ['dreamina-canvas', 'node', 'create', 'image', '--mode', 't2i', '--model', 'dreamina_gpt_image_2_5_flare', '--prompt', prompt, '--ratio', '16:9', '--resolution', '2K', '--count', '1', '--title', title, '--format', 'json']
    r = subprocess.run(cmd, capture_output=True, text=True)
    sys.stdout.write(r.stdout or r.stderr)
    if r.returncode != 0:
        sys.exit(r.returncode)
    return json.loads(r.stdout)['data']['node']['nodeId']


n1 = create('map_concept_ember_desert', p1)
print('NODE1=' + n1)
n2 = create('map_concept_frostreach', p2)
print('NODE2=' + n2)
