"""Wikitext helpers for the Seven Deadly Sins wiki dump (tools/sds/wiki)."""
import json
import os
import re
import unicodedata
import zlib

WIKI = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'wiki')
_cache = {}


def pages():
    if 'p' not in _cache:
        _cache['p'] = json.load(open(os.path.join(WIKI, 'pages.json')))
        _cache['i'] = json.load(open(os.path.join(WIKI, 'infobox.json')))
        _cache['c'] = json.load(open(os.path.join(WIKI, 'cats.json')))
    return _cache['p'], _cache['i'], _cache['c']


def seed(s):
    return zlib.crc32(s.encode())


def fold(s):
    s = unicodedata.normalize('NFKD', s)
    return ''.join(c for c in s if not unicodedata.combining(c))


def slug(title):
    t = fold(title).lower()
    return re.sub(r'[^a-z0-9]+', '_', t).strip('_')


def _kr(s):
    # {{Kr|'''Name'''|kanji|romaji|lit}} -> '''Name'''
    for _ in range(4):
        s = re.sub(r'\{\{\s*[Kk]r\s*\|([^|{}]*(?:\{\{[^{}]*\}\}[^|{}]*)*)\|(?:[^{}]|\{\{[^{}]*\}\})*?\}\}', r'\1', s)
    return s


def strip(s):
    s = _kr(s)
    s = re.sub(r'<ref[^>]*/>', '', s)
    s = re.sub(r'<ref[^>]*>.*?</ref>', '', s, flags=re.S)
    s = re.sub(r'\{\{[Rr]uby\|([^|}]*)\|[^}]*\}\}', r'\1', s)
    s = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', s)
    s = re.sub(r"'''?", '', s)
    s = re.sub(r'<br ?/?>', ', ', s)
    s = re.sub(r'<[^>]+>', '', s)
    for _ in range(4):
        s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    return re.sub(r'\s+', ' ', s).strip(' ,:;*')


def field(f, k):
    v = f.get(k) or ''
    v = re.sub(r'\{\{s\|[^{}]*\}\}', '', v)
    return strip(v)


def section(text, *names, level=2):
    eq = '=' * level
    for n in names:
        m = re.search(r'\n' + eq + r'\s*' + re.escape(n) + r'\s*' + eq + r'\s*\n', text)
        if m:
            nxt = re.search(r'\n' + eq + r'[^=]', text[m.end():])
            return text[m.end(): m.end() + (nxt.start() if nxt else len(text))]
    return ''


SKIP_HEAD = re.compile(r'^(weapons?|equipment|power level|relationships|commandment|items?|other)$', re.I)


def techniques(text, owner=None):
    """[(heading, name, description)] for every bolded bullet in the Abilities sections of a page.
    On a magic's own page, `owner` keeps only that character's techniques (a === Name === subsection
    of another character ends the owner's part)."""
    body = section(text, 'Abilities and Equipment', 'Abilities & Equipment', 'Abilities', 'Powers and Abilities', 'Techniques')
    if owner is not None:
        body = section(text, 'Techniques') or section(text, 'Abilities')
    out, head = [], ''
    mine = True
    for raw in body.split('\n'):
        line = raw.strip()
        hm = re.match(r'^(=+)\s*(.+?)\s*=+$', line)
        if hm:
            head = strip(hm.group(2))
            if owner is not None:
                mine = head.lower() in owner.lower() or owner.lower().split()[0] in head.lower()
            continue
        if owner is not None and not mine:
            continue
        if SKIP_HEAD.match(head or ''):
            continue
        line = _kr(line)
        m = re.match(r"^([*#:;]+)\s*(?:Combined Technique:\s*)?'''+(.+?)'''+\s*(.*)$", line)
        if not m:
            continue
        name = strip(m.group(2)).strip(" '\"")
        name = re.sub(r'^(Combined Technique|Combined Magic|Combined)\s*:\s*', '', name).strip()
        desc = strip(m.group(3)).lstrip(':').strip()
        if not name or len(name) < 3 or len(name) > 44 or name.lower() in (n.lower() for _, n, _ in out):
            continue
        out.append((head, name, desc))
    return out


def magics(f):
    return [x.strip() for x in re.split(r',', field(f, 'abilities') or field(f, 'abiltiy')) if x.strip() and len(x.strip()) < 30]
