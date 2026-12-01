import json, subprocess, sys
nodes = ['node_fsdq4sdhj1','node_dbn31qhbha']
cmd = ['dreamina-canvas','node','run','--node-id',nodes[0],'--node-id',nodes[1],'--format','json']
r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
if r.returncode != 0:
    sys.stdout.write(r.stdout + r.stderr); sys.exit(r.returncode)
data = json.loads(r.stdout)
for it in data['data']['items']:
    print(it['nodeId'], it['submitId'])
