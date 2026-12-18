import json, sys
sys.path.insert(0,'.')
from fetch import get
cats=json.load(open('cats.json'))
titles=sorted(set(t for c in ('Characters','Shinigami','Arrancar','Quincy','Hollow','Fullbringer','Visored','Espada','Sternritter','Adjuchas','Gillian','Vasto Lorde','Bount','Royal Guard','Gotei_13') for t in cats[c] if '/' not in t))
print(len(titles))
pages={}
for i in range(0,len(titles),40):
    d=get(dict(action='query', prop='revisions|categories', rvprop='content', rvslots='main', cllimit=500, titles='|'.join(titles[i:i+40]), redirects=1))
    for p in d['query']['pages']:
        if 'revisions' in p:
            pages[p['title']]={'text':p['revisions'][0]['slots']['main']['content'],'cats':[c['title'][9:] for c in p.get('categories',[])]}
json.dump(pages, open('pages.json','w'))
print(len(pages), sum(len(p['text']) for p in pages.values()))
