import json, os, sys
src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src))
assets = set()
for s in d['sets']:
    for p in s['pieces']:
        if p.pop('model_only', None) is not None:
            assets.add((s['ns'], p['asset']))
os.makedirs(f'{out}/animecombat', exist_ok=True)
json.dump(d, open(f'{out}/animecombat/armor.json', 'w'), indent=2, ensure_ascii=False)
for ns, a in sorted(assets):
    p = f'/tmp/z/j/assets/{ns}/equipment/{a}.json'
    assert not os.path.exists(p), p
    os.makedirs(f'{out}/assets/{ns}/equipment', exist_ok=True)
    json.dump({'layers': {}}, open(f'{out}/assets/{ns}/equipment/{a}.json', 'w'))
print(sorted(assets))
