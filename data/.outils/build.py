import re, collections, pickle
from link import *   # re-runs linking (fast)

# ---------- merge identical people across/within sheets
ids = list(people)
par = {i: i for i in ids}
def f(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
def un(a, b):
    a, b = f(a), f(b)
    if a != b: par[a] = b
def known(t): return bool(t) and bool(re.search(r'\d', t)) and t.strip() not in ('--/--/----',)
keyd = collections.defaultdict(list)
for i, r in people.items():
    n = ' '.join(sorted(nname(r['given'] + ' ' + r['surn'])))
    if not n: continue
    r['key'] = n
    if known(r['birt']) and not r['birt'].startswith('('):
        keyd[('b', n, re.sub(r'\W', '', r['birt']))].append(i)
    elif known(r['deat']):
        keyd[('d', n, re.sub(r'\W', '', r['deat']))].append(i)
for k, v in keyd.items():
    for x in v[1:]: un(v[0], x)
# spouse-name context for unknown birth/death
sp = collections.defaultdict(set)
for fm in fams:
    if len(fm['parents']) == 2:
        a, b = fm['parents']
        sp[a].add(people[b]['key'] if 'key' in people[b] else ''); sp[b].add(people[a].get('key', ''))
kd2 = collections.defaultdict(list)
for i, r in people.items():
    if 'key' in r and not known(r['birt']) and not known(r['deat']) and sp[i]:
        kd2[(r['key'], tuple(sorted(sp[i])))].append(i)
for v in kd2.values():
    for x in v[1:]: un(v[0], x)

rep = {i: f(i) for i in ids}
merged = collections.defaultdict(list)
for i in ids: merged[rep[i]].append(i)

# ---------- sex dictionary from existing MyHeritage gedcom (given names)
sexd = collections.defaultdict(collections.Counter)
txt = open('../1bb463_4631577p61j24bb2bkhf46_A.ged', encoding='utf-8-sig', errors='replace').read()
for blk in txt.split('\n0 ')[1:]:
    if ' INDI' not in blk.split('\n')[0]: continue
    m = re.search(r'1 NAME ([^\n/]*)', blk); s = re.search(r'1 SEX (\w)', blk)
    if m and s and m.group(1).split():
        sexd[strip_acc(m.group(1).split()[0]).upper()][s.group(1)] += 1
EXTRA_M = 'JEAN PIERRE JACQUES LOUIS FRANCOIS NICOLAS CHARLES ANTOINE ANDRE MICHEL HENRI PAUL JOSEPH GERARD CLAUDE ADRIEN ALEXANDRE ARMAND AUGUSTE BERNARD EUGENE EMILE GEORGES GILLES GUILLAUME HUBERT ISIDORE JULES LAURENT LEON LUCIEN MARCEL MARTIN MAURICE NOEL PHILIPPE REMY ROBERT SEBASTIEN THOMAS VICTOR ALPHONSE ALFRED ALBERT FERNAND FELIX FIRMIN FRANCIS JULIEN HONORE JOSEPHUS PETRUS JACOBUS JUDOCUS CORNELIUS FRANCISCUS DOMINICUS JOANNES JOHANNES CAROLUS LIVINUS MELCHIOR ABRAHAM DAVID ETIENNE DENIS DOMINIQUE FRANCOIS GUSTAVE JOSEPH LUCIEN MARIUS NICOLAS OLIVIER PIERRE RAYMOND RENE ROGER SAMUEL SIMON THEODORE URBAIN VINCENT XAVIER YVES CESARE MARIO GIOVANNI'.split()
EXTRA_F = 'MARIE JEANNE ANNE CATHERINE MARGUERITE ELISABETH FRANCOISE MADELEINE NICOLE BARBE SUZANNE ANGELIQUE ROSE LOUISE JACQUELINE AGNES ALBERTINE ALICE AMELIE ANTOINETTE CECILE CHARLOTTE CLAIRE CLAUDINE CLEMENCE COLETTE DENISE EMILIE EUGENIE EVE FERNANDE GENEVIEVE GERMAINE HELENE HENRIETTE ISABELLE JULIE JULIETTE JEANNETTE JOSEPHINE LAURE LUCIE MARTHE MARIANNE MARTINE MATHILDE MICHELE MICHELLE NICOLLE PAULINE PHILOMENE REINE RENEE ROSALIE SOPHIE STEPHANIE SYLVIE THERESE VICTOIRE VIRGINIE YVONNE ADELAIDE ADELINE ALEXANDRINE ANNA MARIA JOANNA MAGDALENA PETRONELLA ELODIE JACOBA JUDITH CORNELIA ISABELLA JEANNE-MARIE MARIE-ANTOINETTE JUSTINE LEONIE LEA LUCILE MAURICETTE MONIQUE NADINE ODETTE ODILE PERRETTE ROSINE SARAH SIMONE SONIA VALERIE'.split()
for n in EXTRA_M: sexd[n]['M'] += 0.5
for n in EXTRA_F: sexd[n]['F'] += 0.5
def name_sex(given):
    toks = strip_acc(given).upper().replace('-', ' ').split()
    for t in toks[:2]:
        c = sexd.get(t)
        if c:
            m, fe = c.get('M', 0), c.get('F', 0)
            if m != fe: return 'M' if m > fe else 'F'
    return None
sex = {}
for r, mem in merged.items():
    g = people[mem[0]]['given']
    sex[r] = name_sex(g)
    # explicit hints in text
    for i in mem:
        t = people[i]['name_raw']
        if re.search(r'\bnée\b|\bépouse\b', t): sex[r] = 'F'
# complement inside couples
for fm in fams:
    if len(fm['parents']) == 2:
        a, b = (rep[x] for x in fm['parents'])
        if sex[a] and not sex[b]: sex[b] = 'F' if sex[a] == 'M' else 'M'
        elif sex[b] and not sex[a]: sex[a] = 'F' if sex[b] == 'M' else 'M'
# father-surname heuristic for remaining
pickle.dump(dict(people=people, fams=fams, rep=rep, merged=dict(merged), sex=sex), open('merged.pkl', 'wb'))
print('individus uniques', len(merged), 'sexe inconnu', sum(1 for v in sex.values() if not v))
