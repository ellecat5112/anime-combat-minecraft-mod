"""Downloads the DC Database (dc.fandom.com) pages the DC pack is built from.

    python3 fetch.py            -> cats.json, pages.json
    python3 fetch.py resume     -> carries on an interrupted download (pages.part.json)

Every page that uses one of the wiki's infobox templates is fetched with its categories: characters
(every version of every character on every Earth, film, show and game), races, items and weapons,
vehicles, teams, locations and realities. Character articles carry long histories, so only the infobox
fields are kept, without HistoryText/Notes/Trivia (pages.json stays a few hundred MB instead of gigabytes).
"""
import gzip
import json, os, re, sys, time, urllib.parse, urllib.request
API = 'https://dc.fandom.com/api.php'
HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = {'character': 'DC Database:Character Template', 'race': 'DC Database:Race Template', 'item': 'DC Database:Item Template',
             'vehicle': 'DC Database:Vehicle Template', 'team': 'DC Database:Team Template', 'location': 'DC Database:Location Template',
             'reality': 'DC Database:Reality Template'}
DROP = {'HistoryText', 'Notes', 'Trivia', 'Recommended', 'Links', 'Quotation', 'Speaker', 'QuoteSource', 'Relatives', 'Image',
        'Gallery', 'Overview2', 'History'}
CAPS = {'Powers': 14000, 'Abilities': 5000, 'Weaknesses': 2500, 'Equipment': 3000, 'Weapons': 3000, 'Transportation': 1500,
        'Overview': 1500, 'Description': 4000, 'Affiliation': 1500, 'Aliases': 1500, 'Origin': 2000, 'History': 1500}


def get(params):
    params = dict(params, format='json', formatversion=2)
    url = API + '?' + urllib.parse.urlencode(params)
    for i in range(10):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'mod-content-builder/1.0'}), timeout=120) as r:
                return json.load(r)
        except Exception:
            time.sleep(2 + i * 3)
    raise RuntimeError(url)


def embedded(tpl):
    out, cont = [], {}
    while True:
        d = get(dict(action='query', list='embeddedin', eititle=tpl, einamespace=0, eilimit=500, **cont))
        out += [m['title'] for m in d['query']['embeddedin']]
        if 'continue' not in d:
            return out
        cont = {'eicontinue': d['continue']['eicontinue']}


FIELD = re.compile(r'(?m)^\|\s*([A-Za-z0-9_ ]+?)\s*=')


def trim(text):
    """The infobox fields we use, each capped; the template's first line keeps its name."""
    i = text.find('{{DC Database:')
    if i < 0:
        return {'_lead': text[:3000]}
    head = text[i:text.find('\n', i)].strip()
    out = {'_template': head[len('{{DC Database:'):].strip().rstrip('|').strip()}
    marks = [(m.group(1).strip(), m.start(), m.end()) for m in FIELD.finditer(text, i)]
    for k, (name, s, e) in enumerate(marks):
        end = marks[k + 1][1] if k + 1 < len(marks) else len(text)
        if name in DROP:
            continue
        v = text[e:end].strip()
        if v:
            out[name] = v[:CAPS.get(name, 800)]
    return out


def fetch(titles, pages, part):
    todo = [t for t in titles if t not in pages]
    print(len(todo), 'to fetch', flush=True)
    for n, i in enumerate(range(0, len(todo), 25)):
        cont, batch = {}, todo[i:i + 25]
        while True:
            d = get(dict(action='query', prop='revisions|categories', rvprop='content', rvslots='main', cllimit=500,
                         titles='|'.join(batch), **cont))
            for p in d['query']['pages']:
                e = pages.get(p['title'])
                if e is None and 'revisions' in p:
                    e = pages[p['title']] = {'f': trim(p['revisions'][0]['slots']['main']['content']), 'cats': []}
                if e is not None:
                    e['cats'] += [c['title'].split(':', 1)[1] for c in p.get('categories', [])]
            if 'continue' not in d or 'clcontinue' not in d['continue']:
                break
            cont = dict(d['continue'])
        if n % 40 == 0:
            print(len(pages), '/', len(titles), flush=True)
            json.dump(pages, open(part, 'w'), ensure_ascii=False)


if __name__ == '__main__':
    cats_path, part = os.path.join(HERE, 'cats.json'), os.path.join(HERE, 'pages.part.json')
    if sys.argv[1:] == ['resume'] and os.path.exists(cats_path):
        tpls = json.load(open(cats_path))
    else:
        tpls = {k: embedded(t) for k, t in TEMPLATES.items()}
        json.dump(tpls, open(cats_path, 'w'), indent=1, ensure_ascii=False)
    pages = json.load(open(part)) if os.path.exists(part) else {}
    titles = sorted({t for v in tpls.values() for t in v})
    fetch(titles, pages, part)
    with gzip.open(os.path.join(HERE, 'pages.json.gz'), 'wt', encoding='utf-8') as out:   # gzipped: 55 MB of JSON is 8 MB
        json.dump(pages, out, ensure_ascii=False)
    os.remove(part)
    print('done', len(pages))
