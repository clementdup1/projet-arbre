import json,sys,urllib.request,urllib.parse
def fetch(cog,a1,a2,extra=""):
    out=[];start=0;tot=1
    while start<tot:
        qq="raw[extra_lowercase_cognome_s] = ['\"%s\"'] and data_nascita range ['%s-01-01 00:00','%s-12-31 00:00'] %s"%(cog.lower(),a1,a2,extra)
        data=urllib.parse.urlencode({"q":qq,"draw":1,"start":start,"length":100})
        req=urllib.request.Request("https://www.natitrentino.mondotrentino.net/openpa/data/nascite",data=data.encode(),headers={"User-Agent":"Mozilla/5.0","X-Requested-With":"XMLHttpRequest"})
        r=json.load(urllib.request.urlopen(req,timeout=60)); tot=r["recordsTotal"]; out+=r["data"]; start+=100
    return out
def row(d):
    x=d["data"]["ita-IT"]; pa=x.get("parrocchia")
    pa=pa if isinstance(pa,str) else [i.get("ita-IT") if isinstance(i,dict) else i for i in pa]
    return "%s %s %s | P: %s | M: %s %s | %s | %s"%(x["data_nascita"][:10],x["cognome"],x["nome"],x.get("nome_padre"),x.get("cognome_madre"),x.get("nome_madre"),pa,d["metadata"]["id"])
if __name__=="__main__":
    rs=fetch(sys.argv[1],sys.argv[2],sys.argv[3])
    json.dump(rs,open("last.json","w"),ensure_ascii=False)
    import re
    pat=re.compile(sys.argv[4]) if len(sys.argv)>4 else None
    for d in rs:
        r=row(d)
        if not pat or pat.search(r): print(r)
