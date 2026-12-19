import re, collections, unicodedata, pickle
DEBUG=False
from parse import *

def strip_acc(s): return ''.join(ch for ch in unicodedata.normalize('NFD', s) if unicodedata.category(ch) != 'Mn')
def nname(s): return re.sub(r'[^A-Z ]', ' ', strip_acc(s).upper()).split()
def year_of(t):
    if not t: return None
    m = re.search(r'(?<!\d)(1[0-9]{3}|20[0-2][0-9])(?!\d)', t); return int(m.group(1)) if m else None

people = {}   # id -> rec ; id=(sheet,pos)
fams = []     # dict(parents=[ids], union=info or None, children=[ids], sheet)
stats = collections.Counter()

for sname, d in data.items():
    o = process_sheet(sname, d)
    P = o['persons']
    for pos, rec in P.items():
        g, s = split_name(rec['name_raw'])
        rec['given'], rec['surn'] = g, s
        people[(sname, pos)] = rec
    groups = o['groups']
    assigned = {}   # child pos -> group idx
    def score(cpos, gi):
        g = groups[gi]; c = P[cpos]; sc = 0
        cs = set(nname(c['surn']))
        for m in g['members']:
            if cs & set(nname(P[m]['surn'])): sc += 5; break
        cy = year_of(c['birt'])
        for m in g['members']:
            py = year_of(P[m]['birt'])
            if cy and py:
                if cy - py < 14: sc -= 12
                elif cy - py > 55: sc -= 4
            dy = year_of(P[m]['deat'])
            if cy and dy and cy > dy + 1: sc -= 8
        sc -= min(abs(cpos[1] - (g['span'][0] + g['span'][1]) / 2), 300) / 40
        return sc
    def mkey(cpos):
        v = d.get((cpos[0] - 1, cpos[1]), (None, ''))[0]
        v = (v or '').strip()
        m = re.search(r'/\s*(\d+)\s*$', v)
        if m: return m.group(1)
        if re.match(r'^\d+$', v): return 'p'
        return 'n'
    units = collections.defaultdict(list)
    for cpos, comp in o['child_comp'].items():
        mk = mkey(cpos)
        sur = ' '.join(sorted(nname(P[cpos]['surn'])))[:12] if mk in ('p', 'n') else ''
        units[(comp, mk, (sur if mk == 'p' else (cpos if mk == 'n' else '')), cpos[0])].append(cpos)
    used = collections.defaultdict(set)    # comp -> groups used by k/n units
    order = sorted(units.items(), key=lambda kv: -len(kv[1]))
    for (comp, mk, _, _r), ch in order:
        r0 = min(c[0] for c in ch)
        cands = [gi for gi in o['comp_groups'].get(comp, []) if groups[gi]['row'] < r0 and not any(c in groups[gi]['members'] for c in ch)]
        if not cands: stats['child_no_parent'] += len(ch); continue
        mr = max(groups[gi]['row'] for gi in cands)
        cands = [gi for gi in cands if groups[gi]['row'] >= mr - 6]
        if mk.isdigit(): cands2 = [gi for gi in cands if gi not in used[comp]] or cands
        else: cands2 = cands
        if len(cands2) == 1: best = cands2[0]; stats['direct'] += len(ch)
        else:
            mc = sum(c[1] for c in ch) / len(ch)
            def us(gi):
                g = groups[gi]
                base = sum(score(c, gi) + min(abs(c[1] - (g['span'][0] + g['span'][1]) / 2), 300) / 40 for c in ch) / len(ch)
                cols = g.get('cols') or [g['span'][0]]
                base -= min(min(abs(mc - x) for x in cols), 300) / 40
                for e in g.get('ends', []):
                    base += 4 if e in ch else -4
                return base
            best = max(cands2, key=us); stats['scored'] += len(ch)
        if mk.isdigit(): used[comp].add(best)
        if DEBUG and any(c==(108,49) and sname.startswith('ROCH') for c in ch): print('UNIT',mk,ch[:3],[ (gi, round(us(gi),2)) for gi in cands2] if len(cands2)>1 else cands2, best)
        for c in ch: assigned[c] = best
    # siblings contiguous to the right
    for cpos, gi in list(assigned.items()):
        r, c = cpos
        for step in (1, -1):
            k = step
            while (r, c + k) in P and (r, c + k) not in o['child_comp']:
                assigned.setdefault((r, c + k), gi); stats['sibling'] += 1; k += step
    kids = collections.defaultdict(list)
    for cpos, gi in assigned.items(): kids[gi].append(cpos)
    for gi, g in enumerate(groups):
        ch = sorted(kids.get(gi, []), key=lambda p: p[1])
        if len(g['members']) == 2 or ch:
            fams.append(dict(parents=[(sname, m) for m in g['members']], union=g['union']['info'] if g['union'] else None,
                             children=[(sname, c) for c in ch], sheet=sname))
print(len(people), len(fams), dict(stats))
pickle.dump((people, fams), open('linked.pkl', 'wb'))
