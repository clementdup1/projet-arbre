import re,glob,json,html,pro
R='/home/clemdup7/Documents/projet-arbre/registre/personnes/'
def fam(n):
    h=pro.page(f'Ra_famview8/s{n//20}.htm')
    if not h: return ''
    i=h.find(f'<a name="p{n}"')
    if i<0: return ''
    m=re.search(r'<a name="p(?!%d\D|%d[vm])\d+"'%(n,n),h[i+10:]); return h[i:i+10+(m.start() if m else 6000)]
def parse(n):
    b=fam(n); d={}
    for k in 'vm':
        m=re.search(rf'id="tp{n}{k}">(.*?)</a>',b); 
        if m:
            q=re.search(r'dispFv\((\d+)\)">(.*)',m[1]); d['pere' if k=='v' else 'mere']=(int(q[1]),html.unescape(q[2])) if q else pro.txt(m[1])
    t=re.search(r'<table class="classb" border=1>(.*?)Stats',b,re.S)
    if t:
        for s,c in re.findall(r'<tr><td>(°|\+)<td>(.*?)(?=<tr)',t[1],re.S): d[s]=(pro.txt(c.replace('<td>',' ')),re.findall(r"dispImg\('([^']+)'",c))
    d['x']=[(int(a),html.unescape(nm),pro.txt(x),re.findall(r"dispImg\('([^']+)'",x)) for a,nm,x in re.findall(r'<li><a class="classp" onclick="parent.frames\[0\].dispFv\((\d+)\)">([^<]*)</a>(?:(?!<li>|<ol).)*?<br>X\((.*?)\)\n?',b,re.S)]
    d['s']=d.get('°')
    return d
ids={}
for f in glob.glob(R+'*.json'):
    s=open(f,encoding='utf8').read(); j=json.loads(s); m=re.findall(r'codigav2\.php\?p=(\d+)',s)
    if m: ids[j['sosa']]=(int(m[0]),(j.get('prenoms') or '')+' '+(j.get('nom') or ''),sorted(set(m)))
if __name__=='__main__':
    for s in sorted(ids):
        n,nom,a=ids[s]; d=parse(n); print(s,n,nom,'|',{k:v for k,v in d.items() if k!='s'}, a if len(a)>1 else '')
