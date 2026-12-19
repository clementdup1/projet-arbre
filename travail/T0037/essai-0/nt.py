import sys, json, urllib.request, urllib.parse
def q(cognome, a1, a2, extra=""):
    qq = "raw[extra_lowercase_cognome_s] = ['\"%s\"'] and data_nascita range ['%s-01-01 00:00','%s-12-31 00:00'] %s" % (cognome.lower(), a1, a2, extra)
    data = urllib.parse.urlencode({"q": qq, "draw": 1, "start": 0, "length": 200})
    req = urllib.request.Request("https://www.natitrentino.mondotrentino.net/openpa/data/nascite", data=data.encode(), headers={"User-Agent":"Mozilla/5.0","X-Requested-With":"XMLHttpRequest"})
    return json.load(urllib.request.urlopen(req, timeout=60))
if __name__=="__main__":
    r=q(sys.argv[1],sys.argv[2],sys.argv[3])
    print(r.get("recordsTotal"))
    for d in r.get("data",[]):
        x=d["data"]["ita-IT"]
        s={k:(v if not isinstance(v,list) else [(i.get('name') if isinstance(i,dict) else i) for i in v]) for k,v in x.items()}
        if len(sys.argv)>4 and sys.argv[4].lower() not in json.dumps(s,ensure_ascii=False).lower(): continue
        print(json.dumps(s,ensure_ascii=False))
