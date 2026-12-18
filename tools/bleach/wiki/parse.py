import json, re
pages=json.load(open('pages.json'))
def strip(s):
    s=re.sub(r'<ref[^>]*/>','',s); s=re.sub(r'<ref[^>]*>.*?</ref>','',s,flags=re.S)
    s=re.sub(r'\{\{Qref[^}]*\}\}','',s)
    s=re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]',r'\1',s)
    s=re.sub(r"'''?",'',s); s=re.sub(r'<br\s*/?>',', ',s); s=re.sub(r'<[^>]+>','',s)
    s=re.sub(r'\{\{[^{}]*\}\}','',s)
    return s.strip(' ,')
def infobox(t):
    m=re.search(r'\{\{Bleach Wiki:Character Template([^\n|]*)',t)
    if not m: return None,{}
    start=m.start(); depth=0; i=start
    while i<len(t):
        if t.startswith('{{',i): depth+=1; i+=2; continue
        if t.startswith('}}',i):
            depth-=1; i+=2
            if depth==0: break
            continue
        i+=1
    body=t[start:i]
    fields={}
    for line in re.split(r'\n\s*\|',body):
        if '=' in line:
            k,v=line.split('=',1); fields[k.strip().lower()]=strip(v)
    return m.group(1).strip(' ()'), fields
out={}
for title,p in pages.items():
    kind,f=infobox(p['text'])
    out[title]={'template':kind,'fields':f,'cats':p['cats']}
json.dump(out,open('infobox.json','w'),indent=1)
import collections
print(collections.Counter(v['template'] for v in out.values()).most_common(40))
keys=collections.Counter(k for v in out.values() for k in v['fields'])
print([k for k,_ in keys.most_common(80)])
for k in ('shikai','bankai','resurrección','vollstandig','fullbring','spirit weapon','schrift','race'):
    print(k, sum(1 for v in out.values() if v['fields'].get(k) and v['fields'][k].lower() not in ('unknown','none','n/a')))
