"""Downloads the One Piece wiki (onepiece.fandom.com) pages the pack is built from.

    python3 fetch.py            -> cats.json, pages.json

Every page that uses an infobox template (characters, Devil Fruits, crews, fighting styles, ships, weapons) is
fetched with its categories. One Piece articles are huge, so only the infobox and the abilities / weapons /
transformation sections are kept (pages.json stays a few tens of MB instead of several hundred).
"""
import json, time, urllib.request, urllib.parse, os, re
API = 'https://onepiece.fandom.com/api.php'
HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = ['Char Box', 'Devil Fruit Box', 'Crew Box', 'Fighting Style Box', 'Ship Box', 'Weapon Box']
KEEP = re.compile(r'(abilit|power|haki|devil fruit|weapon|sword|technique|attack|transform|form|gear|combat|fighting|'
                  r'strength|physical|marksman|equipment|appearance|armament|feature|usage|strength)', re.I)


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
    """Infobox + lead + the sections about abilities, weapons and forms (each capped)."""
    parts = re.split(r'(?m)^(==+[^=\n].*?==+)\s*$', text)
    out = [parts[0][:20000]]
    for i in range(1, len(parts) - 1, 2):
        head, body = parts[i], parts[i + 1]
        if KEEP.search(head):
            out.append(head + '\n' + body[:40000])
    return '\n'.join(out)


def allpages(ns):
    out, cont = [], {}
    while True:
        d = get(dict(action='query', list='allpages', apnamespace=ns, aplimit=500, **cont))
        out += [m['title'] for m in d['query']['allpages']]
        if 'continue' not in d:
            return out
        cont = {'apcontinue': d['continue']['apcontinue']}


def fetch_raw(titles, keep):
    """title -> kept text, 25 at a time"""
    out = {}
    for i in range(0, len(titles), 25):
        d = get(dict(action='query', prop='revisions', rvprop='content', rvslots='main', titles='|'.join(titles[i:i + 25])))
        for p in d['query']['pages']:
            if 'revisions' in p:
                out[p['title']] = keep(p['revisions'][0]['slots']['main']['content'])
    return out


SUB = re.compile(r'/(Abilities and Powers|Techniques|Moves|.*Techniques|Team Combinations)$')


def char_box(text):
    i = text.find('{{Char Box')
    return text[i:i + 12000] if i >= 0 else ''


def extras(pages):
    """Second pass: tabbed articles keep their infobox in Template:<Name> Tabs Top and their abilities on
    <Name>/Abilities and Powers; Devil Fruits and fighting styles list their techniques on subpages."""
    main = allpages(0)
    tabs = [t for t in allpages(10) if t.endswith(' Tabs Top')]
    roots = set(pages)
    subs = [t for t in main if '/' in t and t.split('/', 1)[0] in roots and SUB.search(t)]
    print(len(tabs), 'tab templates,', len(subs), 'subpages', flush=True)
    for t, v in fetch_raw(tabs, char_box).items():
        root = t.split(':', 1)[1][:-len(' Tabs Top')]
        if root in pages and v:
            pages[root]['text'] = v + '\n' + pages[root]['text']
    for t, v in fetch_raw(subs, lambda x: x[:60000]).items():
        root = t.split('/', 1)[0]
        pages[root].setdefault('sub', {})[t.split('/', 1)[1]] = v


if __name__ == '__main__':
    import sys
    if sys.argv[1:] == ['extras']:
        pages = json.load(open(os.path.join(HERE, 'pages.json')))
        extras(pages)
        json.dump(pages, open(os.path.join(HERE, 'pages.json'), 'w'), ensure_ascii=False)
        raise SystemExit
    tpls = {t: embedded(t) for t in TEMPLATES}
    json.dump(tpls, open(os.path.join(HERE, 'cats.json'), 'w'), indent=1, ensure_ascii=False)
    titles = sorted({t for v in tpls.values() for t in v})
    print(len(titles), 'pages')
    pages = {}
    for i in range(0, len(titles), 25):
        cont, batch = {}, titles[i:i + 25]
        while True:
            d = get(dict(action='query', prop='revisions|categories', rvprop='content', rvslots='main', cllimit=500,
                         titles='|'.join(batch), redirects=1, **cont))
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
    extras(pages)
    json.dump(pages, open(os.path.join(HERE, 'pages.json'), 'w'), ensure_ascii=False)
    print('done', len(pages))
