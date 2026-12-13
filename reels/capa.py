# Capa de reel (1080x1920 JPG) para o @saullo_algotrader.
# Uso, dentro da pasta do reel (precisa de node_modules/@fontsource e capa.json):
#   python ../capa.py            -> capa.jpg + capa_grade.png (simula o corte 3:4 da grade do perfil)
# capa.json:
#   {"tag": "OVERFITTING",                      # rótulo curto em cima (verde)
#    "linhas": ["Backtest lindo,", "conta real", "fraca?"],   # gancho, 2 a 4 linhas curtas
#    "destaque": [1, 2],                        # índices das linhas em dourado
#    "sub": "Como o MT5 te ajuda a descobrir",  # promessa do vídeo (opcional)
#    "grafico": "divergencia"}                  # opcional: "divergencia" | "barras" | null
# Regras: texto importante só entre y=330 e y=1560 (sobrevive ao corte 3:4 da grade e 4:5 do feed);
# nada de legenda de vídeo, nada de número sem fonte; sem rótulo de dado fictício no gráfico (regra de 13/12/2026).
import json, random, numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920
FD="node_modules/@fontsource/"
BG0=(11,11,11);BG1=(26,26,26);PANEL=(23,23,23);LINE=(48,48,48);TEXT=(240,240,240);MUTED=(150,150,150)
BRAND=(0,255,136);GOLD=(245,184,61);RED=(255,84,112);UP=(45,212,191);GLOW=(0,70,36)
def SG(s,b=True): return ImageFont.truetype(FD+f"space-grotesk/files/space-grotesk-latin-{'700' if b else '500'}-normal.woff",s)
def JB(s,b=True): return ImageFont.truetype(FD+f"jetbrains-mono/files/jetbrains-mono-latin-{'700' if b else '400'}-normal.woff",s)
C=json.load(open("capa.json",encoding="utf8"))
def fundo():
    ys=np.linspace(0,1,H)[:,None];xs=np.linspace(0,1,W)[None,:]
    img=np.array(BG1,float)[None,None,:]*(1-ys[...,None])+np.array(BG0,float)[None,None,:]*ys[...,None]
    img=np.broadcast_to(img,(H,W,3)).copy()
    img+=np.exp(-(((xs-.9)**2)/.10+((ys-.25)**2)/.04))[...,None]*np.array(GLOW,float)*1.1
    im=Image.fromarray(np.clip(img,0,255).astype("uint8")); d=ImageDraw.Draw(im,"RGBA")
    for gx in range(0,W,90): d.line([(gx,0),(gx,H)],fill=(90,90,90,14))
    for gy in range(0,H,90): d.line([(0,gy),(W,gy)],fill=(90,90,90,14))
    return im
im=fundo(); d=ImageDraw.Draw(im,"RGBA")
def tw(t,f): return d.textlength(t,font=f)
# tamanho do gancho: o maior que cabe em 920 px de largura, entre 96 e 150
linhas=C["linhas"]; dest=set(C.get("destaque",[]))
fs=150
while fs>96 and max(tw(l,SG(fs)) for l in linhas)>920: fs-=4
fG=SG(fs); lh=int(fs*1.08)
# bloco de cima: marca + tag
y=360
d.ellipse([80,y+8,96,y+24],fill=BRAND); d.text((112,y),"@saullo_algotrader",font=JB(30,False),fill=MUTED)
y+=90
tag=C.get("tag","").upper()
if tag:
    f=JB(40); w=tw(tag,f)
    d.rounded_rectangle([80,y,80+w+48,y+72],radius=14,fill=(0,45,26),outline=BRAND,width=3)
    d.text((104,y+12),tag,font=f,fill=BRAND); y+=120
for i,l in enumerate(linhas):
    d.text((80,y),l,font=fG,fill=GOLD if i in dest else TEXT); y+=lh
y+=20
if C.get("sub"):
    f=SG(46,False)
    d.rectangle([80,y+8,88,y+52],fill=BRAND); d.text((110,y),C["sub"],font=f,fill=TEXT); y+=90
# gráfico opcional no espaço que sobrar até 1540
g=C.get("grafico")
if g and 1540-y>=240:
    X0,X1,Y0,Y1=110,970,y+40,1500
    d.rounded_rectangle([80,y+10,1000,1540],radius=26,fill=PANEL,outline=LINE,width=2)
    if g=="divergencia":
        rs=random.Random(11); BT=[0.0]; RL=[0.0]
        for i in range(1,60):
            s=0.55+rs.uniform(-.25,.25); BT.append(BT[-1]+s); RL.append(RL[-1]+(s if i<30 else rs.uniform(-.55,.2)))
        lo=min(min(BT),min(RL)); hi=max(BT)
        pt=lambda a,i:(X0+i*(X1-X0)/59,Y1-30-(a[i]-lo)/(hi-lo)*(Y1-30-Y0))
        d.line([pt(BT,i) for i in range(60)],fill=UP,width=8,joint="curve")
        d.line([pt(RL,i) for i in range(29,60)],fill=RED,width=8,joint="curve")
        d.text((X0,Y0),"Backtest",font=SG(34),fill=UP); d.text((X0+200,Y0),"Conta real",font=SG(34),fill=RED)
    elif g=="barras":
        rb=random.Random(23); B=[rb.gauss(0,1) for _ in range(30)]; base=(Y0+Y1)//2; bi=max(range(30),key=lambda i:B[i])
        for i,v in enumerate(B):
            x=X0+i*28; h=v*70; d.rectangle([x,base-max(h,0),x+18,base-min(h,0)],fill=GOLD if i==bi else (110,110,110))
    pass  # sem aviso de dado ficticio (regra do Saullo, 13/12/2026)
# chamada discreta embaixo, ainda dentro do corte 3:4 da grade
f=SG(40); t="assista até o fim"; x=(W-tw(t,f)+44)/2; yb=1580
d.polygon([(x-44,yb+10),(x-44,yb+40),(x-18,yb+25)],fill=BRAND); d.text((x,yb),t,font=f,fill=MUTED)
im.save("capa.jpg",quality=92)
# simulação da grade do perfil (corte central 3:4) para conferência, não publicar
gr=im.crop((0,(H-1440)//2,W,(H+1440)//2)).resize((360,480)); gr.save("capa_grade.png")
print("capa ok", fs)
