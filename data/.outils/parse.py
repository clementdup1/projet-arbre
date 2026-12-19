import pickle, re, collections, json, sys
from openpyxl.utils import get_column_letter as L

data = pickle.load(open('/home/clemdup7/Documents/arbre/.outils/grid.pkl', 'rb'))

MARKER = re.compile(r'^\s*(\d+|\d+\s*/\s*\d+|[\d, et]+\s*/\s*\d+|de \d+/\d+ à \d+/\d+)\s*$')
UNION = re.compile(r'^\s*(x|X|\)\()(\s|:|$|\.|\?)')
NONPERSON = re.compile(r'^\s*(\?+|Ø.*|info web.*|infos web.*|Source web|Oui|[AD]|N [-+]?\d+|Père \?|Mère \?|père \?|Piste.*|\? Piste.*)\s*$')


def norm_cell(v):
    return v if v is None else v.replace('\xa0', ' ')


def is_person_text(v):
    """boxed cell that describes one person"""
    if not v:
        return False
    t = v.strip()
    if NONPERSON.match(t) or MARKER.match(t) or UNION.match(t):
        return False
    if t.startswith(('Ascendance', 'HA', 'voir', 'Voir', 'Cf', 'http', 'Piste', '=')):
        return False
    first = t.split('\n')[0].strip()
    if re.match(r'^[HF] ', first):      # sibling list "H Jean ... / F Marie ..."
        return False
    if t.count('\n') >= 1 and len(re.findall(r'\d{4}-\d{0,4}', t)) >= 2 and '°' not in t:
        return False                    # two people in one cell
    if not re.search(r'[A-Za-zÀ-ÿ]{2}', first):
        return False
    return True


def parse_person_text(t):
    lines = [l.strip() for l in t.replace('\xa0', ' ').split('\n')]
    lines = [l for l in lines]
    rec = dict(raw=t, notes=[], occ=None, birt=None, birt_plac=None, deat=None, deat_plac=None, name_raw=None)
    nonempty = [l for l in lines if l]
    if not nonempty:
        return None
    name = nonempty[0]
    rec['name_raw'] = name
    mode = None
    standard = any(l.startswith('°') for l in lines)
    if standard:
        for l in nonempty[1:]:
            if l.startswith('°'):
                rec['birt'] = l[1:].strip(); mode = 'b'
            elif l.startswith('†'):
                rec['deat'] = l[1:].strip(); mode = 'd'
            elif re.match(r'^(à|a)\s', l) or l in ('à', 'à ?'):
                p = re.sub(r'^(à|a)\s*', '', l).strip()
                if mode == 'b' and rec['birt_plac'] is None: rec['birt_plac'] = p
                elif mode == 'd' and rec['deat_plac'] is None: rec['deat_plac'] = p
                else: rec['notes'].append(l)
            elif l.startswith('(') and rec['occ'] is None and mode is None:
                rec['occ'] = l.strip('()')
            else:
                rec['notes'].append(l)
    else:
        # free format
        rec['notes'].append(t.replace('\n', ' / '))
        m = re.search(r'°\s*([^†\n]+)', t)
        yrs = re.findall(r'(?<!\d)(1[0-9]{3}|20[0-2][0-9])(?!\d)', name)
        if len(yrs) >= 1: rec['birt'] = yrs[0]
        if len(yrs) >= 2: rec['deat'] = yrs[1]
    return rec


PART = {'de', 'du', 'des', 'la', 'le', 'van', 'von', 'den', 'der', 'ten', 'ter', 'te', 'd', 'di', 'da', 'dos', 'del'}


def split_name(name):
    n = name
    # strip trailing years / dates / annotations of free-format names
    n = re.split(r'\s[(†°]|,|\s\d{4}|\s†|\sné|\s/', n)[0].strip()
    n = re.sub(r'^[HF]\s+', '', n)
    toks = n.split()
    if not toks:
        return '', ''
    def up(t):
        letters = re.sub(r'[^A-Za-zÀ-ÿ]', '', t)
        return letters != '' and letters.upper() == letters and len(letters) >= 1
    surn, given = [], []
    if up(toks[0]) and (len(toks) == 1 or True):
        i = 0
        while i < len(toks) and (up(toks[i]) or toks[i] in ('-', '(', ')') or (toks[i].lower() in PART and i + 1 < len(toks) and up(toks[i + 1])) or toks[i].startswith('(')):
            if i > 0 and not up(toks[i]) and toks[i] not in ('-',) and not toks[i].startswith('('):
                break
            surn.append(toks[i]); i += 1
        # one-letter uppercase tokens that are really initials: keep as given
        given = toks[i:]
        # case "DE GROOTE" handled by up(); "DUPIN - LEGRAND" by '-' token
        if not given and len(surn) > 1 and all(len(s) <= 2 for s in surn[:-1]):
            pass
    else:
        # given-first: given names then UPPERCASE surname (maybe preceded by particles)
        j = len(toks)
        while j > 0 and (up(toks[j - 1]) or (toks[j - 1].lower() in PART and j < len(toks) and up(toks[j]))):
            j -= 1
        if j == len(toks):  # no uppercase surname -> last token
            j = len(toks) - 1
            while j > 0 and toks[j - 1].lower() in PART:
                j -= 1
        given, surn = toks[:j], toks[j:]
    return ' '.join(given).strip(), ' '.join(surn).strip()


# ---------------------------------------------------------------- dates
MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']
FRM = {'janvier': 1, 'février': 2, 'fevrier': 2, 'mars': 3, 'avril': 4, 'mai': 5, 'juin': 6, 'juillet': 7, 'août': 8, 'aout': 8,
       'septembre': 9, 'octobre': 10, 'novembre': 11, 'décembre': 12, 'decembre': 12}


def conv_date(s):
    """return (gedcom_date or None, leftover_note or None)"""
    if s is None:
        return None, None
    t = s.strip()
    if t in ('', '?', '??', '-', '--/--/----', '? --/--/----', '?--/--/----'):
        return None, None
    t0 = t
    t = re.sub(r'\s+', ' ', t)
    prefix = ''
    m = re.match(r'^(vers|ca|circa|environ|~)\s*(.*)$', t, re.I)
    if m: prefix, t = 'ABT ', m.group(2)
    m = re.match(r'^(avant)\s+(.*)$', t, re.I)
    if m: prefix, t = 'BEF ', m.group(2)
    m = re.match(r'^(après|apres)\s+(.*)$', t, re.I)
    if m: prefix, t = 'AFT ', m.group(2)
    m = re.match(r'^(en|le|\?)\s+(.*)$', t, re.I)
    if m: t = m.group(2)
    t = t.replace('--/', '').replace('?', '').strip() if re.match(r'^[-?/\d]+', t) else t
    # d/m/yyyy
    m = re.match(r'^(\d{1,2})/(\d{1,2})/(\d{4})\b(.*)$', t)
    if m:
        d, mo, y, rest = int(m.group(1)), int(m.group(2)), m.group(3), m.group(4).strip()
        if 1 <= mo <= 12 and 1 <= d <= 31:
            return f"{prefix}{d} {MONTHS[mo-1]} {y}", (rest or None)
    m = re.match(r'^(\d{1,2})/(\d{4})\b(.*)$', t)
    if m and 1 <= int(m.group(1)) <= 12:
        return f"{prefix}{MONTHS[int(m.group(1))-1]} {m.group(2)}", (m.group(3).strip() or None)
    m = re.match(r'^(\d{1,2})\s+([A-Za-zéûè]+)\s+(\d{4})\b(.*)$', t)
    if m and m.group(2).lower() in FRM:
        return f"{prefix}{int(m.group(1))} {MONTHS[FRM[m.group(2).lower()]-1]} {m.group(3)}", (m.group(4).strip() or None)
    m = re.match(r'^(\d{4})\b(.*)$', t)
    if m:
        return f"{prefix}{m.group(1)}", (m.group(2).strip() or None)
    m = re.search(r'(?<!\d)(\d{4})(?!\d)', t)
    if m:
        return f"{prefix}{m.group(1)}" if prefix else f"ABT {m.group(1)}" if False else f"({t0})", None
    return f"({t0})" if re.search(r'\d', t0) else None, None


def clean_place(p):
    if p is None:
        return None
    p = p.strip()
    if p in ('', '?', '??', '-'):
        return None
    return p


def parse_union(t):
    """text of union cell -> dict(kind, date, place, note)"""
    kind = 'div' if t.strip().startswith(')(') else 'marr'
    s = re.sub(r'^\s*(x|X|\)\()\s*[:.]?\s*', '', t.strip())
    s = s.replace('\n', ' ')
    place = None
    m = re.search(r'\s+(à|a)\s+(.*)$', s)
    if m:
        place = m.group(2).strip(); s = s[:m.start()]
    elif s.startswith(('à ', 'a ')):
        place = s[2:]; s = ''
    s = s.strip()
    d, note = conv_date(s) if s else (None, None)
    return dict(kind=kind, date=d, place=clean_place(place), raw=t.strip(), note=note)


# ----------------------------------------------------------------- sheet processing
def process_sheet(sname, d):
    R = {}
    maxr = max(k[0] for k in d); maxc = max(k[1] for k in d)
    persons = {}      # (r,c)-> rec
    for (r, c), (v, b) in d.items():
        v = norm_cell(v)
        if v and b == 'LRTB' and is_person_text(v):
            rec = parse_person_text(v)
            if rec:
                rec['pos'] = (r, c); rec['sheet'] = sname
                persons[(r, c)] = rec
    # line geometry
    vseg = set()   # (row, colcorner) segment from corner row r-1 to r at col corner c-1 ... store (r,c) meaning left edge of cell (r,c)
    hseg = set()   # bottom edge of cell (r,c)
    def has(r, c, side):
        x = d.get((r, c))
        return bool(x and side in x[1])
    isperson_cell = lambda r, c: (r, c) in persons
    cells = set(d.keys())
    vL = set(); hB = set()
    for (r, c) in cells:
        if (r, c) in persons:
            continue
        v, b = d[(r, c)]
        if v and b == 'LRTB' and not UNION.match(v) and not MARKER.match(v.strip()):
            # boxed non-person cell (note, list...) -> treat as a box, ignore
            continue
        if 'L' in b: vL.add((r, c))
        if 'R' in b and (r, c + 1) not in persons: vL.add((r, c + 1))
        if 'B' in b: hB.add((r, c))
        if 'T' in b and (r - 1, c) not in persons: hB.add((r - 1, c))
    # corner nodes (row,col): corner (i,j) = bottom-left of cell (i, j+1)
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb: parent[ra] = rb
    for (r, c) in vL:
        union((r - 1, c - 1), (r, c - 1))
    for (r, c) in hB:
        union((r, c - 1), (r, c))
    # unions
    unions = []   # dict(row, col, left person pos|None, right person pos|None, info)
    for (r, c), (v, b) in sorted(d.items()):
        v = norm_cell(v)
        if v and UNION.match(v) and not MARKER.match(v.strip()):
            def scan(step):
                cc = c + step
                while abs(cc - c) < 500:
                    if (r, cc) in persons:
                        return (r, cc)
                    x = d.get((r, cc))
                    ok_run = bool(x) and 'B' in x[1] and not (x[1] == 'LRTB' and x[0])
                    if not ok_run:
                        if (r - 1, cc) in persons and abs(cc - c) >= 1:
                            return (r - 1, cc)
                        return None
                    cc += step
                return None
            lp = scan(-1)
            rp = scan(1)
            if lp or rp:
                unions.append(dict(row=r, col=c, left=lp, right=rp, info=parse_union(v)))
    seen_u = set(); uu = []
    for u in unions:
        k = (u['left'], u['right'])
        if k in seen_u: continue
        seen_u.add(k); uu.append(u)
    unions = uu
    # couples: parent-nodes
    paired = set()
    for u in unions:
        if u['left']: paired.add(u['left'])
        if u['right']: paired.add(u['right'])
    # parent groups: list of dict(row, cols span, members(list pos), corners)
    groups = []
    for u in unions:
        cA = (u['left'] or (u['row'], u['col']))[1]
        cB = (u['right'] or (u['row'], u['col']))[1]
        groups.append(dict(row=u['row'], span=(cA, cB), members=[p for p in (u['left'], u['right']) if p], union=u))
    ungrouped = [pos for pos in persons if pos not in paired]
    for pos in ungrouped:
        groups.append(dict(row=pos[0], span=(pos[1], pos[1]), members=[pos], union=None))
    # start corners for each group: vertical L at (row+1, c') with c' in span
    for g in groups:
        r = g['row']
        cs = set(); g['cols'] = []; g['ends'] = []
        for cc in range(g['span'][0], g['span'][1] + 2):
            if cc == g['span'][1] + 1 and (r, cc) in persons: continue
            if (r + 1, cc) in vL:
                cs.add(find((r, cc - 1))); g['cols'].append(cc)
                rr = r + 1
                def passable(rr, cc):
                    if (rr, cc) not in vL: return False
                    v = ((d.get((rr, cc)) or (None, ''))[0] or '').strip()
                    return (not v) or not (MARKER.match(v) or v.startswith('Ø'))
                while passable(rr, cc):
                    vv = ((d.get((rr, cc)) or (None, ''))[0] or '').strip()
                    if vv.startswith('?'): g['ends'].append((-1, -1))
                    rr += 1
                x = d.get((rr, cc))
                if x and (x[0] or '').strip():
                    if MARKER.match(x[0].strip()) and (rr + 1, cc) in persons: g['ends'].append((rr + 1, cc))
                    else: g['ends'].append((rr, cc))
                elif (rr, cc - 1) in persons: g['ends'].append((rr, cc - 1))
        # also line through x cell underline: connect directly
        g['comps'] = cs
    comp_groups = collections.defaultdict(list)
    for gi, g in enumerate(groups):
        for cp in g['comps']:
            comp_groups[cp].append(gi)
    # children: person with ascending line
    child_comp = {}
    for pos, rec in persons.items():
        r, c = pos
        if (r - 1, c) in vL:
            child_comp[pos] = find((r - 1, c - 1))
        elif (r - 1, c + 1) in vL and (r, c + 1) not in persons:
            child_comp[pos] = find((r - 1, c))
    return dict(persons=persons, unions=unions, groups=groups, comp_groups=comp_groups, child_comp=child_comp, vL=vL, hB=hB)


if __name__ == '__main__':
    out = {}
    for s, d in data.items():
        out[s] = process_sheet(s, d)
        o = out[s]
        multi = sum(1 for k, v in o['comp_groups'].items() if len(v) > 1)
        print(s, 'persons', len(o['persons']), 'unions', len(o['unions']), 'groups', len(o['groups']),
              'children-with-line', len(o['child_comp']), 'comps', len(o['comp_groups']), 'multi', multi)
