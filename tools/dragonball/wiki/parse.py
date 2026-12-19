"""Pulls the infobox fields out of every page in pages.json -> infobox.json.

Dragon Ball infoboxes: Character Infobox, Race Infobox2, Infobox Technique, Faction Infobox, Planet Infobox.
"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
BOX = re.compile(r'\{\{\s*(Character Infobox|Race Infobox2|Infobox Technique|Faction Infobox|Planet Infobox)\s*[\n|]')


def infobox(text):
    m = BOX.search(text)
    if not m:
        return None, {}
    i, depth = m.start(), 0
    j = i
    while j < len(text):
        if text.startswith('{{', j):
            depth += 1; j += 2; continue
        if text.startswith('}}', j):
            depth -= 1; j += 2
            if depth == 0:
                break
            continue
        j += 1
    body = text[m.end() - 1:j - 2]
    fields, depth, cur, parts, k = {}, 0, '', [], 0
    while k < len(body):
        if body.startswith('{{', k) or body.startswith('[[', k):
            depth += 1; cur += body[k:k + 2]; k += 2; continue
        if body.startswith('}}', k) or body.startswith(']]', k):
            depth -= 1; cur += body[k:k + 2]; k += 2; continue
        if body[k] == '|' and depth == 0:
            parts.append(cur); cur = ''; k += 1; continue
        cur += body[k]; k += 1
    parts.append(cur)
    for p in parts:
        if '=' in p:
            a, b = p.split('=', 1)
            fields[a.strip().lower()] = b.strip()
    return m.group(1), fields


if __name__ == '__main__':
    pages = json.load(open(os.path.join(HERE, 'pages.json')))
    out = {}
    for t, v in pages.items():
        kind, f = infobox(v['text'])
        out[t] = {'template': kind, 'fields': f, 'cats': v['cats']}
    json.dump(out, open(os.path.join(HERE, 'infobox.json'), 'w'), ensure_ascii=False, indent=0)
    import collections
    print(collections.Counter(o['template'] for o in out.values()))
