import json, time, urllib.request, urllib.parse, os, sys
API='https://bleach.fandom.com/api.php'
def get(params):
    params=dict(params, format='json', formatversion=2)
    url=API+'?'+urllib.parse.urlencode(params)
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent':'mod-content-builder/1.0'}), timeout=60) as r:
                return json.load(r)
        except Exception as e:
            time.sleep(2+i*2)
    raise RuntimeError(url)
def members(cat):
    out=[]; cont={}
    while True:
        d=get(dict(action='query', list='categorymembers', cmtitle=cat, cmlimit=500, cmnamespace=0, **cont))
        out+= [m['title'] for m in d['query']['categorymembers']]
        if 'continue' not in d: break
        cont={'cmcontinue': d['continue']['cmcontinue']}
    return out
if __name__!="__main__": pass
if __name__=="__main__":
  cats={}
  for c in sys.argv[1:]:
    cats[c]=members('Category:'+c)
    print(c, len(cats[c]))
  json.dump(cats, open('cats.json','w'), indent=1)
