"""Wikitext helpers for the Dragon Ball wiki dump (tools/dragonball/wiki)."""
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
    t = fold(title).lower().replace("'", '')
    return re.sub(r'[^a-z0-9]+', '_', t).strip('_')


def _nihongo(s):
    # {{Nihongo|'''Name'''|kanji|romaji|lit}} -> '''Name'''
    for _ in range(4):
        s = re.sub(r'\{\{\s*[Nn]ihongo\s*\|([^|{}]*(?:\{\{[^{}]*\}\}[^|{}]*)*)\|(?:[^{}]|\{\{[^{}]*\}\})*?\}\}', r'\1', s)
    return s


def strip(s):
    s = re.sub(r'\{\{\s*[Bb]\s*\}\}', '', s)
    s = re.sub(r'\{\{\s*[Ww]\|([^|}]*)(?:\|[^}]*)?\}\}', r'\1', s)
    s = _nihongo(s)
    s = re.sub(r'<ref[^>]*/>', '', s)
    s = re.sub(r'<ref[^>]*>.*?</ref>', '', s, flags=re.S)
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'<s>.*?</s>', '', s, flags=re.S)
    s = re.sub(r'\{\{[Rr]uby\|([^|}]*)\|[^}]*\}\}', r'\1', s)
    s = re.sub(r'\[\[(?:File|Image):[^\]]*\]\]', '', s)
    s = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', s)
    s = re.sub(r"'''?", '', s)
    s = re.sub(r'<br ?/?>', ', ', s)
    s = re.sub(r'<[^>]+>', '', s)
    for _ in range(5):
        s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    return re.sub(r'\s+', ' ', s).strip(' ,:;*')


def field(f, k):
    return strip(f.get(k) or '')


def links(v):
    """[[Target|label]] targets in a raw field."""
    return [m.split('#')[0].strip() for m in re.findall(r'\[\[([^|\]]+)', v or '')]


def section(text, *names, level=2):
    eq = '=' * level
    for n in names:
        m = re.search(r'\n' + eq + r'\s*' + re.escape(n) + r'\s*' + eq + r'\s*\n', '\n' + text)
        if m:
            rest = ('\n' + text)[m.end():]
            nxt = re.search(r'\n' + eq + r'[^=]', rest)
            return rest[: nxt.start() if nxt else len(rest)]
    return ''


SKIP_HEAD = re.compile(r'(team combination|combination|joint|weapons?$|equipment|relationship|history|appearance|personality|trivia|reference)', re.I)
GAME_HEAD = re.compile(r'video game|game[- ]only|sbs|joke', re.I)


def literal(raw):
    m = re.search(r'literally meaning\s*"([^"{}|]{2,40})"', raw)
    return m.group(1).strip() if m else None


def techniques(text, owners=None):
    """[(heading, name, description, literal, game)] for every bolded bullet of a page.

    A `=== X's Techniques ===` (or `=== X ===`) heading names whose techniques follow; with `owners`
    (a list of name tokens) only techniques under headings naming one of them, or under no one's
    heading, are kept. Sub-bullets (game variants) are skipped."""
    out, head, who = [], '', None
    seen = set()
    for raw in text.split('\n'):
        line = raw.strip()
        hm = re.match(r'^(=+)\s*(.+?)\s*=+$', line)
        if hm:
            head = strip(hm.group(2))
            lvl = len(hm.group(1))
            m = re.match(r"^(.+?)'s? (?:techniques|moves|attacks)$", head, re.I)
            if m:
                who = m.group(1)
            elif lvl <= 3 and not re.search(r'techni|moves|attack|usage|non-canon|anime|game|awaken|gear|form|style|haki', head, re.I):
                who = head if lvl == 3 else None
            elif lvl <= 2:
                who = None
            continue
        if not line.startswith('*') or line.startswith('**'):
            continue
        if SKIP_HEAD.search(head or ''):
            continue
        if owners is not None and who is not None and not any(o.lower() in who.lower() or who.lower() in o.lower() for o in owners if len(o) > 2):
            continue
        lit = literal(line)
        body = _nihongo(line)
        m = re.match(r"^\*+\s*(?:\{\{[^{}]*\}\}\s*)?'''+(.+?)'''+\s*(.*)$", body)
        if not m:
            continue
        name = strip(m.group(1)).split('"')[0].strip(" '\":")
        desc = strip(m.group(2)).lstrip(':').strip()
        if not name or len(name) < 3 or len(name) > 48 or name.lower() in seen:
            continue
        if re.match(r'^(note|trivia|chapter|episode|one piece)\b', name, re.I):
            continue
        seen.add(name.lower())
        out.append((head, name, desc, lit, bool(GAME_HEAD.search(head or ''))))
    return out


def lead(text, n=400):
    body = re.sub(r'(?s)\{\{(?:Character Infobox|Infobox Technique|Race Infobox2|Faction Infobox|Planet Infobox).*?\n\}\}', '', text)
    body = body.split('\n==')[0]
    body = re.sub(r'(?m)^\{\{.*\}\}\s*$', '', body)
    s = strip(body)
    return s[:n]


def number(s):
    m = re.search(r'([\d][\d,\.]*)', s or '')
    if not m:
        return 0
    try:
        return float(m.group(1).replace(',', ''))
    except ValueError:
        return 0


def users(raw, cited=False):
    """Who a technique's `user` (or `inventor`) field names, in order. The first entry is often bold plain text
    (Vegeta/Future Vegeta) rather than links. With cited=True: (name, has_ref) pairs; a user backed by a
    reference on its line is usually a video game or side-material user."""
    out = []
    for seg in re.split(r'<br ?/?>|\n', raw or ''):
        ref = bool(re.search(r'<ref', seg))
        seg = re.sub(r'(?s)<ref[^>]*>.*?</ref>|<ref[^>]*/>', '', seg)
        ls = [u for u in links(seg) if not u.startswith(('File:', 'w:', 'Category:'))]
        if not ls:
            ls = [x.strip() for x in strip(seg).split('/') if x.strip() and len(x.strip()) < 48]
        for u in ls:
            out.append((u, ref) if cited else u)
    return out


def plain_list(raw):
    """A <br>-separated field as plain strings."""
    raw = re.sub(r'(?s)<ref[^>]*>.*?</ref>|<ref[^>]*/>', '', raw or '')
    return [strip(x) for x in re.split(r'<br ?/?>|\n', raw) if strip(x)]
