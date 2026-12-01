import json, subprocess, sys, pathlib
base = pathlib.Path('drafts')
items = [
 ('ground_overlay_ember_desert', 'Ember Desert ground overlay'),
 ('ground_overlay_frostreach', 'Frostreach ground overlay'),
]
ids = {}
for folder, title in items:
    prompt = (base/folder/'prompt.txt').read_text(encoding='utf-8')
    cmd = ['dreamina-canvas','node','create','image','--mode','t2i','--model','dreamina_gpt_image_2_5_flare','--prompt',prompt,'--ratio','16:9','--resolution','2K','--count','1','--title',title,'--format','json']
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        sys.stdout.write(r.stdout + r.stderr)
        sys.exit(r.returncode)
    data = json.loads(r.stdout)
    nid = data['data']['node']['nodeId']
    ids[folder] = nid
    print(folder, nid)
# quote
cmd = ['dreamina-canvas','node','quote','--node-id',ids['ground_overlay_ember_desert'],'--node-id',ids['ground_overlay_frostreach'],'--format','json']
r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
sys.stdout.write(r.stdout or r.stderr)
