import sys, json, urllib.request, urllib.parse
def run(qq,length=100):
    data = urllib.parse.urlencode({"q": qq, "draw": 1, "start": 0, "length": length})
    req = urllib.request.Request("https://www.natitrentino.mondotrentino.net/openpa/data/nascite", data=data.encode(), headers={"User-Agent":"Mozilla/5.0","X-Requested-With":"XMLHttpRequest"})
    r=json.load(urllib.request.urlopen(req, timeout=60))
    print(r.get("recordsTotal"))
    for d in r.get("data",[]):
        x=d["data"]["ita-IT"]; print(x.get("cognome"),x.get("nome"),x.get("data_nascita"),x.get("nome_padre"),x.get("cognome_madre"),x.get("nome_madre"),[i.get('name') for i in x.get("parrocchia",[])] if isinstance(x.get("parrocchia"),list) else x.get("parrocchia"))
run(sys.argv[1])
