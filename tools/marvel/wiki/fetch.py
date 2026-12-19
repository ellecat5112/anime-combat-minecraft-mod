"""Downloads the Marvel Database (marvel.fandom.com) pages the Marvel pack is built from.

    python3 fetch.py            -> cats.json, pages.json   (resumable: progress kept in pages.partial.json)

Every page in the main namespace that uses one of the Marvel Database infobox templates (characters of every
reality, items, races, teams, vehicles, locations) is fetched. Marvel Database keeps powers, abilities,
equipment and weapons inside the infobox, so only the template call is kept (fields capped) plus the
Powers/Abilities/Weaknesses/Equipment sections when an article writes them out after the template.
"""
import json, time, urllib.request, urllib.parse, os, re, sys
from concurrent.futures import ThreadPoolExecutor
API = 'https://marvel.fandom.com/api.php'
HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = ['Character', 'Item', 'Race', 'Team', 'Organization', 'Vehicle', 'Location', 'Reality']
KEEP_FIELDS = re.compile(r'^\|\s*(Image|Name|CurrentAlias|Codenames|Aliases|Affiliation|Relatives|Universe|Reality|BaseOfOperations|'
                         r'Gender|Height|Weight|Eyes|Hair|UnusualFeatures|Skin|Origin|Race|Species|Identity|Alignment|Citizenship|'
                         r'Occupation|Creators|First|Powers|Abilities|Strength|Weaknesses|Equipment|Transportation|Weapons|Notes|'
                         r'Trivia|Type|Model|Manufacturer|Owners|CurrentOwner|PreviousOwners|Creator|Leaders|CurrentMembers|'
                         r'FormerMembers|Enemies|Allies|Location|Dimension|Galaxy|StarSystem|Planet|Country|City|Residents|'
                         r'BodyType|AvgHeight|AvgWeight|Habitat|Gravity|Atmosphere|Population|Status|Overview|Description|'
                         r'Features|Agent|Debut|PowerGrid\w*|Origin\w*|Place\w*|Marital|Characteristics|Traits|Members|'
                         r'Physiology|HQ|Headquarters|Range|Speed|Dimensions|Composition|Location)\w*\s*=', re.I)


def get(params):
    params = dict(params, format='json', formatversion=2)
    data = urllib.parse.urlencode(params).encode()
    for i in range(10):
        try:
            req = urllib.request.Request(API, data=data, headers={'User-Agent': 'mod-content-builder/1.0'})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception as e:
            time.sleep(2 + i * 4)
    raise RuntimeError(params.get('titles', params)[:200])


def embedded(tpl):
    out, cont = [], {}
    while True:
        d = get(dict(action='query', list='embeddedin', eititle='Marvel Database:' + tpl + ' Template', einamespace=0,
                     eilimit=500, **cont))
        out += [m['title'] for m in d['query']['embeddedin']]
        if 'continue' not in d:
            return out
        cont = {'eicontinue': d['continue']['eicontinue']}


def template_call(text):
    i = text.find('{{Marvel Database:')
    if i < 0:
        return ''
    depth, j = 0, i
    while j < len(text) - 1:
        if text.startswith('{{', j):
            depth += 1; j += 2; continue
        if text.startswith('}}', j):
            depth -= 1; j += 2
            if depth == 0:
                break
            continue
        j += 1
    return text[i:j]


def trim(text):
    call = template_call(text)
    # keep only the fields the generator reads (each capped), drop references
    call = re.sub(r'<ref[^>/]*/>|<ref[^>]*>.*?</ref>', '', call, flags=re.S)
    call = re.sub(r'\{\{r\|[^{}]*\}\}', '', call)
    parts = re.split(r'(?m)^(?=\|\s*\w+\s*=)', call)
    out = [parts[0].split('\n')[0]]
    for p in parts[1:]:
        m = KEEP_FIELDS.match(p)
        if m:
            k = m.group(1).lower()
            cap = 3500 if k in ('powers', 'abilities', 'weapons', 'equipment', 'weaknesses', 'strength') else \
                600 if k in ('overview', 'description', 'notes', 'trivia', 'affiliation', 'aliases', 'codenames') else \
                0 if k in ('relatives', 'allies', 'enemies', 'currentmembers', 'formermembers', 'leaders', 'residents',
                           'creators', 'previousowners', 'members') else 400
            if cap:
                out.append(p.strip()[:cap])
    rest = text[len(call):] if call else text
    for m in re.finditer(r'(?m)^(==+\s*(Powers|Abilities|Weaknesses|Equipment|Weapons|Paraphernalia|Transportation)[^=\n]*==+)\s*$', rest):
        out.append(m.group(1) + '\n' + rest[m.end():m.end() + 2500].split('\n==')[0])
    return '\n'.join(out)


def batch(titles):
    res, cont = {}, {}
    while True:
        d = get(dict(action='query', prop='revisions|categories', rvprop='content', rvslots='main', cllimit=500,
                     clshow='!hidden', titles='|'.join(titles), **cont))
        for p in d['query']['pages']:
            e = res.get(p['title'])
            if e is None and 'revisions' in p:
                e = res[p['title']] = {'text': trim(p['revisions'][0]['slots']['main']['content']), 'cats': []}
            if e is not None:
                e['cats'] += [c['title'].split(':', 1)[1] for c in p.get('categories', [])]
        if 'continue' not in d or 'clcontinue' not in d['continue']:
            return res
        cont = dict(d['continue'])


if __name__ == '__main__':
    cp = os.path.join(HERE, 'cats.json')
    if os.path.exists(cp):
        tpls = json.load(open(cp))
    else:
        tpls = {t: embedded(t) for t in TEMPLATES}
        json.dump(tpls, open(cp, 'w'), indent=0, ensure_ascii=False)
    print({k: len(v) for k, v in tpls.items()}, flush=True)
    titles = sorted({t for v in tpls.values() for t in v})
    pp = os.path.join(HERE, 'pages.partial.json')
    pages = json.load(open(pp)) if os.path.exists(pp) else {}
    todo = [t for t in titles if t not in pages]
    chunks = [todo[i:i + 25] for i in range(0, len(todo), 25)]
    print(len(titles), 'pages,', len(todo), 'to fetch', flush=True)
    with ThreadPoolExecutor(int(os.environ.get('THREADS', '6'))) as ex:
        for n, r in enumerate(ex.map(batch, chunks)):
            pages.update(r)
            if n % 100 == 0:
                print(len(pages), '/', len(titles), flush=True)
                json.dump(pages, open(pp, 'w'), ensure_ascii=False)
    json.dump(pages, open(os.path.join(HERE, 'pages.json'), 'w'), ensure_ascii=False)
    if os.path.exists(pp):
        os.remove(pp)
    print('done', len(pages))
