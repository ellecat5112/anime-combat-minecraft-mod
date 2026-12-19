"""Downloads the Dragon Ball wiki (dragonball.fandom.com) pages the pack is built from.

    python3 fetch.py            -> cats.json, pages.json

Every page that uses one of the wiki's infoboxes (Character Infobox, Race Infobox2, Infobox Technique, Faction
Infobox, Planet Infobox) is fetched with its categories: every character of every continuity (manga, Z, GT, Super,
Daima, Heroes, films, games, Xeno, Fusions, Dragon Ball Evolution...), every race, every technique, transformation
and item. Articles are trimmed to the infobox, lead and the sections about powers, forms and equipment.
"""
import json, time, urllib.request, urllib.parse, os, re
API = 'https://dragonball.fandom.com/api.php'
HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = ['Character Infobox', 'Race Infobox2', 'Infobox Technique', 'Faction Infobox', 'Planet Infobox']
KEEP = re.compile(r'(abilit|power|techni|transform|form|weapon|equipment|item|attack|strength|biology|overview|'
                  r'appearance|usage|variat|fusion|state|level|grade|stage|move|stat)', re.I)


def get(params):
    params = dict(params, format='json', formatversion=2)
    url = API + '?' + urllib.parse.urlencode(params)
    for i in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'mod-content-builder/1.0'}), timeout=90) as r:
                return json.load(r)
        except Exception:
            time.sleep(2 + i * 3)
    raise RuntimeError(url)


def embedded(tpl):
    out, cont = [], {}
    while True:
        d = get(dict(action='query', list='embeddedin', eititle='Template:' + tpl, einamespace=0, eilimit=500, **cont))
        out += [m['title'] for m in d['query']['embeddedin']]
        if 'continue' not in d:
            return out
        cont = {'eicontinue': d['continue']['eicontinue']}


def trim(text):
    parts = re.split(r'(?m)^(==+[^=\n].*?==+)\s*$', text)
    out = [parts[0][:16000]]
    for i in range(1, len(parts) - 1, 2):
        head, body = parts[i], parts[i + 1]
        if KEEP.search(head):
            out.append(head + '\n' + body[:12000])
    return '\n'.join(out)[:60000]


if __name__ == '__main__':
    tpls = {t: embedded(t) for t in TEMPLATES}
    json.dump(tpls, open(os.path.join(HERE, 'cats.json'), 'w'), indent=1, ensure_ascii=False)
    titles = sorted({t for v in tpls.values() for t in v})
    print(len(titles), 'pages', {k: len(v) for k, v in tpls.items()}, flush=True)
    pages = {}
    for i in range(0, len(titles), 25):
        cont, batch = {}, titles[i:i + 25]
        while True:
            d = get(dict(action='query', prop='revisions|categories', rvprop='content', rvslots='main', cllimit=500,
                         titles='|'.join(batch), **cont))
            for p in d['query']['pages']:
                e = pages.get(p['title'])
                if e is None and 'revisions' in p:
                    e = pages[p['title']] = {'text': trim(p['revisions'][0]['slots']['main']['content']), 'cats': []}
                if e is not None:
                    e['cats'] += [c['title'].split(':', 1)[1] for c in p.get('categories', [])]
            if 'continue' not in d or 'clcontinue' not in d['continue']:
                break
            cont = {k: v for k, v in d['continue'].items()}
        if i % 500 == 0:
            print(len(pages), '/', len(titles), flush=True)
    json.dump(pages, open(os.path.join(HERE, 'pages.json'), 'w'), ensure_ascii=False)
    print('done', len(pages))
