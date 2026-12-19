"""Wikitext helpers for the DC Database dump (tools/dc/wiki/pages.json).

pages.json maps a page title to {'f': infobox fields, 'cats': categories}. Character pages keep only
their infobox fields (Powers, Abilities, Weaknesses, Equipment, Weapons, Transportation and the rest),
not their histories.
"""
import gzip
import json
import os
import re
import unicodedata
import zlib

WIKI = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'wiki')
_cache = {}


def pages():
    if 'p' not in _cache:
        path = os.path.join(WIKI, 'pages.json')
        p = json.load(open(path) if os.path.exists(path) else gzip.open(path + '.gz', 'rt', encoding='utf-8'))
        for v in p.values():
            _inline(v['f'])
        _cache['p'] = p
        _cache['c'] = json.load(open(os.path.join(WIKI, 'cats.json')))
    return _cache['p'], _cache['c']


def _split_top(s):
    """Split on | that is not inside {{ }} or [[ ]]."""
    out, depth, cur = [], 0, []
    i = 0
    while i < len(s):
        two = s[i:i + 2]
        if two in ('{{', '[['):
            depth += 1
            cur.append(two)
            i += 2
            continue
        if two in ('}}', ']]'):
            depth = max(0, depth - 1)
            cur.append(two)
            i += 2
            continue
        if s[i] == '|' and depth == 0:
            out.append(''.join(cur))
            cur = []
        else:
            cur.append(s[i])
        i += 1
    out.append(''.join(cur))
    return out


def _inline(f):
    """Pages that write the whole infobox on one line: {{DC Database:Character Template|MainAlias=X|Gender=Male...}}"""
    t = f.get('_template', '')
    if '|' not in t:
        return
    parts = _split_top(t)
    f['_template'] = parts[0].strip()
    for part in parts[1:]:
        if '=' in part:
            k, v = part.split('=', 1)
            k = k.strip()
            if k and k not in f and v.strip():
                f[k] = v.strip().rstrip('}').strip()


def seed(s):
    return zlib.crc32(s.encode())


def fold(s):
    s = unicodedata.normalize('NFKD', s)
    return ''.join(c for c in s if not unicodedata.combining(c))


def slug(title):
    t = fold(title).lower().replace("'", '').replace('&', ' and ')
    return re.sub(r'[^a-z0-9]+', '_', t).strip('_')


def strip(s):
    s = s or ''
    s = re.sub(r'<ref[^>]*/>', '', s)
    s = re.sub(r'<ref[^>]*>.*?</ref>', '', s, flags=re.S)
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'<s>.*?</s>', '', s, flags=re.S)
    s = re.sub(r'\{\{\s*(?:[Cc]|[Cc]itation|[Cc]ite)\s*\|[^{}]*\}\}', '', s)
    s = re.sub(r'\{\{\s*[Ww]\|([^|}]*)(?:\|[^}]*)?\}\}', r'\1', s)
    s = re.sub(r'\{\{\s*[Ff]ormerly\s*\}\}', 'Formerly ', s)
    s = re.sub(r'\[\[(?:File|Image|Category):[^\]]*\]\]', '', s)
    s = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', s)
    s = re.sub(r'\[https?://\S+\s([^\]]*)\]', r'\1', s)
    s = re.sub(r"'''?", '', s)
    s = re.sub(r'<br ?/?>', ', ', s)
    s = re.sub(r'<[^>]+>', '', s)
    for _ in range(5):
        # a power template keeps its display name: {{Flight}} -> Flight, {{Energy Projection|Heat Vision}} -> Heat Vision
        s = re.sub(r'\{\{([^{}|]*)\|([^{}|=]*)(?:\|[^{}]*)?\}\}', r'\2', s)
        s = re.sub(r'\{\{([^{}|]*)\}\}', r'\1', s)
    return re.sub(r'\s+', ' ', s).strip(' ,:;*')


def field(f, k):
    return strip(f.get(k) or '')


def links(v):
    """[[Target|label]] targets in a raw field."""
    return [m.split('#')[0].strip() for m in re.findall(r'\[\[([^|\]]+)', v or '')]


NOT_POWER = {'Formerly', 'TVE', 'Citation', 'Image', 'C', 'Cite', 'Main', 'Clear', 'Quote', 'Navbox', 'Recommended', 'Chronology', 'Ref',
             'See also', 'Spoiler', 'Note', 'Fact', 'W', 'Reflist', 'Wp', 'Wikipedia', 'Tooltip', 'Abbr', 'Comment'}


def power_list(raw):
    """[(level, template or None, name, description, former)] for every bullet of a Powers / Abilities field.

    `* {{Energy Projection|Heat Vision}}: Superman's eyes...` -> (1, 'Energy Projection', 'Heat Vision', 'Superman's eyes...', False).
    A bullet under a 'Formerly' heading (or that says so) is flagged as a former power."""
    out, former = [], False
    for line in (raw or '').split('\n'):
        t = line.strip()
        if re.match(r"^'''?\s*formerly|^\{\{\s*formerly", t, re.I) or re.match(r'^[;:]?\s*formerly', t, re.I):
            former = True
            continue
        if re.match(r'^(\'\'\'|;|=)', t) and not t.startswith('*'):
            former = bool(re.search(r'formerly|former', t, re.I))
            continue
        m = re.match(r'^(\*+)\s*(.*)$', t)
        if not m:
            continue
        level, body = len(m.group(1)), m.group(2)
        this_former = former or bool(re.match(r'\{\{\s*formerly\s*\}\}', body, re.I))
        body = re.sub(r'^\{\{\s*formerly\s*\}\}\s*', '', body, flags=re.I)
        tm = re.match(r'^\{\{\s*([^{}|]+?)\s*(?:\|([^{}|=]*))?(?:\|[^{}]*)?\}\}\s*:?\s*(.*)$', body)
        if tm and tm.group(1).strip() not in NOT_POWER:
            tpl = tm.group(1).strip()
            name = strip(tm.group(2) or '') or tpl
            out.append((level, tpl, name[:48], strip(tm.group(3))[:400], this_former))
            continue
        bm = re.match(r"^'''(.+?)'''\s*:?\s*(.*)$", body)
        if bm:
            out.append((level, None, strip(bm.group(1))[:48], strip(bm.group(2))[:400], this_former))
    return out


def number(s):
    m = re.search(r'([\d][\d,\.]*)', s or '')
    if not m:
        return 0
    try:
        return float(m.group(1).replace(',', ''))
    except ValueError:
        return 0


def height_cm(s):
    """'6\\'3"' or '191 cm' or '1.91 m' -> centimetres (0 if unknown)."""
    s = strip(s or '')
    m = re.search(r"(\d+)\s*['′]\s*(\d+(?:\.\d+)?)?", s)
    if m:
        return int(m.group(1)) * 30.48 + float(m.group(2) or 0) * 2.54
    m = re.search(r'(\d+(?:\.\d+)?)\s*cm', s)
    if m:
        return float(m.group(1))
    m = re.search(r'(\d+(?:\.\d+)?)\s*m\b', s)
    if m:
        return float(m.group(1)) * 100
    m = re.search(r'(\d+(?:\.\d+)?)\s*(?:feet|ft)', s)
    if m:
        return float(m.group(1)) * 30.48
    return 0


def universe(f):
    """The reality a page belongs to: 'Prime Earth', 'Earth-Two', 'DC Extended Universe'..."""
    u = strip(f.get('Universe') or f.get('Reality') or '')
    return u.split(';')[0].split(',')[0].strip()[:60]


def title_universe(title):
    m = re.search(r'\(([^()]*)\)\s*$', title)
    return m.group(1) if m else ''
