import re, collections, pickle, datetime
from parse import conv_date, clean_place, split_name
M = pickle.load(open('merged.pkl', 'rb'))
people, fams, rep, merged, sex = M['people'], M['fams'], M['rep'], M['merged'], M['sex']

BAD = re.compile(r'^(frères|freres|enfant|parents?\b|\d+\s|autre|voir|piste|\?)|:\s*$', re.I)
def clean_raw_name(n):
    n = re.sub(r'^(Père|Mère|Pere|Mere)\s*:\s*', '', n.strip())
    return n
def titlecase_surname(s):
    t = s.title()
    t = re.sub(r"(?<=\w)'(\w)", lambda m: "'" + m.group(1).lower() if False else "'" + m.group(1), t)
    return t
def best(mem):
    return max((people[i] for i in mem), key=lambda r: len(r['raw']))

# valid persons
valid = {}
for r, mem in merged.items():
    p = best(mem)
    nm = clean_raw_name(p['name_raw'])
    g, s = split_name(nm)
    if BAD.search(nm) or not (g or s) or len(nm) > 110 or not re.match(r'[A-Za-zÀ-ÿ"\']', nm):
        continue
    valid[r] = (p, g, s)

# families: merge by parent set
famd = {}
for fm in fams:
    ps = [rep[p] for p in fm['parents'] if rep[p] in valid]
    ps = list(dict.fromkeys(ps))
    cs = [rep[c] for c in fm['children'] if rep[c] in valid]
    if not ps or (len(ps) == 1 and not cs and True):
        if not (len(ps) == 2): continue
    key = frozenset(ps)
    f = famd.setdefault(key, dict(parents=ps, children=[], union=None))
    for c in cs:
        if c not in f['children'] and c not in ps: f['children'].append(c)
    if fm['union'] and not f['union']: f['union'] = fm['union']
# child with several parent families: keep (each child only one FAMC, the first with 2 parents preferred)
famc = {}
for key, f in sorted(famd.items(), key=lambda kv: -len(kv[1]['parents'])):
    for c in f['children']:
        famc.setdefault(c, key)
for key, f in famd.items():
    f['children'] = [c for c in f['children'] if famc[c] == key]
famd = {k: f for k, f in famd.items() if len(f['parents']) == 2 or f['children']}

fid = {k: f'@F{i+1}@' for i, k in enumerate(famd)}
iid = {r: f'@I{i+1}@' for i, r in enumerate(valid)}
fams_of = collections.defaultdict(list)
for k, f in famd.items():
    for p in f['parents']: fams_of[p].append(k)

def esc(t): return re.sub(r'[\r\n]+', ' ', t).strip()
def emit(level, tag, val=None, out=None):
    out.append(f"{level} {tag}" + (f" {val}" if val else ''))
def note(out, text):
    ls = [esc(x) for x in text.split('\n') if x.strip()]
    first = True
    for l in ls:
        while l:
            chunk, l = l[:200], l[200:]
            out.append(("1 NOTE " if first else "2 CONT ") + chunk); first = False

out = ['0 HEAD', '1 SOUR ConvertisseurExcel', '2 NAME Conversion Excel vers GEDCOM', '2 VERS 1.0', '1 GEDC', '2 VERS 5.5.1', '2 FORM LINEAGE-LINKED',
       '1 CHAR UTF-8', '1 LANG French', f"1 DATE {datetime.date.today().day} {['JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC'][datetime.date.today().month-1]} {datetime.date.today().year}",
       '1 FILE Arbre_Genealogique_Laurent_DUPIN.ged', '1 SUBM @SUBM1@', '0 @SUBM1@ SUBM', '1 NAME Arbre Genealogique Laurent DUPIN (Excel, 03-2021)']
nd = 0
for r, (p, g, s) in valid.items():
    o = [f'0 {iid[r]} INDI']
    surn = titlecase_surname(s) if s.isupper() or re.search(r'[A-Z]{2}', s) else s
    o.append(f"1 NAME {g} /{surn}/".replace('  ', ' '))
    if g: o.append(f"2 GIVN {g}")
    if surn: o.append(f"2 SURN {surn}")
    o.append(f"1 SEX {sex.get(r) or 'U'}")
    for tag, dk, pk in (('BIRT', 'birt', 'birt_plac'), ('DEAT', 'deat', 'deat_plac')):
        dv, extra = conv_date(p[dk]); pl = clean_place(p[pk])
        raw = (p[dk] or '').strip()
        if dv or pl or (tag == 'DEAT' and raw and not re.fullmatch(r'[-/?\s]*', raw) ):
            o.append(f"1 {tag}" + ('' if (dv or pl) else ' Y'))
            if dv: o.append(f"2 DATE {dv}")
            if pl: o.append(f"2 PLAC {esc(pl)}")
            if extra: o.append(f"2 NOTE {esc(extra)}")
    if p['occ']: o.append(f"1 OCCU {esc(p['occ'])[:240]}")
    nts = [x for x in p['notes'] if x.strip() and x.strip() not in ('?', 'à ?')]
    if nts: note(o, '\n'.join(nts))
    for k in fams_of.get(r, []): o.append(f"1 FAMS {fid[k]}")
    if r in famc and famc[r] in fid: o.append(f"1 FAMC {fid[famc[r]]}")
    out += o
for k, f in famd.items():
    o = [f'0 {fid[k]} FAM']
    ps = f['parents']
    if len(ps) == 2:
        a, b = ps
        if sex.get(a) == 'F' or sex.get(b) == 'M': a, b = b, a
        o += [f"1 HUSB {iid[a]}", f"1 WIFE {iid[b]}"]
    else:
        pp = ps[0]
        o.append(f"1 {'WIFE' if sex.get(pp) == 'F' else 'HUSB'} {iid[pp]}")
    u = f['union']
    if u:
        if u['kind'] == 'div':
            o.append('1 DIV Y')
        else:
            o.append('1 MARR' + ('' if (u['date'] or u['place']) else ' Y'))
            if u['date']: o.append(f"2 DATE {u['date']}")
            if u['place']: o.append(f"2 PLAC {esc(u['place'])}")
    for c in f['children']: o.append(f"1 CHIL {iid[c]}")
    out += o
out.append('0 TRLR')
open('../Arbre_Genealogique_Laurent_DUPIN.ged', 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
print('INDI', len(valid), 'FAM', len(famd), 'avec parents', len(famc))
