import json, math, os
BASE=os.path.dirname(os.path.abspath(__file__))
GEO=[json.loads(l.rstrip(",\n")) for l in open(os.path.join(BASE,"../mapa-impulsionamento/geo.json")) if l.startswith("{")]

MA=[("Barreirinhas","Rosário",74),("Santa Rita","Rosário",34),("Rosário","Rosário",25),("Açailândia","Açailândia",54),("Buriticupu","Açailândia",60),("Itinga do Maranhão","Açailândia",14),("Imperatriz","Imperatriz",178),("Estreito","Imperatriz",30),("João Lisboa","Imperatriz",13),("Grajaú","Grajaú",51),("Amarante do Maranhão","Grajaú",30),("Arame","Grajaú",33),("Balsas","Balsas",57),("São João dos Patos","Balsas",21),("Carolina","Balsas",15),("Chapadinha","Chapadinha",111),("Itapecuru Mirim","Chapadinha",47),("Vargem Grande","Chapadinha",46),("Barra do Corda","Presidente Dutra",82),("Presidente Dutra","Presidente Dutra",33),("Colinas","Presidente Dutra",39),("Pinheiro","Pinheiro",82),("São Bento","Pinheiro",32),("Santa Helena","Pinheiro",17),("Bacabal","Bacabal",83),("Pedreiras","Bacabal",36),("Lago da Pedra","Bacabal",68),("Caxias","Caxias",106),("Timon","Caxias",91),("Codó","Caxias",71),("Santa Inês","Santa Inês",78),("Zé Doca","Santa Inês",36),("Santa Luzia","Santa Inês",61)]
PI=[("Teresina",268982,514),("Parnaíba",67537,89),("Picos",42009,66),("Floriano",31799,61),("Esperantina",11666,51),("Piripiri",27614,44),("José de Freitas",11636,43),("União",11321,39),("Barras",11854,35),("Altos",13309,34),("Castelo do Piauí",4188,34),("Miguel Alves",4200,33),("Pedro II",9721,30),("Campo Maior",23112,28),("Piracuruca",10522,27)]
PA=[("Belém",235862,382),("Ananindeua",91754,211),("Parauapebas",85795,183),("Altamira",54592,157),("Santarém",66343,155),("Marabá",92621,146),("Castanhal",63667,141),("Itaituba",42302,124),("Novo Repartimento",18881,106),("Alenquer",9994,105),("Bragança",24184,105),("Redenção",52651,102),("São Félix do Xingu",20372,97),("Tailândia",25583,93),("Monte Alegre",14367,90)]
CH=["Chapadinha","Belágua","Urbano Santos","São Benedito do Rio Preto","Presidente Vargas","Nina Rodrigues","Itapecuru Mirim","Vargem Grande","Mata Roma","Anapurus","Brejo","Buriti","Santa Quitéria do Maranhão","Milagres do Maranhão","São Bernardo","Magalhães de Almeida","Santana do Maranhão"]

cid={}
for n,p,l in MA: cid[("MA",n)]=dict(n=n,p=p,l=l,m=None,uf="MA")
for n,m,l in PI: cid[("PI",n)]=dict(n=n,p=None,l=l,m=m,uf="PI")
for n,m,l in PA: cid[("PA",n)]=dict(n=n,p=None,l=l,m=m,uf="PA")
for uf in ("MA","PI","PA"):
    lst=sorted([c for c in cid.values() if c["uf"]==uf],key=lambda c:-c["l"]); k=len(lst)
    for i,c in enumerate(lst): c["t"]=0 if i<math.ceil(k/3) else 1 if i<math.ceil(2*k/3) else 2
TC=["#cc0000","#ee6b5d","#f7c3bb"]; LAND={"MA":"#e4e7ee","PI":"#ebedf2","PA":"#ebedf2"}
TIER=["Alta","Média","Base"]
fmt=lambda n:"–" if n is None else f"{n:,}".replace(",",".")
esc=lambda s:s.replace("&","&amp;").replace("<","&lt;")

def centroid(r):
    a=x=y=0
    for i in range(len(r)):
        x0,y0=r[i-1];x1,y1=r[i];f=x0*y1-x1*y0;a+=f;x+=(x0+x1)*f;y+=(y0+y1)*f
    return (x/(3*a),y/(3*a),abs(a/2)) if a else (r[0][0],r[0][1],0)

def proj(feats,W,H,pad):
    pts=[p for f in feats for r in f["g"] for p in r]
    lat0=sum(p[1] for p in pts)/len(pts);k=math.cos(math.radians(lat0))
    xs=[p[0]*k for p in pts];ys=[p[1] for p in pts]
    s=min((W-2*pad)/(max(xs)-min(xs)),(H-2*pad)/(max(ys)-min(ys)))
    ox=(W-(max(xs)-min(xs))*s)/2;oy=(H-(max(ys)-min(ys))*s)/2;x0=min(xs);y1=max(ys)
    return lambda p:((p[0]*k-x0)*s+ox,(y1-p[1])*s+oy)

def path(f,P): return "".join("M"+"L".join(f"{P(p)[0]:.2f},{P(p)[1]:.2f}" for p in r)+"Z" for r in f["g"])
def ctr(f,P): c=max((centroid(r) for r in f["g"]),key=lambda c:c[2]); return P(c)

def place(labels,boxes,W,H,pref=None):
    out=""
    for (x,y,txt,fs,bold,r) in labels:
        pr=(pref or {}).get(txt.split(" ")[0] if txt.isupper() else txt.rsplit(" ",1)[0] if txt[-1].isdigit() else txt,"")
        w=len(txt)*fs*0.55;h=fs
        m=fs*0.25
        opts=[(r+1.5,0,"start"),(-r-1.5,0,"end"),(0,-r-fs*0.6,"middle"),(0,r+fs*0.7,"middle")]
        if pr: opts=[opts["RLUD".index(pr)]]+opts
        for dx,dy,anc in opts+[(r+1,-fs*0.9,"start"),(r+1,fs*0.9,"start"),(-r-1,-fs*0.9,"end"),(-r-1,fs*0.9,"end"),(0,-r-fs*1.6,"middle"),(0,r+fs*1.7,"middle"),(r+1,-r-fs*0.6,"end"),(r+1,r+fs*0.7,"end"),(-r-1,-r-fs*0.6,"start"),(-r-1,r+fs*0.7,"start")]:
            if anc=="start": bx=x+dx
            elif anc=="end": bx=x+dx-w
            else: bx=x-w/2
            yy=y+dy; b=(bx-m,yy-h*0.75-m,bx+w+m,yy+h*0.3+m)
            if b[0]<1 or b[2]>W-1 or b[1]<1 or b[3]>H-1: continue
            if not any(b[0]<o[2] and b[2]>o[0] and b[1]<o[3] and b[3]>o[1] for o in boxes):
                boxes.append(b); out+=f'<text x="{x+dx:.1f}" y="{yy+fs*0.35:.1f}" text-anchor="{anc}" font-size="{fs}" font-weight="{bold}">{esc(txt)}</text>'; break
        else:
            for k in range(2,14):
                done=False
                for sg in (-1,1):
                    yy=y+sg*(r+fs*(0.8+k*0.9)); bx=x-w/2; b=(bx-m,yy-h*0.75-m,bx+w+m,yy+h*0.3+m)
                    if b[0]<1 or b[2]>W-1 or b[1]<1 or b[3]>H-1: continue
                    if not any(b[0]<o[2] and b[2]>o[0] and b[1]<o[3] and b[3]>o[1] for o in boxes):
                        boxes.append(b); ly=yy+(h*0.3 if sg<0 else -h*0.75)
                        out+=f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{ly:.1f}" stroke="#14171f" stroke-width=".25"/><text x="{x:.1f}" y="{yy+fs*0.35:.1f}" text-anchor="middle" font-size="{fs}" font-weight="{bold}">{esc(txt)}</text>'; done=True; break
                if done: break
    return out

# ---------- mapa principal (3 estados)
MW,MH=560,335
feats=[f for f in GEO if f["uf"] in ("MA","PI","PA")]
P=proj(feats,MW,MH,6)
under="";fill="";dots=[];labs=[]
maxl=514
for uf in ("PA","PI","MA"):
    under+="".join(f'<path d="{path(f,P)}"/>' for f in feats if f["uf"]==uf)
for f in feats:
    c=cid.get((f["uf"],f["n"]))
    fill+=f'<path d="{path(f,P)}" fill="{TC[c["t"]] if c else LAND[f["uf"]]}"'+(' fill-opacity=".55"' if c else '')+'/>'
    if c:
        x,y=ctr(f,P); r=1.6+math.sqrt(c["l"]/maxl)*9
        dots.append((r,f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{TC[c["t"]]}" fill-opacity=".9" stroke="#fff" stroke-width=".6"/>'))
        if c["t"]==0: labs.append((x,y,f'{c["n"]} {c["l"]}',5.2,700,r,c["l"]))
dots.sort(key=lambda d:-d[0]); labs.sort(key=lambda l:-l[6])
boxes=[(366,4,556,62)]  # legenda
statelab='<g font-size="15" font-weight="800" fill="#1b3a8c" opacity=".28" letter-spacing="2">'
for uf,nm in (("PA","PARÁ"),("MA","MARANHÃO"),("PI","PIAUÍ")):
    pass
# posições dos nomes dos estados (lon,lat)
for nm,lon,lat in (("PARÁ",-52.3,-2.4),("MARANHÃO",-45.6,-6.6),("PIAUÍ",-42.6,-8.6)):
    x,y=P((lon,lat)); statelab+=f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="middle">{nm}</text>'; boxes.append((x-len(nm)*5,y-12,x+len(nm)*5,y+3))
statelab+="</g>"
labsvg=place([(x,y,t,fs,b,r) for x,y,t,fs,b,r,_ in labs],boxes,MW,MH)
legend=f'''<g transform="translate(372,10)" font-size="5.2">
<rect x="-6" y="-4" width="182" height="54" rx="3" fill="#fff" stroke="#d5d9e2" stroke-width=".5"/>
<text x="0" y="6" font-weight="800" font-size="6">Prioridade de impulsionamento</text>
{"".join(f'<rect x="{i*58}" y="12" width="8" height="8" rx="1.5" fill="{TC[i]}"/><text x="{i*58+11}" y="18.5">{TIER[i]}</text>' for i in range(3))}
<rect x="0" y="26" width="8" height="8" rx="1.5" fill="#e4e7ee" stroke="#c9cdd6" stroke-width=".4"/><text x="11" y="32.5">Fora do foco</text>
<circle cx="66" cy="30" r="2.5" fill="#999"/><circle cx="76" cy="30" r="5" fill="#999"/><circle cx="92" cy="30" r="8" fill="#999" fill-opacity=".9"/><text x="104" y="32.5">Bolha = lojas de peças</text>
<text x="0" y="45" fill="#5a606e" font-size="4.6">Número ao lado do nome = lojas de peças · faixas calculadas dentro de cada estado</text>
</g>'''
mapsvg=f'''<svg viewBox="0 0 {MW} {MH}" width="{MW}mm" height="{MH}mm" class="map">
<g fill="none" stroke="#1b3a8c" stroke-width="1.6" stroke-linejoin="round">{under}</g>
<g stroke="#fff" stroke-width=".25" stroke-linejoin="round">{fill}</g>
{statelab}{"".join(d[1] for d in dots)}<g class="lb">{labsvg}</g>{legend}</svg>'''

# ---------- recorte Chapadinha
CW,CH_H=180,110
cf=[f for f in GEO if f["uf"]=="MA" and f["n"] in CH]
P2=proj(cf,CW,CH_H,4)
ch=f'<g fill="#e2589a" stroke="#fff" stroke-width=".7" stroke-linejoin="round">'+"".join(f'<path d="{path(f,P2)}"/>' for f in cf)+"</g>"
cl=[];bx2=[]
for f in sorted(cf,key=lambda f:(f["n"]!="Chapadinha",f["n"] not in ("Magalhães de Almeida","São Bernardo","São Benedito do Rio Preto","Urbano Santos"))):
    x,y=ctr(f,P2); c=cid.get(("MA",f["n"]))
    ch+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{2.6 if f["n"]=="Chapadinha" else 1.4}" fill="#1a1a1a" stroke="#f5d000" stroke-width=".6"/>'
    big=f["n"]=="Chapadinha"
    AB={"Santa Quitéria do Maranhão":"Sta. Quitéria do MA","Milagres do Maranhão":"Milagres do MA","Santana do Maranhão":"Santana do MA","São Benedito do Rio Preto":"S. Benedito"}
    cl.append((x,y,("CHAPADINHA" if big else AB.get(f["n"],f["n"]))+(f' {c["l"]}' if c else ""),7 if big else 3.6,800 if big else 600,3 if big else 1.6))
bx2=[(x-r-.3,y-r-.3,x+r+.3,y+r+.3) for x,y,_,_,_,r in cl]
PREF={"CHAPADINHA":"R","Belágua":"R","Santana do MA":"R","São Bernardo":"L","Magalhães de Almeida":"D","Sta. Quitéria do MA":"U","Milagres do MA":"R","Brejo":"R","Buriti":"D","Anapurus":"R","Mata Roma":"L","Urbano Santos":"U","S. Benedito":"U","Presidente Vargas":"U","Itapecuru Mirim":"D","Nina Rodrigues":"D","Vargem Grande":"L"}
_lb=place(cl,bx2,CW,CH_H,PREF)
if ">Magalhães de Almeida<" not in _lb:
    mx,my=[(x,y) for x,y,t,*_ in cl if t=="Magalhães de Almeida"][0]
    _lb+=f'<line x1="{mx:.1f}" y1="{my+1.6:.1f}" x2="{mx:.1f}" y2="{my+5.6:.1f}" stroke="#14171f" stroke-width=".25"/><text x="{CW-1}" y="{my+8.4:.1f}" text-anchor="end" font-size="3.6" font-weight="600">Magalhães de Almeida</text>'
ch+='<g class="lb">'+_lb+"</g>"
chsvg=f'<svg viewBox="0 0 {CW} {CH_H}" width="{CW}mm" height="{CH_H}mm">{ch}</svg>'

# ---------- tabelas
def table(uf,cols):
    lst=sorted([c for c in cid.values() if c["uf"]==uf],key=lambda c:-c["l"])
    rows="".join(f'<tr><td class="r">{i+1}</td><td><i style="background:{TC[c["t"]]}"></i>{esc(c["n"])}</td>'+("".join(f'<td class="s">{esc(c["p"])}</td>' if k=="p" else f'<td class="v">{fmt(c[k])}</td>' for k in cols))+"</tr>" for i,c in enumerate(lst))
    return rows
mrows=table("MA",["p","l"]); prows=table("PI",["m","l"]); arows=table("PA",["m","l"])
totMA=sum(c[2] for c in MA); totPI=sum(c[2] for c in PI); totPA=sum(c[2] for c in PA)
polos={}
for n,p,l in MA: polos[p]=polos.get(p,0)+l

html=f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>Banner Impulsionamento Digital</title>
<style>
@page{{size:600mm 900mm;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:600mm;height:900mm;font-family:Inter,"Liberation Sans",sans-serif;color:#14171f;background:#fff;position:relative;overflow:hidden}}
.head{{background:#1b3a8c;color:#fff;height:94mm;padding:11mm 20mm 0;position:relative}}
.head .brand{{font-size:30pt;font-weight:700;opacity:.9}}
.head h1{{font-family:"Inter Display",Inter,sans-serif;font-size:92pt;line-height:1;font-weight:900;letter-spacing:-.02em;margin-top:5mm}}
.head p{{font-size:26pt;margin-top:5mm;opacity:.92}}
.redbar{{height:7mm;background:#cc0000}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);border-bottom:.6mm solid #d5d9e2}}
.kpis div{{padding:5mm 0 5mm 20mm;border-right:.4mm solid #d5d9e2}}
.kpis div:last-child{{border:0}}
.kpis b{{display:block;font-family:"Inter Display",Inter;font-size:64pt;font-weight:900;line-height:1;color:#cc0000;letter-spacing:-.02em}}
.kpis span{{font-size:20pt;color:#3c4250}}
.map{{display:block;margin:4mm auto 0}}
svg text{{font-family:Inter,"Liberation Sans",sans-serif;fill:#14171f}}
.lb text{{paint-order:stroke;stroke:#fff;stroke-width:1.4px;stroke-linejoin:round}}
.cols{{display:grid;grid-template-columns:200mm 160mm 180mm;gap:0 10mm;padding:0 20mm;margin-top:4mm}}
h2{{font-family:"Inter Display",Inter;font-size:28pt;font-weight:900;letter-spacing:-.01em;border-bottom:1mm solid #14171f;padding-bottom:1.5mm;margin-bottom:1mm;display:flex;justify-content:space-between;align-items:baseline}}
h2 small{{font-family:Inter;font-size:15pt;font-weight:600;color:#5a606e}}
table{{width:100%;border-collapse:collapse;font-size:14.5pt}}
th{{text-align:left;font-size:11.5pt;font-weight:600;color:#5a606e;padding:1mm 1mm;border-bottom:.3mm solid #c9cdd6}}
th.v{{text-align:right}}
td{{padding:1.05mm 1mm;border-bottom:.25mm solid #e3e5eb;white-space:nowrap}}
td i{{display:inline-block;width:4mm;height:4mm;border-radius:.8mm;margin-right:2mm;vertical-align:-.5mm}}
td.r{{color:#8a909c;width:8mm;font-size:12pt}}
td.s{{color:#5a606e;font-size:12pt}}
td.v{{text-align:right;font-weight:700;font-variant-numeric:tabular-nums}}
tr.tot td{{border-bottom:0;border-top:.6mm solid #14171f;font-weight:800}}
.gap{{height:6mm}}
.note{{font-size:13pt;color:#3c4250;line-height:1.35;margin-top:2mm}}
.how{{background:#f3f5f9;border-left:2.5mm solid #cc0000;padding:4mm 5mm;margin-top:5mm}}
.how h3{{font-size:20pt;font-weight:900;margin-bottom:2mm}}
.how li{{font-size:14.5pt;line-height:1.35;margin:0 0 2mm 6mm}}
.how li b{{color:#cc0000}}
.foot{{position:absolute;left:0;right:0;bottom:0;height:24mm;background:#14171f;color:#c8ccd6;font-size:11.5pt;padding:4mm 20mm;display:flex;justify-content:space-between;gap:10mm;align-items:center}}
.foot b{{color:#fff;font-size:20pt;white-space:nowrap}}
</style></head><body>
<div class="head"><div class="brand">Alvorada Motos · Setor de Vendas Digitais</div>
<h1>Onde impulsionar as vendas</h1>
<p>Cidades-foco no Maranhão, Piauí e Pará, por número de lojas de peças de moto</p></div>
<div class="redbar"></div>
<div class="kpis"><div><b>63</b><span>cidades-foco em 3 estados</span></div><div><b>{fmt(totMA+totPI+totPA)}</b><span>lojas de peças nessas cidades</span></div><div><b>11</b><span>polos no Maranhão</span></div><div><b>{str(round((sum(c[1] for c in PI)+sum(c[1] for c in PA))/1e6,2)).replace(".",",")} mi</b><span>motos nas 30 cidades do PI e PA</span></div></div>
{mapsvg}
<div class="cols">
<div><h2>Maranhão <small>lojas de peças</small></h2>
<table><tr><th></th><th>Cidade</th><th>Polo</th><th class="v">Lojas</th></tr>{mrows}<tr class="tot"><td></td><td>33 cidades</td><td>11 polos</td><td class="v">{fmt(totMA)}</td></tr></table>
<p class="note">Polos mais fortes: Caxias ({polos["Caxias"]}), Imperatriz ({polos["Imperatriz"]}), Chapadinha ({polos["Chapadinha"]}) e Bacabal ({polos["Bacabal"]}).</p></div>
<div><h2>Piauí <small>45% das lojas do estado</small></h2>
<table><tr><th></th><th>Cidade</th><th class="v">Motos</th><th class="v">Lojas</th></tr>{prows}<tr class="tot"><td></td><td>15 cidades</td><td class="v">{fmt(sum(c[1] for c in PI))}</td><td class="v">{fmt(totPI)}</td></tr></table>
<p class="note">Teresina sozinha tem 20% das lojas do estado e forma uma só área urbana com Timon (Polo Caxias).</p>
<div class="gap"></div>
<h2>Pará <small>39% das lojas do estado</small></h2>
<table><tr><th></th><th>Cidade</th><th class="v">Motos</th><th class="v">Lojas</th></tr>{arows}<tr class="tot"><td></td><td>15 cidades</td><td class="v">{fmt(sum(c[1] for c in PA))}</td><td class="v">{fmt(totPA)}</td></tr></table>
<p class="note">Marabá e Parauapebas ficam na área de influência dos polos Imperatriz e Açailândia.</p></div>
<div><h2>Regional Chapadinha <small>17 municípios</small></h2>
{chsvg}
<p class="note">Número ao lado do nome = lojas de peças. Só as 3 cidades do polo têm levantamento na base.</p>
<div class="how"><h3>Como impulsionar</h3><ul>
<li><b>Alta:</b> campanha própria por cidade, verba fixa e criativo com o nome da cidade.</li>
<li><b>Média:</b> campanha agrupada por polo, com raio de até 15 km por cidade.</li>
<li><b>Base:</b> só remarketing e ofertas pontuais.</li>
<li>Revisar o mapa a cada trimestre com leads e emplacamentos por cidade.</li></ul></div></div>
</div>
<div class="foot"><span>Fontes: lojas de peças = empresas ativas no CNAE 4541-2/06, Econodata (CNPJ/Receita Federal), consulta em 14/11/2026. Motos = motocicletas e motonetas, frota 2025 (IBGE Cidades/SENATRAN). Limites municipais: malha IBGE. Uso interno.</span><b>Alvorada Motos</b></div>
</body></html>'''
open(os.path.join(BASE,"banner_impulsionamento.html"),"w").write(html)
print("ok",len(html))
