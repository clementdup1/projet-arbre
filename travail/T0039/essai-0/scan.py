import json, urllib.request, urllib.parse, sys
def page(qq,start):
    data = urllib.parse.urlencode({"q": qq, "draw": 1, "start": start, "length": 100})
    req = urllib.request.Request("https://www.natitrentino.mondotrentino.net/openpa/data/nascite", data=data.encode(), headers={"User-Agent":"Mozilla/5.0","X-Requested-With":"XMLHttpRequest"})
    return json.load(urllib.request.urlopen(req, timeout=60))
a,b=sys.argv[1],sys.argv[2]
qq="data_nascita range ['%s 00:00','%s 00:00']"%(a,b)
s=0;rows=[]
while True:
    r=page(qq,s); d=r["data"]; rows+=d; s+=100
    if s>=r["recordsTotal"] or not d: break
print(len(rows),r["recordsTotal"])
json.dump(rows,open('/tmp/scan_%s.json'%a,'w'))
for x in rows:
    x=x["data"]["ita-IT"]
    par=x.get("parrocchia"); par=par[0]['name'] if isinstance(par,list) and par else par
    line=(x.get("cognome"),x.get("nome"),x.get("data_nascita")[:10],x.get("nome_padre"),x.get("cognome_madre"),x.get("nome_madre"),par)
    if sys.argv[3:] and not any(k.lower() in " ".join(map(str,line)).lower() for k in sys.argv[3:]): continue
    print(line)
