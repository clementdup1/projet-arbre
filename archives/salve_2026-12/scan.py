import re,os,sys,pro,fam,html
R='/home/clemdup7/Documents/projet-arbre/registre/personnes/'
have={int(f[:4]) for f in os.listdir(R) if f.endswith('.json')}
out=open('scan.txt','w')
for s in sorted(fam.ids):
    n,nom,_=fam.ids[s]; h=pro.page(f'Ra_srcview8/s{n//20}.htm')
    if not h: print(s,'pas de page',file=out); continue
    i=h.find(f'<a name="p{n}"'); m=re.search(r'<a name="p(?!%d\D)\d+"'%n,h[i+10:]); b=h[i:i+10+(m.start() if m else 5000)]
    parents=[x for x in (2*s,2*s+1) if x not in have]
    print(f'### {s} {nom} parents sans fiche: {parents}',file=out)
    for tr in re.split(r'<tr',b)[1:]:
        c=re.search(r"dispImg\('H([^']+?)=([^'#]+)#([^']+)'",tr); t=pro.txt('<tr'+tr)
        if not c or re.search('geboorte-akte|doop-akte',t) and 'kind' not in t: continue
        p=f'Ra_ftxt_{c[1]}8/{c[2]}#{c[3]}'
        try: x=pro.txt(pro.bloc(*p.split('#')) or 'ABSENT')
        except Exception as e: x='ERR '+repr(e)[:60]
        x=re.sub(r'klik hier voor volgende foto.*|aangeleverd door \w+|foto op [\w.]+|\*db-naam\*','',x)
        print('  -',t[:90],'=>',p.split('8/')[0][8:],x[:520],file=out)
    out.flush()
print('FINI',file=out); out.close()
