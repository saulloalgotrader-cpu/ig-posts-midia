# Reel - montado por montar.py (voz do Saullo gerada por ele no ElevenLabs, mp3 cortado por falas).
# Uso: PREVIEW=1 python render.py -> PNGs de conferencia em previa/ ; python render.py -> video final reel_agenda.mp4
# FONTS aponta para a pasta node_modules/@fontsource (variavel FONTS). Dados de candle em dados.py (MT5 real).
import json, math, os, subprocess, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont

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
def lift(hot): return -int(round(5*hot))
def panel(d,x0,y0,x1,y1,variant="base",hot=0.0,alpha=1.0):
    """card do site; hot=0..1 reproduz o hover (sobe 5 px, borda neon e luz ao redor); alpha=0..1 entrada"""
    x0,y0,x1,y1=int(x0),int(y0),int(x1),int(y1); im,m=_card(x1-x0,y1-y0,variant)
    y0+=lift(hot); y1+=lift(hot)
    gk=max(70 if variant=="feature" else 0,int(150*hot))
    if gk>0:
        pad=90; gw,gh=x1-x0+2*pad,y1-y0+2*pad
        gl=Image.new("L",(gw,gh),0); ImageDraw.Draw(gl).rounded_rectangle([pad,pad+(20 if hot==0 else 0),pad+x1-x0,pad+y1-y0+(20 if hot==0 else 0)],radius=26,fill=int(gk*alpha))
        gl=gl.filter(ImageFilter.GaussianBlur(26 if hot==0 else 22)); CUR[0].paste(Image.new("RGB",gl.size,BRAND),(x0-pad,y0-pad),gl)
    mm=m if alpha>=1 else m.point(lambda v:int(v*alpha))
    CUR[0].paste(im,(x0,y0),mm)
    if hot>0: ImageDraw.Draw(CUR[0],"RGBA").rounded_rectangle([x0,y0,x1-1,y1-1],radius=26,outline=(*BRAND,int(255*hot)),width=3)
def badge(d,x,y,size,label,v=1.0):
    x,y=int(x),int(y)
    gl=Image.new("L",(size+80,size+80),0); ImageDraw.Draw(gl).rounded_rectangle([40,40,40+size,40+size],radius=int(size*0.3),fill=int(90*v)); gl=gl.filter(ImageFilter.GaussianBlur(14))
    CUR[0].paste(Image.new("RGB",gl.size,BRAND),(x-40,y-40),gl)
    arr=np.zeros((size,size,3),float); yy,xx=np.mgrid[0:size,0:size]; t=(xx+yy)/(2*size)
    al=(0.20+(0.05-0.20)*t)*v; arr[:]=(23,23,23); arr=arr*(1-al[...,None])+np.array(BRAND,float)*al[...,None]
    b=Image.fromarray(arr.astype("uint8")); db=ImageDraw.Draw(b); r=int(size*0.3)
    db.rounded_rectangle([0,0,size-1,size-1],radius=r,outline=tuple(int(23+(BRAND[i]-23)*0.35*v) for i in range(3)),width=2)
    CUR[0].paste(b,(x,y),_rr(size,size,r))
    if label in ("custos","liquido","demo","clip","file","code","box","queda","volta","lista"): return icone(d,label,x,y,size,v)
    f=SG(int(size*0.55)); d.text((x+size/2-tw(d,label,f)/2,y+size/2-f.size*0.62),label,font=f,fill=fade(BRAND,v))
def icone(d,nome,x,y,s,v):
    c=fade(BRAND,v); w=max(4,s//18); u=s/24.0; P=lambda a,b:(x+a*u,y+b*u)
    def ln(*fl):
        pts=list(zip(fl[::2],fl[1::2])); d.line([P(*p) for p in pts],fill=c,width=w,joint="curve"); [d.ellipse([P(*p)[0]-w/2,P(*p)[1]-w/2,P(*p)[0]+w/2,P(*p)[1]+w/2],fill=c) for p in (pts[0],pts[-1])]
    if nome=="custos":    # moedas
        d.ellipse([*P(5,5),*P(19,19)],outline=c,width=w); f=SG(int(s*0.42)); d.text((x+s/2-tw(d,"$",f)/2,y+s/2-f.size*0.62),"$",font=f,fill=c)
    elif nome=="clip":
        d.rounded_rectangle([*P(6,4),*P(18,21)],radius=int(u*1.5),outline=c,width=w); d.rounded_rectangle([*P(9,2.5),*P(15,6)],radius=int(u),outline=c,width=w); ln(9,11,15,11); ln(9,15,15,15)
    elif nome=="file":
        ln(7,3,14,3,19,8,19,21,7,21,7,3); ln(14,3,14,8,19,8); ln(10,13,16,13); ln(10,17,16,17)
    elif nome=="code":
        ln(8,7,3,12,8,17); ln(16,7,21,12,16,17); ln(14,5,10,19)
    elif nome=="box":
        ln(12,3,20,7.5,20,16.5,12,21,4,16.5,4,7.5,12,3); ln(4,7.5,12,12,20,7.5); ln(12,12,12,21)
    elif nome=="queda":
        ln(3,6,9,12,13,8,21,17); ln(21,11,21,17,15,17)
    elif nome=="volta":
        d.arc([*P(4,4),*P(20,20)],start=30,end=330,fill=c,width=w); ln(18,2,20,8,14,8)
    elif nome=="lista":
        ln(9,7,20,7); ln(9,12,20,12); ln(9,17,20,17); ln(4,7,4.2,7); ln(4,12,4.2,12); ln(4,17,4.2,17)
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
