"""Vue de l'arbre : arbre/arbre.html, une page autonome régénérée après chaque modification du registre.

Éventail cliquable (sosa, nom, état des actes), fiche de la personne choisie, et la commande à lancer
pour chaque acte manquant (/chercher <sosa> <événement>), à copier dans Claude Code.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from registre import base as B
from registre import lieux as L

EVS = ("naissance", "mariage", "deces", "militaire")


def _annee(d):
    m = re.search(r"\d{4}", d or "")
    return int(m.group()) if m else None


def donnees(reg: B.Registre) -> dict:
    fiches = reg.fiches()
    out = {}
    for sosa, f in fiches.items():
        evs = {}
        for ev in EVS:
            e = f.get(ev)
            if ev == "mariage" and isinstance(e, dict) and e.get("voir"):
                e = (fiches.get(e["voir"]) or {}).get("mariage")
            if not isinstance(e, dict):
                if ev == "militaire":
                    continue
                e = B.evenement_vide()
            lieu = reg.lieu(e.get("lieu"))
            ok = B.TYPES_COMPATIBLES.get(ev, set())
            evs[ev] = {
                "date": e.get("date"), "lieu": L.libelle(lieu) if lieu else e.get("lieu_texte"),
                "statut": e.get("statut", "manquant"),
                "pays": (lieu or {}).get("pays"),
                "sources": [{"niveau": s.get("niveau"), "mention": (s.get("type_acte") or ev) not in ok,
                             "texte": ", ".join(str(x) for x in (s.get("type_acte") or s.get("type"), s.get("depot"), s.get("cote"),
                                                                  f"vue {s['vue']}" if s.get("vue") else None) if x),
                             "url": s.get("url"), "transcription": (s.get("transcription") or "")[:400]}
                            for s in e.get("sources", [])],
            }
        # actes à chercher : non justifiés, plausiblement en ligne
        a_faire = []
        an_n = _annee(evs["naissance"]["date"])
        for ev in ("naissance", "mariage", "deces", "militaire"):
            e = evs.get(ev)
            if ev == "mariage" and (sosa % 2 == 1 or sosa == 1):
                continue
            if ev == "militaire":
                if f.get("sexe") != "M" or not an_n or not 1847 <= an_n <= 1921:
                    continue
                if e is None:
                    e = {"statut": "manquant", "date": None}
            if e["statut"] in ("verifie", "releve"):
                continue
            if e.get("pays") not in (None, "France"):
                continue  # pour l'instant : archives françaises seulement
            an = _annee(e.get("date"))
            if an and an > 1925:
                continue
            if not an and an_n and an_n > 1900 and ev in ("mariage", "deces"):
                continue  # né après 1900 sans date connue : peut-être vivant, actes récents non en ligne
            a_faire.append(ev)
        out[sosa] = {"sosa": sosa, "nom": f.get("nom", ""), "prenoms": f.get("prenoms", ""), "sexe": f.get("sexe"),
                     "gen": f["generation"], "evs": evs, "a_faire": a_faire, "metiers": f.get("metiers", []),
                     "notes": f.get("notes", [])[-6:], "conjoint": (sosa + 1 if sosa % 2 == 0 else sosa - 1) if sosa > 1 else None}
    return out


def ecrire(reg: B.Registre) -> Path:
    d = donnees(reg)
    html = PAGE.replace("/*DONNEES*/null", json.dumps(d, ensure_ascii=False)).replace("__DATE__", B.aujourdhui())
    chemin = reg.racine / "arbre" / "arbre.html"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(html, encoding="utf-8")
    return chemin


PAGE = r"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>Arbre — registre</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root{--fond:#f7f6f2;--carte:#fff;--texte:#1f2328;--doux:#6b6f76;--bord:#e3e1da;
--v:#2f8f5b;--r:#7fbf8f;--a:#e0a43b;--m:#d9d6cf;--accent:#3b5b8f}
*{box-sizing:border-box}body{margin:0;font:14px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;background:var(--fond);color:var(--texte)}
header{display:flex;gap:16px;align-items:center;padding:12px 20px;border-bottom:1px solid var(--bord);background:var(--carte);flex-wrap:wrap}
header h1{font-size:16px;margin:0;font-weight:600}header .stat{color:var(--doux)}
input[type=search]{padding:6px 10px;border:1px solid var(--bord);border-radius:6px;min-width:220px;font:inherit}
button{font:inherit;border:1px solid var(--bord);background:var(--carte);border-radius:6px;padding:5px 10px;cursor:pointer}
button:hover{border-color:var(--accent)}button:focus-visible,input:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
main{display:grid;grid-template-columns:minmax(0,1fr) 400px;gap:0;height:calc(100vh - 58px)}
#zone{position:relative;overflow:hidden}svg{width:100%;height:100%;display:block}
.sect{stroke:#fff;stroke-width:1;cursor:pointer}.sect:hover{filter:brightness(.93)}.sect.choisi{stroke:var(--texte);stroke-width:2.5}
.lib{pointer-events:none;fill:var(--texte)}.num{pointer-events:none;fill:var(--doux)}
aside{border-left:1px solid var(--bord);background:var(--carte);overflow:auto;padding:16px 18px}
aside h2{font-size:17px;margin:0 0 2px}aside .sous{color:var(--doux);margin-bottom:12px}
.ev{border-top:1px solid var(--bord);padding:9px 0}.ev b{display:inline-block;min-width:82px}
.pill{display:inline-block;font-size:12px;padding:1px 8px;border-radius:10px;margin-left:6px;vertical-align:1px}
.p-verifie{background:#dcefe3;color:#1d5c39}.p-releve{background:#e7f3ea;color:#2c6a43}.p-a_verifier{background:#fbeed5;color:#7a5512}.p-manquant{background:#eeece7;color:#6b6f76}
.src{font-size:12.5px;color:var(--doux);margin:4px 0 0 82px;word-break:break-word}.src a{color:var(--accent)}
.cmd{display:flex;align-items:center;gap:8px;margin:6px 0}.cmd code{background:#f1efe9;padding:3px 7px;border-radius:5px;font-size:13px}
.legende{position:absolute;left:14px;bottom:12px;background:rgba(255,255,255,.92);border:1px solid var(--bord);border-radius:8px;padding:8px 10px;font-size:12px;color:var(--doux)}
.legende span{display:inline-block;width:10px;height:10px;border-radius:2px;margin:0 4px 0 10px;vertical-align:-1px}
.nav{position:absolute;right:14px;top:12px;display:flex;gap:6px}
.notes{font-size:12.5px;color:var(--doux);margin-top:10px}.notes li{margin:3px 0}
#todo li{margin:4px 0;list-style:none}#todo{padding:0}
.vide{color:var(--doux)}
@media (max-width:900px){main{grid-template-columns:1fr;height:auto}#zone{height:70vh}aside{border-left:0;border-top:1px solid var(--bord)}}
</style></head><body>
<header><h1>Arbre de Clément</h1><span class="stat" id="stat"></span>
<input type="search" id="q" placeholder="Chercher un nom ou un numéro sosa" aria-label="Chercher une personne">
<span class="stat">registre du __DATE__ · mise à jour toute seule</span></header>
<main><div id="zone"><svg id="svg" role="img" aria-label="Éventail des ascendants"></svg>
<div class="nav"><button id="b-racine" title="Revenir à Clément">Clément</button><button id="b-haut" title="Recentrer sur la personne choisie">Recentrer ici</button><button id="b-gen" title="Nombre de générations affichées">7 générations</button></div>
<div class="legende">Naissance · mariage · décès :<span style="background:var(--v)"></span>acte vu<span style="background:var(--r)"></span>relevé<span style="background:var(--a)"></span>MyHeritage<span style="background:var(--m)"></span>rien</div></div>
<aside id="fiche"></aside></main>
<script>
const D=/*DONNEES*/null;
const COUL={verifie:'var(--v)',releve:'var(--r)',a_verifier:'var(--a)',manquant:'var(--m)'};
const TXT={verifie:'acte vu',releve:'relevé d’index',a_verifier:'à vérifier (MyHeritage)',manquant:'manquant'};
const NOMEV={naissance:'Naissance',mariage:'Mariage',deces:'Décès',militaire:'Militaire'};
let racine=1, choisi=1, ngen=7;
// état gardé dans l'adresse (#r=…&c=…&g=…) : la page se recharge seule sans perdre la personne choisie
(()=>{const h=new URLSearchParams(location.hash.slice(1));const r=+h.get('r'),c=+h.get('c'),g=+h.get('g');
 if(D[r])racine=r; if(D[c])choisi=c; if([5,7,9].includes(g))ngen=g})();
function memoriser(){history.replaceState(null,'',`#r=${racine}&c=${choisi}&g=${ngen}`)}
setInterval(()=>{if(document.activeElement?.tagName!=='INPUT'&&!document.hidden)location.reload()},30000);
const svg=document.getElementById('svg'), NS='http://www.w3.org/2000/svg';
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function el(t,a,p){const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);p&&p.appendChild(e);return e}
function remplissage(p){const s=['naissance','mariage','deces'].map(k=>p.evs[k]?.statut);
 const ok=s.filter(x=>x==='verifie'||x==='releve').length; if(ok===3)return '#cfe7d7'; if(p.evs.naissance.statut==='verifie'||p.evs.naissance.statut==='releve')return '#e2f0e6';
 if(s.some(x=>x==='a_verifier'))return '#fbf1de'; return '#efede8'}
function arc(cx,cy,r0,r1,a0,a1){const p=(r,a)=>[cx+r*Math.cos(a),cy+r*Math.sin(a)];const g=a1-a0>Math.PI?1:0;
 const [x0,y0]=p(r1,a0),[x1,y1]=p(r1,a1),[x2,y2]=p(r0,a1),[x3,y3]=p(r0,a0);
 return r0<1?`M${cx},${cy}L${x0},${y0}A${r1},${r1} 0 ${g} 1 ${x1},${y1}Z`:`M${x0},${y0}A${r1},${r1} 0 ${g} 1 ${x1},${y1}L${x2},${y2}A${r0},${r0} 0 ${g} 0 ${x3},${y3}Z`}
function dessiner(){
 memoriser();svg.innerHTML='';const W=svg.clientWidth,H=svg.clientHeight;const cx=W/2,cy=H*0.62;
 const R=Math.min(W/2-10,cy-10); const rc=R*0.14, w=(R-rc)/(ngen-1);
 const A0=Math.PI*0.75+Math.PI/2*0, deb=Math.PI*0.75, tot=Math.PI*1.5;
 for(let g=0;g<ngen;g++){const n=2**g;for(let i=0;i<n;i++){const s=racine*n+i;const p=D[s];
  const r0=g===0?0:rc+(g-1)*w, r1=g===0?rc:rc+g*w, a0=deb+tot*i/n, a1=deb+tot*(i+1)/n;
  const path=g===0?el('circle',{cx,cy,r:rc,class:'sect'+(s===choisi?' choisi':''),fill:p?remplissage(p):'#f9f8f5'},svg)
                  :el('path',{d:arc(cx,cy,r0,r1,a0,a1),class:'sect'+(s===choisi?' choisi':''),fill:p?remplissage(p):'#f9f8f5'},svg);
  if(!p){continue}
  path.addEventListener('click',()=>{choisi=s;dessiner();fiche()});path.addEventListener('dblclick',()=>{racine=s;choisi=s;dessiner();fiche()});
  const t=el('title',{},path);t.textContent=`${s} — ${p.prenoms} ${p.nom}`;
  // trois témoins N/M/D sur le bord extérieur
  ['naissance','mariage','deces'].forEach((k,j)=>{const e=p.evs[k];if(!e)return;const b0=a0+(a1-a0)*(j/3)+.002,b1=a0+(a1-a0)*((j+1)/3)-.002;
   const ri=g===0?rc-6:r1-5;el('path',{d:arc(cx,cy,ri,ri+4,b0,b1),fill:COUL[e.statut],'pointer-events':'none'},svg)});
  const am=(a0+a1)/2, rm=g===0?0:(r0+r1)/2, x=cx+rm*Math.cos(am), y=cy+rm*Math.sin(am);
  const larg=(a1-a0)*rm; const fs=Math.max(7,Math.min(13,g<3?13:w/7));
  if(g===0){lib(cx,cy-6,0,`${p.prenoms.split(' ')[0]} ${p.nom}`,13,'600');lib(cx,cy+10,0,`sosa ${s}`,11,'',true);continue}
  if(larg>70&&g<4){const rot=am*180/Math.PI+90; const r2=((rot%360)+360)%360; const inv=(r2>90&&r2<270); const k=inv?rot+180:rot;
   const pos=d=>[cx+(rm+(inv?-d:d))*Math.cos(am), cy+(rm+(inv?-d:d))*Math.sin(am)];
   [[13,p.prenoms.split(' ')[0],fs,'600'],[0,p.nom,fs-1,''],[-12,s,10,'',true]].forEach(([d,t,f,w,dx])=>{const [xx,yy]=pos(d);lib(xx,yy,k,t,f,w,dx)})}
  else{let rot=am*180/Math.PI;let k=rot;const r2=((rot%360)+360)%360;if(r2>90&&r2<270)k=rot+180;
   const txt=w>90?`${s} ${p.prenoms.split(' ')[0]} ${p.nom}`:(w>45?`${s} ${p.nom}`:`${s}`);if(larg>7)lib(x,y,k,txt,Math.min(fs,larg*0.8),'')}
 }}
}
function lib(x,y,rot,txt,fs,poids,doux){const t=el('text',{x,y,'text-anchor':'middle','dominant-baseline':'middle','font-size':fs,'font-weight':poids||'400',
 class:doux?'num':'lib',transform:`rotate(${rot} ${x} ${y})`},svg);t.textContent=txt}
function copier(btn,txt){navigator.clipboard.writeText(txt).then(()=>{const o=btn.textContent;btn.textContent='Copié';setTimeout(()=>btn.textContent=o,1200)})}
function fiche(){const p=D[choisi], f=document.getElementById('fiche');if(!p){f.innerHTML='';return}
 const par=[2*choisi,2*choisi+1].map(s=>D[s]?`<a href="#" data-s="${s}">${s} ${esc(D[s].prenoms)} ${esc(D[s].nom)}</a>`:`<span class="vide">${s} inconnu${s%2?'e':''}</span>`);
 let h=`<h2>${esc(p.prenoms)} ${esc(p.nom)}</h2><div class="sous">sosa ${p.sosa} · génération ${p.gen}${p.metiers.length?' · '+esc(p.metiers.join(', ')):''}</div>`;
 h+=`<div>Père : ${par[0]}<br>Mère : ${par[1]}${choisi>1?`<br>Enfant : <a href="#" data-s="${choisi>>1}">${choisi>>1} ${esc(D[choisi>>1]?.prenoms)} ${esc(D[choisi>>1]?.nom)}</a>`:''}</div>`;
 if(p.a_faire.length){h+=`<div class="ev"><b>À chercher</b>`;for(const ev of p.a_faire){const c=`/chercher ${p.sosa} ${ev}`;h+=`<div class="cmd"><code>${c}</code><button data-c="${c}">Copier</button></div>`}h+=`</div>`}
 for(const k of ['naissance','mariage','deces','militaire']){const e=p.evs[k];if(!e)continue;if(k==='mariage'&&p.sosa===1)continue;
  h+=`<div class="ev"><b>${NOMEV[k]}</b>${esc(e.date||'date ?')}, ${esc(e.lieu||'lieu ?')}<span class="pill p-${e.statut}">${TXT[e.statut]}</span>`;
  for(const s of e.sources){h+=`<div class="src">[${s.niveau||'?'}] ${esc(s.texte)}${s.mention?' (mention)':''}${s.url?` — <a href="${esc(s.url)}" target="_blank" rel="noopener">ouvrir</a>`:''}${s.transcription?`<br><i>${esc(s.transcription)}</i>`:''}</div>`}
  h+=`</div>`}
 if(p.notes.length)h+=`<ul class="notes">${p.notes.map(n=>`<li>${esc(n)}</li>`).join('')}</ul>`;
 h+=`<div class="ev"><b>Ajouter</b><div class="cmd"><code>/ajouter sosa ${p.sosa} : …</code></div><div class="cmd"><code>/lire &lt;image ou lien&gt; ${p.sosa}</code></div></div>`;
 h+=`<div class="ev"><b>Prochaines recherches</b> (dans cette branche)<ul id="todo">${todo(choisi).map(([s,ev])=>`<li><a href="#" data-s="${s}">${s} ${esc(D[s].prenoms.split(' ')[0])} ${esc(D[s].nom)}</a> · ${NOMEV[ev].toLowerCase()} <button data-c="/chercher ${s} ${ev}">Copier</button></li>`).join('')||'<li class="vide">rien de simple</li>'}</ul></div>`;
 f.innerHTML=h;
 f.querySelectorAll('[data-s]').forEach(a=>a.addEventListener('click',ev=>{ev.preventDefault();choisi=+a.dataset.s;if(!dansVue(choisi))racine=choisi;dessiner();fiche()}));
 f.querySelectorAll('[data-c]').forEach(b=>b.addEventListener('click',()=>copier(b,b.dataset.c)));
}
function dansVue(s){let k=s,g=0;while(k>racine){k>>=1;g++}return k===racine&&g<ngen}
function todo(base){const L=[];for(const s in D){let k=+s;while(k>base)k>>=1;if(k!==base)continue;const p=D[s];
  for(const ev of p.a_faire){const e=p.evs[ev]||{};const facile=(e.date?0:2)+(e.lieu?0:1);L.push([+s,ev,facile,p.gen])}}
 L.sort((a,b)=>a[2]-b[2]||a[3]-b[3]||a[0]-b[0]);return L.slice(0,8)}
function stats(){const P=Object.values(D);let ok=0,tot=0;for(const p of P)for(const k of['naissance','deces']){tot++;if(['verifie','releve'].includes(p.evs[k]?.statut))ok++}
 document.getElementById('stat').textContent=`${P.length} ancêtres · ${ok} naissances/décès justifiés sur ${tot}`}
document.getElementById('b-racine').onclick=()=>{racine=1;choisi=1;dessiner();fiche()};
document.getElementById('b-haut').onclick=()=>{racine=choisi;dessiner()};
document.getElementById('b-gen').onclick=e=>{ngen=ngen===7?9:ngen===9?5:7;e.target.textContent=ngen+' générations';dessiner()};
document.getElementById('q').addEventListener('change',e=>{const q=e.target.value.trim().toLowerCase();if(!q)return;
 const n=+q;let s=D[n]?n:null;if(!s){const norm=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
 const t=Object.values(D).find(p=>norm(p.prenoms+' '+p.nom).includes(norm(q))||norm(p.nom).includes(norm(q)));s=t?.sosa}
 if(s){choisi=s;if(!dansVue(s))racine=s>>Math.min(3,Math.floor(Math.log2(s)));dessiner();fiche()}});
document.getElementById('b-gen').textContent=ngen+' générations';
window.addEventListener('resize',dessiner);stats();dessiner();fiche();
</script></body></html>
"""
