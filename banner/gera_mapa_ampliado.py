import os,math
BASE=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(BASE,"gera_banner.py")).read().split("# ---------- mapa principal")[0].replace("for k in range(2,14):","for k in range(2,LK):")
LK=10
g={"__file__":os.path.join(BASE,"gera_banner.py"),"LK":LK};exec(src,g)
GEO,cid,TC,LAND,TIER,fmt,esc,proj,path,ctr,place=[g[k] for k in "GEO cid TC LAND TIER fmt esc proj path ctr place".split()]

W,H=860,528
feats=[f for f in GEO if f["uf"] in ("MA","PI","PA")]
P=proj(feats,W,H,8)
under="".join(f'<path d="{path(f,P)}"/>' for f in feats)
fill="";dots=[];labs=[]
for f in feats:
    c=cid.get((f["uf"],f["n"]))
    fill+=f'<path d="{path(f,P)}" fill="{TC[c["t"]] if c else LAND[f["uf"]]}"'+(' fill-opacity=".5"' if c else '')+'/>'
    if c:
        x,y=ctr(f,P); r=1.8+math.sqrt(c["l"]/514)*10
        dots.append((r,f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{TC[c["t"]]}" fill-opacity=".92" stroke="#fff" stroke-width=".8"/>'))
        fs=[7.6,5.4,4.6][c["t"]]; wt=[800,700,600][c["t"]]
        labs.append((x,y,f'{c["n"]} {c["l"]}',fs,wt,r,(-c["t"],c["l"])))
dots.sort(key=lambda d:-d[0]); labs.sort(key=lambda l:l[6],reverse=True)
boxes=[(600,6,856,92)]
sl='<g font-size="22" font-weight="800" fill="#1b3a8c" opacity=".22" letter-spacing="3">'
for nm,lon,lat in (("PARÁ",-52.3,-2.4),("MARANHÃO",-45.9,-9.0),("PIAUÍ",-42.1,-8.9)):
    x,y=P((lon,lat)); sl+=f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="middle">{nm}</text>'; boxes.append((x-len(nm)*7.5,y-17,x+len(nm)*7.5,y+4))
sl+="</g>"
g['__dict__']=None
lb=place([l[:6] for l in labs],boxes,W,H)
_miss=[l[:6] for l in labs if ">"+esc(l[2])+"<" not in lb]
if _miss:
    g2={"__file__":g["__file__"],"LK":18};exec(src.replace("range(2,"+str(LK)+")","range(2,18)"),g2)
    lb+=g2["place"](_miss,boxes,W,H)
placed=lb.count("<text"); print("rótulos",placed,"de",len(labs))
missing=[l[2] for l in labs if ">"+esc(l[2])+"<" not in lb]; print("faltando",missing)
legend=f'''<g transform="translate(608,16)" font-size="7">
<rect x="-8" y="-6" width="250" height="80" rx="4" fill="#fff" stroke="#d5d9e2" stroke-width=".6"/>
<text x="0" y="6" font-weight="800" font-size="8.5">Prioridade de impulsionamento</text>
{"".join(f'<rect x="{i*78}" y="15" width="11" height="11" rx="2" fill="{TC[i]}"/><text x="{i*78+15}" y="24">{TIER[i]}</text>' for i in range(3))}
<rect x="0" y="34" width="11" height="11" rx="2" fill="#e4e7ee" stroke="#c9cdd6" stroke-width=".5"/><text x="15" y="43">Fora do foco</text>
<circle cx="92" cy="40" r="3.5" fill="#999"/><circle cx="106" cy="40" r="7" fill="#999"/><circle cx="128" cy="40" r="11" fill="#999" fill-opacity=".9"/><text x="146" y="43">Bolha = lojas de peças</text>
<text x="0" y="63" fill="#5a606e" font-size="6.2">Número ao lado do nome = lojas de peças. Faixas calculadas dentro de cada estado.</text>
</g>'''
svg=f'''<svg viewBox="0 0 {W} {H}" width="{W}mm" height="{H}mm">
<g fill="none" stroke="#1b3a8c" stroke-width="2.4" stroke-linejoin="round">{under}</g>
<g stroke="#fff" stroke-width=".35" stroke-linejoin="round">{fill}</g>
{sl}{"".join(d[1] for d in dots)}<g class="lb">{lb}</g>{legend}</svg>'''
html=f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>Mapa ampliado</title><style>
@page{{size:900mm 600mm;margin:0}}*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:900mm;height:600mm;font-family:Inter,"Liberation Sans",sans-serif;color:#14171f;background:#fff;overflow:hidden;position:relative}}
.head{{background:#1b3a8c;color:#fff;height:44mm;padding:8mm 20mm 0;display:flex;justify-content:space-between;align-items:flex-start}}
.head h1{{font-family:"Inter Display",Inter;font-size:68pt;font-weight:900;letter-spacing:-.02em;line-height:1}}
.head p{{font-size:22pt;text-align:right;opacity:.92;line-height:1.3;margin-top:2mm}}
.red{{height:5mm;background:#cc0000}}
svg{{display:block;margin:2mm auto 0}}
svg text{{font-family:Inter,"Liberation Sans",sans-serif;fill:#14171f}}
.lb text{{paint-order:stroke;stroke:#fff;stroke-width:1.8px;stroke-linejoin:round}}
.foot{{position:absolute;left:0;right:0;bottom:0;height:12mm;background:#14171f;color:#c8ccd6;font-size:12pt;padding:0 20mm;display:flex;justify-content:space-between;align-items:center}}
.foot b{{color:#fff;font-size:17pt}}
</style></head><body>
<div class="head"><h1>Mapa de cidades-foco</h1><p>Alvorada Motos · Vendas Digitais<br>63 cidades no Maranhão, Piauí e Pará</p></div><div class="red"></div>
{svg}
<div class="foot"><span>Fontes: lojas de peças = CNAE 4541-2/06, Econodata (CNPJ/Receita Federal), 14/11/2026. Motos: frota 2025 (IBGE/SENATRAN). Limites municipais: malha IBGE. Uso interno.</span><b>Alvorada Motos</b></div>
</body></html>'''
open(os.path.join(BASE,"mapa_ampliado.html"),"w").write(html)
