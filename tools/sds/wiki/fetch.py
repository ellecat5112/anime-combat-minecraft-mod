"""Downloads the Seven Deadly Sins wiki (nanatsu-no-taizai.fandom.com) pages the pack is built from.

    python3 fetch.py            -> cats.json, pages.json (wikitext of every page in the categories)
"""
import json, time, urllib.request, urllib.parse, os
API = 'https://nanatsu-no-taizai.fandom.com/api.php'
HERE = os.path.dirname(os.path.abspath(__file__))
CATS = ['Characters', 'Creatures', 'Demonic Beasts', 'Purgatory Creature', 'Animals', 'Weapons', 'Sacred Treasures',
        'Fairy Weapons', "Merlin's Magic Items", 'Objects', 'Magical Powers', 'Ten Commandments', 'Seven Deadly Sins',
        'Holy Knights', 'Four Archangels', 'Goddess', 'Demons', 'Fairies', 'Giants', 'Druids', 'Vampires', 'Hybrids',
        'Humans', 'Knights', 'Celestials', 'Beastmen', 'Gods', 'Chaos Being', 'Six Knights of Black', 'Six Knights of Darkness',
        'Pleiades of the Azure Sky', 'Weird Fangs', 'Dawn Roar', 'Four Evils', 'Seven Catastrophes', 'Royal Family', 'Mages',
        'Fusions', 'Unknown Race', 'Four Knights of the Apocalypse\'s Characters', 'Ragnarok Characters', 'Antagonists',
        'Holy Knight Apprentices', 'Female Characters', 'Male Characters', 'Deceased Characters', 'Main Characters',
        'Destruction-Type Powers', 'Enchantment-Type Powers', 'Shifting-Type Powers', 'Mental-Type Powers',
        'Deception-Type Powers', 'Stealth-Type Powers', 'Video Game Characters', 'Reincarnated', 'Rulers', 'Clans']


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
