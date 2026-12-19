"""Pulls the infobox fields out of every page in pages.json -> infobox.json.gz (committed; pages.json is not).

Marvel Database infoboxes: Character, Item, Race, Team, Organization, Vehicle, Location and Reality templates.
Only the fields the generator reads are kept, so the committed snapshot stays small.
"""
import gzip, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
BOX = re.compile(r'\{\{\s*Marvel Database:\s*(\w+) Template\s*[\n|]')
KEEP = {'name', 'currentalias', 'codenames', 'aliases', 'affiliation', 'universe', 'reality', 'baseofoperations', 'gender', 'height',
        'weight', 'eyes', 'hair', 'unusualfeatures', 'skin', 'origin', 'race', 'species', 'identity', 'alignment', 'occupation',
        'powers', 'abilities', 'strength', 'weaknesses', 'equipment', 'transportation', 'weapons', 'type', 'currentowner', 'owners',
        'bodytype', 'avgheight', 'overview', 'description', 'placeofbirth', 'citizenship', 'status', 'first', 'dimensions', 'features',
        'model', 'manufacturer', 'location', 'dimension', 'galaxy', 'planet', 'city', 'country', 'characteristics', 'traits', 'physiology',
        'habitat', 'image', 'creators', 'marital', 'leaders', 'headquarters', 'hq', 'range', 'speed'}


def infobox(text):
    m = BOX.search(text)
    if not m:
        return None, {}
    body = text[m.end() - 1:]
    fields, depth, cur, parts, k = {}, 0, '', [], 0
    while k < len(body):
        if body.startswith('{{', k) or body.startswith('[[', k):
            depth += 1; cur += body[k:k + 2]; k += 2; continue
        if body.startswith('}}', k) or body.startswith(']]', k):
            depth -= 1; cur += body[k:k + 2]; k += 2
            continue
        if body[k] == '|' and depth <= 0:
            parts.append(cur); cur = ''; k += 1; continue
        cur += body[k]; k += 1
    parts.append(cur)
    for p in parts:
        if '=' in p:
            a, b = p.split('=', 1)
            a = a.strip().lower()
            if re.sub(r'\d+$', '', a) in KEEP and b.strip():
                fields[a] = b.strip()
    # sections written after the template
    for sm in re.finditer(r'(?m)^==+\s*(Powers|Abilities|Weaknesses|Equipment|Weapons|Paraphernalia|Transportation)[^=\n]*==+\s*\n', text):
        key = sm.group(1).lower()
        if key == 'paraphernalia':
            key = 'equipment'
        rest = text[sm.end():].split('\n==')[0]
        if rest.strip():
            fields[key] = (fields.get(key, '') + '\n' + rest).strip()
    return m.group(1), fields


if __name__ == '__main__':
    pages = json.load(open(os.path.join(HERE, 'pages.json')))
    out = {}
    for t, v in pages.items():
        kind, f = infobox(v['text'])
        out[t] = {'t': kind, 'f': f, 'c': v['cats']}
    with gzip.open(os.path.join(HERE, 'infobox.json.gz'), 'wt', encoding='utf-8') as g:
        json.dump(out, g, ensure_ascii=False, separators=(',', ':'))
    import collections
    print(collections.Counter(o['t'] for o in out.values()))
