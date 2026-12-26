"""pro.py : lit une page statique Prosapia (cache pro/), 1 requete par seconde."""
import sys,os,re,time,html,requests
S=requests.Session(); S.headers['User-Agent']='Mozilla/5.0'
def page(p):
    f='pro/'+p.replace('/','_')
    if not os.path.exists(f):
        r=S.get('https://www.prosapia.be/'+p,timeout=25); time.sleep(1)
        if r.status_code!=200: return None
        open(f,'wb').write(r.content)
    return open(f,'rb').read().decode('windows-1252','replace')
def txt(h): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',h))).strip()
def bloc(p,a):
    h=page(p)
    if not h: return None
    m=re.search(r'<a name="?%s"?[ >]'%re.escape(a),h,re.I)
    if not m: return None
    n=re.search(r'<a name="?',h[m.end():],re.I)
    return h[m.start():m.end()+(n.start() if n else 6000)]
if __name__=='__main__':
    for a in sys.argv[1:]:
        p,x=a.split('#'); b=bloc(p,x); print('##',a); print(b if '--brut' in sys.argv else txt(b or 'ABSENT')[:1500])
