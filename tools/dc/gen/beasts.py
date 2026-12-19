"""Beast forms (Beast Boy's animals, werewolves, monsters) as entity rigs.

Uses the Seven Deadly Sins creature body plans (tools/sds/gen/creatures.py): a Zoan's beast form
picks the plan that fits its model (Kaido's Azure Dragon, Marco's Phoenix, Jack's Mammoth, King's
Pteranodon, Lucci's Leopard...) painted in the fruit's own colours.
"""
import kit  # noqa: F401
import materials as M
from materials import flat, scales, cloth
from creatures import hound, horse, serpent, flier, critter, giant, pig

_made = {}


def mat_for(col, kind='flat'):
    """A material in a fruit's colour, registered on first use (rigs paint from the library; the item atlas is built before)."""
    key = f'fx_{kind}_{col.lstrip("#").lower()}'
    if key not in M.MATERIALS:
        M.MATERIALS[key] = {'flat': lambda c: flat(c, 0.12), 'scales': lambda c: scales(c, c), 'cloth': lambda c: cloth(c)}[kind](col)
    return key


def _dragon(rid, c1, c2, size):
    r, meta = serpent(rid, mat_for(c1, 'scales'), belly=mat_for(c2), segs=10, arms=2, head_horns='bone', eye='eye_yellow', size=size)
    meta['flying'] = True
    return r, meta


PLANS = {
    'dragon': lambda rid, c, s: _dragon(rid, c[0], c[1], 3.0 * s),
    'bird': lambda rid, c, s: flier(rid, mat_for(c[0], 'cloth'), mat_for(c[1], 'cloth'), span=18, size=1.8 * s, tail=mat_for(c[1], 'cloth')),
    'phoenix': lambda rid, c, s: flier(rid, mat_for(c[0], 'cloth'), mat_for(c[1], 'cloth'), span=22, size=2.0 * s, tail=mat_for(c[0], 'cloth'), beak='gold'),
    'serpent': lambda rid, c, s: serpent(rid, mat_for(c[0], 'scales'), belly=mat_for(c[1]), segs=8, eye='eye_yellow', size=2.0 * s),
    'dino': lambda rid, c, s: serpent(rid, mat_for(c[0], 'scales'), belly=mat_for(c[1]), segs=5, legs=4, head_horns='bone', size=2.2 * s),
    'hound': lambda rid, c, s: hound(rid, mat_for(c[0]), mat_for(c[1]), size=1.6 * s, fangs=True),
    'cat': lambda rid, c, s: hound(rid, mat_for(c[0]), mat_for(c[1]), size=1.6 * s, fangs=True, mane=None),
    'elephant': lambda rid, c, s: hound(rid, mat_for(c[0]), mat_for(c[1]), size=3.0 * s, fangs=True),
    'horse': lambda rid, c, s: horse(rid, mat_for(c[0]), mat_for(c[1]), size=1.6 * s),
    'bug': lambda rid, c, s: serpent(rid, mat_for(c[0], 'scales'), segs=4, legs=6, head_horns='claw', size=1.6 * s),
    'critter': lambda rid, c, s: critter(rid, mat_for(c[0]), 'blob', size=1.4 * s),
    'human': lambda rid, c, s: giant(rid, mat_for(c[0]), marks=mat_for(c[1]), head='box', size=3.0 * s, eye='eye_yellow'),
    'pig': lambda rid, c, s: pig(rid, size=1.6 * s),
}


def build(rid, plan, colours, size=1.0):
    r, meta = PLANS.get(plan, PLANS['hound'])(rid, colours, size)
    r.id = rid
    return r, meta
