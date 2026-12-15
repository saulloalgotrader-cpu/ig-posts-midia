# Reel "Por que o robo lucra no backtest e perde na conta real" (voz: API ElevenLabs, clone Saullo, v4).
# Uso: PREVIEW=1 python render.py -> PNGs de conferencia em previa/ ; python render.py -> video final reel_agenda.mp4
# FONTS aponta para a pasta node_modules/@fontsource (variavel FONTS). Dados de candle em dados.py (MT5 real).
import json, math, os, subprocess, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont
from dados import EURUSD_M1, TICKS_BID_1S, SALTO
sys_path=None
PREVIEW = bool(os.environ.get("PREVIEW"))
W, H, FPS = 1080, 1920, 24
FD = os.environ.get("FONTS", "node_modules/@fontsource/").rstrip("/") + "/"
BG0=(11,11,11);BG1=(26,26,26);PANEL=(23,23,23);LINE=(48,48,48);TEXT=(240,240,240);MUTED=(150,150,150)
BRAND=(0,255,136);GOLD=(245,184,61);RED=(255,84,112);UP=(45,212,191);GLOW=(0,70,36)
MT5G=(0,255,0)  # contorno verde-limao do candle no padrao MT5
def SG(s,b=True): return ImageFont.truetype(FD+f"space-grotesk/files/space-grotesk-latin-{'700' if b else '500'}-normal.woff",s)
def JB(s,b=True): return ImageFont.truetype(FD+f"jetbrains-mono/files/jetbrains-mono-latin-{'700' if b else '400'}-normal.woff",s)
V=json.load(open("voz.json",encoding="utf8")); L=V["lines"]; D=V["durs"]; N=len(L)
PAD=0.35; starts=[]; t=0.4
for d_ in D: starts.append(t); t+=d_+PAD
TOTAL=t+0.5
def bg():
    ys=np.linspace(0,1,H)[:,None];xs=np.linspace(0,1,W)[None,:]
    img=np.array(BG1,float)[None,None,:]*(1-ys[...,None])+np.array(BG0,float)[None,None,:]*ys[...,None]
    img=np.broadcast_to(img,(H,W,3)).copy()
    img+=np.exp(-(((xs-.95)**2)/.12+((ys-.02)**2)/.05))[...,None]*np.array(GLOW,float)*.9
    im=Image.fromarray(np.clip(img,0,255).astype("uint8")); d=ImageDraw.Draw(im,"RGBA")
    for gx in range(0,W,90): d.line([(gx,0),(gx,H)],fill=(90,90,90,14))
    for gy in range(0,H,90): d.line([(0,gy),(W,gy)],fill=(90,90,90,14))
    return im
BG=bg()
def ease(p): p=max(0,min(1,p)); return 1-(1-p)**3
def tw(d,t,f): return d.textlength(t,font=f)
def fade(c,a): return tuple(int(BG0[i]+(c[i]-BG0[i])*a) for i in range(3))
def ctext(d,text,f,y,fill,a=1): d.text(((W-tw(d,text,f))/2,y),text,font=f,fill=fade(fill,a))
def header(d,idx):
    # zona segura: barra de progresso centrada (x 140..940), y 236..242 (sem o @, o Instagram ja mostra a conta)
    seg=(800-(N-1)*8)/N
    for i in range(N):
        x0=140+i*(seg+8); d.rounded_rectangle([x0,236,x0+seg,242],radius=3,fill=BRAND if i<=idx else LINE)
def scene_idx(t):
    idx=0
    for i,s in enumerate(starts):
        if t>=s-0.2: idx=i
    return idx
def captions(d,t,idx):
    s=starts[idx]; dur=D[idx]; words=L[idx].split(" ")
    chunks=[" ".join(words[i:i+4]) for i in range(0,len(words),4)]
    k=min(len(chunks)-1,int(max(0,t-s)/dur*len(chunks)))
    f=SG(56); txt=chunks[k]; w=tw(d,txt,f)
    while w>860: f=SG(f.size-2); w=tw(d,txt,f)
    x=540-w/2; y=1456  # zona segura: centrado em x=540, pilula em y 1442..1534
    d.rounded_rectangle([x-28,y-14,x+w+28,y+78],radius=20,fill=(0,0,0,170)); d.text((x,y),txt,font=f,fill=TEXT)
CUR=[None]; _CC={}
from PIL import ImageFilter
import sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from zona_segura import zona_segura
def _rr(w,h,r): m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w-1,h-1],radius=r,fill=255); return m
def _card(w,h,variant):
    k=(w,h,variant)
    if k in _CC: return _CC[k]
    r=26; base=np.zeros((h,w,3),float); base[:]=(23,23,23)
    g=0.14 if variant=="feature" else 0.07; ys=np.arange(h)[:,None]; a=np.clip(1-ys/(h*(0.55 if variant=="feature" else 0.45)),0,1)*g
    base=base*(1-a[...,None])+np.array(BRAND,float)*a[...,None]
    im=Image.fromarray(base.astype("uint8")); dd=ImageDraw.Draw(im)
    bcol=(24,102,66) if variant=="feature" else (41,41,41)
    dd.rounded_rectangle([0,0,w-1,h-1],radius=r,outline=bcol,width=2)
    for x in range(36,w-36):                       # filete luminoso do topo (card-shine)
        t=(x-36)/max(1,(w-72)); al=math.sin(t*math.pi)*0.7
        dd.point((x,1),fill=tuple(int(23+(BRAND[i]-23)*al) for i in range(3)))
    if variant=="accent":                          # barra neon lateral (card-accent)
        bar=Image.new("RGB",(w,h),(23,23,23)); db=ImageDraw.Draw(bar)
        for gx in range(14): al=0.5*(1-gx/14); db.line([(4+gx,0),(4+gx,h)],fill=tuple(int(23+(BRAND[i]-23)*al) for i in range(3)))
        db.rectangle([0,0,3,h],fill=BRAND)
        mk=Image.new("L",(w,h),0); ImageDraw.Draw(mk).rectangle([0,0,18,h],fill=255)
        im.paste(bar,(0,0),ImageChops_multiply(mk,_rr(w,h,r)))
    _CC[k]=(im,_rr(w,h,r)); return _CC[k]
from PIL import ImageChops
def ImageChops_multiply(a,b): return ImageChops.multiply(a,b)
def panel(d,x0,y0,x1,y1,variant="base"):
    x0,y0,x1,y1=int(x0),int(y0),int(x1),int(y1); im,m=_card(x1-x0,y1-y0,variant)
    if variant=="feature":
        gl=Image.new("L",(W,H),0); ImageDraw.Draw(gl).rounded_rectangle([x0,y0+20,x1,y1+20],radius=26,fill=70)
        gl=gl.filter(ImageFilter.GaussianBlur(26)); CUR[0].paste(Image.new("RGB",(W,H),BRAND),(0,0),gl)
    CUR[0].paste(im,(x0,y0),m)
def badge(d,x,y,size,label,v=1.0):
    x,y=int(x),int(y)
    gl=Image.new("L",(size+80,size+80),0); ImageDraw.Draw(gl).rounded_rectangle([40,40,40+size,40+size],radius=int(size*0.3),fill=int(90*v)); gl=gl.filter(ImageFilter.GaussianBlur(14))
    CUR[0].paste(Image.new("RGB",gl.size,BRAND),(x-40,y-40),gl)
    arr=np.zeros((size,size,3),float); yy,xx=np.mgrid[0:size,0:size]; t=(xx+yy)/(2*size)
    al=(0.20+(0.05-0.20)*t)*v; arr[:]=(23,23,23); arr=arr*(1-al[...,None])+np.array(BRAND,float)*al[...,None]
    b=Image.fromarray(arr.astype("uint8")); db=ImageDraw.Draw(b); r=int(size*0.3)
    db.rounded_rectangle([0,0,size-1,size-1],radius=r,outline=tuple(int(23+(BRAND[i]-23)*0.35*v) for i in range(3)),width=2)
    CUR[0].paste(b,(x,y),_rr(size,size,r))
    if label in ("custos","liquido","demo"): return icone(d,label,x,y,size,v)
    f=SG(int(size*0.55)); d.text((x+size/2-tw(d,label,f)/2,y+size/2-f.size*0.62),label,font=f,fill=fade(BRAND,v))
def icone(d,nome,x,y,s,v):
    c=fade(BRAND,v); w=max(4,s//18); u=s/24.0; P=lambda a,b:(x+a*u,y+b*u)
    def ln(*fl):
        pts=list(zip(fl[::2],fl[1::2])); d.line([P(*p) for p in pts],fill=c,width=w,joint="curve"); [d.ellipse([P(*p)[0]-w/2,P(*p)[1]-w/2,P(*p)[0]+w/2,P(*p)[1]+w/2],fill=c) for p in (pts[0],pts[-1])]
    if nome=="custos":    # moedas
        d.ellipse([*P(5,5),*P(19,19)],outline=c,width=w); f=SG(int(s*0.42)); d.text((x+s/2-tw(d,"$",f)/2,y+s/2-f.size*0.62),"$",font=f,fill=c)
    elif nome=="liquido": # grafico de barras
        ln(4,20,20,20); 
        for bx,top in ((7,13),(12,9),(17,5)): ln(bx,20,bx,top)
    else:                 # escudo com check
        ln(12,3,20,6,20,12,12,21,4,12,4,6,12,3); ln(8.5,12,11,15,16,9)
def dashed(d,p0,p1,col,w=4,dash=14,gap=10):
    x0,y0=p0;x1,y1=p1;L_=math.hypot(x1-x0,y1-y0)
    if L_<1: return
    ux,uy=(x1-x0)/L_,(y1-y0)/L_;s=0
    while s<L_:
        e=min(s+dash,L_); d.line([(x0+ux*s,y0+uy*s),(x0+ux*e,y0+uy*e)],fill=col,width=w); s+=dash+gap
def arrow(d,p0,p1,col,w=5,frac=1.0):
    x0,y0=p0;x1=x0+(p1[0]-x0)*frac;y1=y0+(p1[1]-y0)*frac
    dashed(d,(x0,y0),(x1,y1),col,w)
    if frac>0.95:
        a=math.atan2(y1-y0,x1-x0);s=22
        d.polygon([(x1,y1),(x1-s*math.cos(a-0.45),y1-s*math.sin(a-0.45)),(x1-s*math.cos(a+0.45),y1-s*math.sin(a+0.45))],fill=col)
def pct(r): return f"{r:.2f}".replace(".",",")+"%"
# ---------------- grafico de degraus de juros (marcos das decisoes) ----------------
def rate_chart(d,box,miles,p,title):
    x0,y0,x1,y1=box; panel(d,x0,y0,x1,y1)
    d.text((x0+34,y0+22),title,font=JB(24,False),fill=MUTED)
    rates=[m[1] for m in miles]; lo=min(rates)-0.35*(max(rates)-min(rates)+0.25); hi=max(rates)+0.55*(max(rates)-min(rates)+0.25)
    px0,px1=x0+110,x1-90; py0,py1=y0+95,y1-80
    X=lambda i:px0+i*(px1-px0)/(len(miles)-1); Y=lambda r:py1-(r-lo)/(hi-lo)*(py1-py0)
    for k in range(4):
        r=lo+(hi-lo)*k/3; yy=Y(r); dashed(d,(px0-20,yy),(px1+20,yy),(60,60,60),1,3,6)
    # trajetoria: horizontal ate o marco seguinte, depois sobe
    pts=[]
    for i,m in enumerate(miles):
        if i==0: pts.append((X(0),Y(m[1])))
        else: pts.append((X(i),Y(miles[i-1][1]))); pts.append((X(i),Y(m[1])))
    total=sum(math.hypot(pts[i+1][0]-pts[i][0],pts[i+1][1]-pts[i][1]) for i in range(len(pts)-1)); run=total*ease(p); acc=0
    for i in range(len(pts)-1):
        a,b=pts[i],pts[i+1]; sl=math.hypot(b[0]-a[0],b[1]-a[1]);
        if acc>=run: break
        fr=min(1,(run-acc)/sl) if sl>0 else 1; e=(a[0]+(b[0]-a[0])*fr,a[1]+(b[1]-a[1])*fr)
        expected=miles[-1][2] and a[0]>=X(len(miles)-2)-1
        if expected: dashed(d,a,e,GOLD,6)
        else: d.line([a,e],fill=BRAND,width=7)
        acc+=sl
    for i,m in enumerate(miles):
        vis=ease(p*len(miles)-i*0.85)
        if vis<=0.02: continue
        col=GOLD if m[2] else BRAND
        d.ellipse([X(i)-12,Y(m[1])-12,X(i)+12,Y(m[1])+12],fill=col)
        f=SG(40); s=pct(m[1]); tx=X(i)-tw(d,s,f)/2; tx=max(x0+20,min(x1-20-tw(d,s,f),tx))
        d.text((tx,Y(m[1])-62),s,font=f,fill=fade(col,vis))
        f2=JB(21,False); lab=m[0]+(" (esperado)" if m[2] else ""); tx2=X(i)-tw(d,lab,f2)/2; tx2=max(x0+14,min(x1-14-tw(d,lab,f2),tx2))
        d.text((tx2,y1-58),lab,font=f2,fill=fade(GOLD if m[2] else MUTED,vis))
# ---------------- grafico de candles no padrao MT5 ----------------
def mt5_chart(d,box,data,nvis,label,extra=12,view=None,lo_hi=None,shade=None,xlabels=None,price_fmt="{:.5f}"):
    x0,y0,x1,y1=box; AX=118
    n=len(data)
    i0,i1=view if view else (0,n+extra)
    pxr=x1-AX; sw=(pxr-x0)/(i1-i0)
    if lo_hi: lo,hi=lo_hi
    else:
        lo=min(c[2] for c in data); hi=max(c[1] for c in data); m=(hi-lo)*0.08; lo-=m; hi+=m
    Y=lambda p:y1-(p-lo)/(hi-lo)*(y1-y0); X=lambda i:x0+(i-i0)*sw
    d.rectangle([x0,y0,x1,y1],fill=(0,0,0))
    for k in range(6):
        yy=y0+(y1-y0)*k/5; dashed(d,(x0,yy),(pxr,yy),(70,70,70),1,2,5)
        pr=hi-(hi-lo)*k/5; d.text((pxr+10,yy-12),price_fmt.format(pr),font=JB(20,False),fill=(200,200,200))
    for k in range(7):
        xx=x0+(pxr-x0)*k/6; dashed(d,(xx,y0),(xx,y1),(70,70,70),1,2,5)
    d.line([(pxr,y0),(pxr,y1)],fill=(110,110,110),width=2)
    if shade:
        a,b,col=shade; d.rectangle([max(x0,X(a)),y0,min(pxr,X(b)),y1],fill=col)
    bw=max(3,sw*0.62)
    for i,c in enumerate(data):
        if i>=nvis or i+1<i0 or i>i1: continue
        xc=X(i)+sw/2; o,h,l,cl=c
        if xc<x0 or xc>pxr: continue
        d.line([(xc,Y(h)),(xc,Y(l))],fill=MT5G,width=2 if bw>5 else 1)
        yt,yb=sorted((Y(o),Y(cl)))
        if cl>=o:
            d.rectangle([xc-bw/2,yt,xc+bw/2,max(yb,yt+1)],outline=MT5G,width=2 if bw>5 else 1,fill=(0,0,0))
        else: d.rectangle([xc-bw/2,yt,xc+bw/2,max(yb,yt+1)],fill=MT5G)
    d.text((x0+14,y0+10),label,font=JB(24),fill=TEXT)
    if xlabels:
        for idx_,txt in xlabels:
            xx=X(idx_)+sw/2
            if x0<xx<pxr-60: d.text((xx-tw(d,txt,JB(19,False))/2,y1+8),txt,font=JB(19,False),fill=MUTED)
    return X,Y,sw,pxr
# ---------------- cenas ----------------
import sys; sys.path.insert(0,".."); from fundo_animado import FundoAnimado
FX=FundoAnimado(W,H,TOTAL+2)
def note(d,txt,y=1440,col=GOLD): d.text((100,y),txt,font=JB(21),fill=col)
def curve(d,pts,col,w,frac=1.0):
    n=max(2,int(len(pts)*frac)); d.line(pts[:n],fill=col,width=w,joint="curve")
    return pts[min(n,len(pts))-1]
def scene0(d,lt,a):
    ctext(d,"POR QUE ACONTECE",JB(32),290,BRAND,a)
    ctext(d,"Lucrou no backtest.",SG(84),360+int((1-a)*30),TEXT,a); ctext(d,"Perdeu na conta real.",SG(84),470+int((1-a)*30),GOLD,a)
    x0,y0,x1,y1=80,640,1000,1330; panel(d,x0,y0,x1,y1)
    fr=ease((lt-0.6)/3.5)
    n=60; px=lambda i:x0+60+i*(x1-x0-120)/(n-1)
    bt=[(px(i),y1-80-(i/(n-1))*430-math.sin(i/3)*12) for i in range(n)]
    rl=[(px(i),y1-80-(i/(n-1))*430-math.sin(i/3)*12) for i in range(22)]
    base=rl[-1][1]
    rl+= [(px(i),base+(i-21)*5.5+math.sin(i/2)*16) for i in range(22,n)]
    for k in range(5): dashed(d,(x0+40,y0+110+k*105),(x1-40,y0+110+k*105),(60,60,60),1,3,6)
    curve(d,bt,BRAND,7,fr)
    if fr>0.3: curve(d,rl,RED,7,min(1,fr))
    d.text((x0+40,y0+24),"RESULTADO ACUMULADO",font=JB(22,False),fill=MUTED)
    if fr>0.9:
        d.text((x1-330,y0+130),"BACKTEST",font=JB(28),fill=BRAND); d.text((x1-290,y1-160),"CONTA REAL",font=JB(28),fill=RED)
def scene1(d,lt,p,a):
    ctext(d,"DIFERENÇA 1  ·  CUSTO",JB(32),290,BRAND,a)
    ctext(d,"O custo come o ganho",SG(66),350,TEXT,a)
    panel(d,80,470,1000,1400)
    rows=[("Ganho no backtest",10,0.00,TEXT),("Spread",-3,0.30,RED),("Comissão",-2,0.48,RED),("Swap",-1,0.58,RED),("Ganho líquido",4,0.72,BRAND)]
    y=520; scale=44; ox=410
    run=0
    for name,v,tt,col in rows:
        vis=ease((p-tt)/0.1)
        d.text((110,y+16),name,font=SG(30,False),fill=fade(MUTED if v<0 else TEXT,max(vis,0.0001)))
        if vis>0:
            if name=="Ganho no backtest": x_a,x_b=ox,ox+10*scale; lab="10 pts"
            elif v<0:
                x_b=ox+(10+run)*scale; x_a=x_b+v*scale; lab=f"{v} pts"
            else: x_a,x_b=ox,ox+4*scale; lab="4 pts"
            d.rounded_rectangle([x_a,y,x_a+(x_b-x_a)*vis,y+64],radius=10,fill=col if col!=TEXT else (90,90,90))
            d.text((max(x_a,x_b)+16,y+10),lab,font=SG(38),fill=fade(col if col!=TEXT else TEXT,vis))
        if v<0: run+=v
        y+=165
def scene2(d,lt,p,a):
    ctext(d,"DIFERENÇA 2  ·  SLIPPAGE",JB(32),290,BRAND,a)
    nvis=int(30*min(1,max(0,(lt-0.2)/(D_cur*0.3))))
    panel(d,80,350,1000,950)
    X,Y,sw,pxr=mt5_chart(d,(110,380,982,880),EURUSD_M1,nvis,"EURUSD,M1",extra=2,xlabels=[(0,"20:50"),(10,"21:00"),(20,"21:10")])
    if nvis>=11:
        xd=X(10)+sw/2; dashed(d,(xd,390),(xd,870),GOLD,2,8,8); d.text((xd+10,420),"DECISÃO DO FED",font=JB(20),fill=GOLD)
    v=ease((p-0.35)/0.15)
    if v>0:
        panel(d,80,980,1000,1400)
        d.text((120,1010),"TICKS REAIS · 21:00:00",font=JB(24),fill=fade(MUTED,v))
        d.text((120,1070),"Preço que você viu",font=SG(36,False),fill=fade(TEXT,v)); d.text((640,1070),"1,08711",font=SG(44),fill=fade(TEXT,v))
        v2=ease((p-0.5)/0.15)
        d.text((120,1160),"Próximo tick (1,1 s depois)",font=SG(36,False),fill=fade(TEXT,v2)); d.text((640,1160),"1,08553",font=SG(44),fill=fade(RED,v2))
        v3=ease((p-0.68)/0.15)
        d.line([(120,1245),(960,1245)],fill=fade(LINE,v3),width=2)
        d.text((120,1275),"Diferença",font=SG(36),fill=fade(GOLD,v3)); d.text((600,1265),"15,8 pips",font=SG(56),fill=fade(GOLD,v3))
    d.text((100,1425),"Fonte: MT5 (FTMO-Server4), dados reais · 09/12 · momento extremo, na notícia",font=JB(19,False),fill=MUTED)
def scene3(d,lt,p,a):
    ctext(d,"DIFERENÇA 3  ·  QUALIDADE DO TESTE",JB(30),290,BRAND,a)
    ctext(d,"Dentro de 1 candle de 1 minuto",SG(52),345,TEXT,a)
    lo,hi=1.0848,1.0874
    def box(y0,y1,title,col):
        panel(d,80,y0,1000,y1); d.text((110,y0+20),title,font=JB(26),fill=col)
        px0,px1,py0,py1=130,950,y0+85,y1-40
        for k in range(4): dashed(d,(px0,py0+(py1-py0)*k/3),(px1,py0+(py1-py0)*k/3),(60,60,60),1,3,6)
        return px0,px1,py0,py1
    # painel 1: OHLC
    px0,px1,py0,py1=box(450,860,"OHLC POR MINUTO · 4 pontos",GOLD)
    Yf=lambda pr:py1-(pr-lo)/(hi-lo)*(py1-py0); Xf=lambda s:px0+s/60*(px1-px0)
    c=EURUSD_M1[10]; pts=[(Xf(0),Yf(c[0])),(Xf(1),Yf(c[1])),(Xf(30),Yf(c[2])),(Xf(60),Yf(c[3]))]
    f1=ease((lt-0.5)/3.0); curve(d,pts,GOLD,6,f1)
    for (xx,yy),n_ in zip(pts,("O","H","L","C")):
        if f1>0.95: d.ellipse([xx-9,yy-9,xx+9,yy+9],fill=GOLD); d.text((xx+(40 if n_=="H" else 14),yy-40 if n_!="L" else yy+6),n_,font=JB(26),fill=GOLD)
    # painel 2: ticks
    px0,px1,py0,py1=box(890,1300,"TICKS REAIS · 60 segundos",BRAND)
    Yf=lambda pr:py1-(pr-lo)/(hi-lo)*(py1-py0)
    tp=[(Xf(i),Yf(b)) for i,b in enumerate(TICKS_BID_1S)]
    f2=ease((p-0.42)/0.35); curve(d,tp,BRAND,4,f2)
    v=ease((p-0.78)/0.15)
    if v>0:
        ctext(d,"OHLC serve: robô que age na abertura do candle",SG(30,False),1330,GOLD,v)
        ctext(d,"Qualquer momento: use ticks reais",SG(34),1380,BRAND,v)
    d.text((100,1445),"Fonte: MT5 (FTMO-Server4), EURUSD, candle M1 de 09/12 21:00 · dados reais",font=JB(19,False),fill=MUTED)
def scene4(d,lt,p,a):
    ctext(d,"DIFERENÇA 4  ·  AJUSTE DEMAIS",JB(32),290,BRAND,a)
    ctext(d,"O robô decorou o passado",SG(58),350,TEXT,a)
    x0,y0,x1,y1=80,470,1000,1360; panel(d,x0,y0,x1,y1)
    n=70; cut=44; px=lambda i:x0+50+i*(x1-x0-100)/(n-1)
    past=[(px(i),y1-90-(i/(cut-1))*520-math.sin(i/2.2)*7) for i in range(cut)]
    last=past[-1][1]
    fut=[(px(i),last+(i-cut+1)*(9)+math.sin(i/1.6)*22) for i in range(cut-1,n)]
    fr=ease((lt-0.4)/3.2); curve(d,past,BRAND,7,fr)
    xs=px(cut-1); dashed(d,(xs,y0+50),(xs,y1-40),GOLD,3,10,10)
    d.text((xs-300,y0+22),"HISTÓRICO OTIMIZADO",font=JB(22),fill=BRAND); d.text((xs+14,y0+22),"FORA DA AMOSTRA",font=JB(22),fill=RED)
    f3=ease((p-0.62)/0.28)
    if f3>0: curve(d,fut,RED,7,f3)
def scene5(d,lt,p,a):
    ctext(d,"O CAMINHO",JB(32),290,BRAND,a)
    ctext(d,"Antes de arriscar dinheiro",SG(60),350,TEXT,a)
    items=[("custos","Teste com custos reais","Inclua spread, comissão e swap no backtest."),("liquido","Olhe o resultado líquido","O que sobra depois de todos os custos."),("demo","Valide em conta demo","Com o robô rodando ao vivo, antes do dinheiro real.")]
    for i,(ic,t1,t2) in enumerate(items):
        v=ease((lt-0.9-i*1.7)/0.5)
        if v<=0: continue
        y=500+i*320; yo=int((1-v)*50); panel(d,90,y+yo,990,y+290+yo)
        badge(d,130,y+36+yo,100,ic,v)
        d.text((130,y+160+yo),t1,font=SG(46),fill=fade(TEXT,v)); d.text((130,y+225+yo),t2,font=SG(30,False),fill=fade(MUTED,v))
def scene6(d,lt,a):
    ctext(d,"ROBÔ SOB MEDIDA",JB(34),300,BRAND,a)
    ctext(d,"Testado do jeito",SG(88),400,TEXT,a); ctext(d,"certo",SG(88),510,GOLD,a)
    ctext(d,"Me chama no Telegram",SG(56),700,MUTED,a)
    v=ease((lt-0.8)/0.5)
    panel(d,120,800,960,1000,"feature"); ctext(d,"@SaulloAlgotrader",SG(84),850,GOLD,v)
    ctext(d,"t.me/SaulloAlgotrader",JB(30,False),1030,MUTED,v)
    ctext(d,"Salva este vídeo e siga @saullo_algotrader",SG(36),1120,BRAND,v)
    f=JB(21,False)
    for i,tx in enumerate(["Conteúdo educacional e informativo. Não é recomendação","de investimento. Trading envolve risco de perda.","Resultados passados não garantem resultados futuros."]):
        ctext(d,tx,f,1330+i*30,(130,130,130),a)
D_cur=1
def frame(t):
    global D_cur
    idx=scene_idx(t); lt=t-starts[idx]; p=lt/D[idx]; D_cur=D[idx]
    a=ease(lt/0.5)
    def cena(d):
        if idx==0: scene0(d,lt,a)
        elif idx==1: scene1(d,lt,p,a)
        elif idx==2: scene2(d,lt,p,a)
        elif idx==3: scene3(d,lt,p,a)
        elif idx==4: scene4(d,lt,p,a)
        elif idx==5: scene5(d,lt,p,a)
        else: scene6(d,lt,a)
    return zona_segura(lambda: FX.aplicar(BG,t),cena,header,captions,CUR,t,idx)
if PREVIEW:
    os.makedirs("previa",exist_ok=True)
    for i in range(N): frame(starts[i]+D[i]*0.9).save(f"previa/c{i}.png")
    print("previa ok",round(TOTAL,1)); raise SystemExit
# ---- audio: voz + efeitos
sr=44100; out=np.zeros(int(TOTAL*sr)+sr,dtype=np.int16)
for i in range(N):
    w=wave.open(f"l{i}.wav"); a_=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16); s=int(starts[i]*sr); out[s:s+len(a_)]=a_
def ld(n):
    w=wave.open(f"sfx/{n}.wav"); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)/32768
WH,KY,TK,CH,IM,SU=[ld(n) for n in ("whoosh","keys","tick","chime","impact","success")]
ev=[(starts[i]-0.2,WH,0.30) for i in range(1,N)]
ev+=[(starts[1]+D[1]*q,TK,0.28) for q in (0.30,0.48,0.58)]+[(starts[1]+D[1]*0.72,CH,0.3)]
ev+=[(starts[2]+D[2]*0.35,TK,0.3),(starts[2]+D[2]*0.68,IM,0.4)]
ev+=[(starts[3]+D[3]*0.42,TK,0.25),(starts[3]+D[3]*0.78,CH,0.3)]
ev+=[(starts[4]+D[4]*0.62,IM,0.45)]
ev+=[(starts[5]+0.9+i*1.7,CH,0.28) for i in range(3)]
ev+=[(starts[6]+0.8,SU,0.30)]
fx=np.zeros(len(out))
for t0,snd,v in ev:
    s=int(t0*sr)
    if 0<=s<len(fx): e=min(len(fx),s+len(snd)); fx[s:e]+=snd[:e-s]*v
mixed=np.clip((out.astype(np.float64)+fx*32767*0.5)*0.85,-32767,32767).astype(np.int16)
wf=wave.open("voz_full.wav","wb");wf.setnchannels(1);wf.setsampwidth(2);wf.setframerate(sr);wf.writeframes(mixed.tobytes());wf.close()
ff=os.environ.get("FFMPEG","ffmpeg")
p_=subprocess.Popen([ff,"-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","voz_full.wav",
 "-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-preset","fast","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart","reel_custos.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for i in range(int(TOTAL*FPS)): p_.stdin.write(frame(i/FPS).tobytes())
p_.stdin.close();p_.wait(); print("ok",round(TOTAL,1))
