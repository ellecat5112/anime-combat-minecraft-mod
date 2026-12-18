"""Downloads the Code Geass wiki (codegeass.fandom.com) pages the pack is built from.

    python3 fetch.py            -> cats.json, pages.json (wikitext of every page in the categories)
"""
import json, time, urllib.request, urllib.parse, os
API = 'https://codegeass.fandom.com/api.php'
HERE = os.path.dirname(os.path.abspath(__file__))
CATS = ['Characters', 'Geass User', 'Code of Immortality', 'Geass Directorate', 'Knightmare Frames', 'Knight Giga Fortress',
        'Vehicles', 'Ships', 'Technology', 'Black Knight Vehicles', 'Britannian Vehicles', 'Chinese Vehicles', 'Europian Vehicles',
        'Zilkhstani Vehicles', 'Neo Britannian Vehicles', 'Knights of the Round', 'Glinda Knights', 'Glaston Knights',
        'Four Holy Swords', 'Seven Shining Stars', 'Britannian Knights', 'Britannian Military', 'The Black Knights',
        'Imperial Family', 'Japan Liberation Front', 'Kyoto House', 'Chinese Federation', 'High Eunuchs', 'Europia United',
        'WZERO', 'Kingdom of Zilkhstan', 'Ashford Academy', 'Purist Faction', 'Antagonists', 'Protagonists', 'Nobles',
        'Scientist', 'Neo Britannia', 'Peace Mark', 'Nameless Mercenaries', 'Sumeragi Clan', 'Holy Britannian Empire',
        'United Federation of Nations', 'Deceased Characters', 'Terminology', 'Organizations', 'Locations', 'Einberg']


def get(params):
    params = dict(params, format='json', formatversion=2)
    url = API + '?' + urllib.parse.urlencode(params)
    for i in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'mod-content-builder/1.0'}), timeout=60) as r:
                return json.load(r)
        except Exception:
            time.sleep(2 + i * 2)
    raise RuntimeError(url)


def members(cat):
    out, cont = [], {}
    while True:
        d = get(dict(action='query', list='categorymembers', cmtitle='Category:' + cat, cmlimit=500, cmnamespace=0, **cont))
        out += [m['title'] for m in d['query']['categorymembers']]
        if 'continue' not in d:
            return out
        cont = {'cmcontinue': d['continue']['cmcontinue']}


if __name__ == '__main__':
    cats = {c: members(c) for c in CATS}
    json.dump(cats, open(os.path.join(HERE, 'cats.json'), 'w'), indent=1, ensure_ascii=False)
    titles = sorted({t for v in cats.values() for t in v})
    pages = {}
    for i in range(0, len(titles), 40):
        d = get(dict(action='query', prop='revisions|categories', rvprop='content', rvslots='main', cllimit=500,
                     titles='|'.join(titles[i:i + 40]), redirects=1))
        for p in d['query']['pages']:
            if 'revisions' not in p:
                continue
            pages[p['title']] = {'text': p['revisions'][0]['slots']['main']['content'],
                                 'cats': [c['title'].split(':', 1)[1] for c in p.get('categories', [])]}
        print(len(pages), '/', len(titles))
    json.dump(pages, open(os.path.join(HERE, 'pages.json'), 'w'), ensure_ascii=False)
