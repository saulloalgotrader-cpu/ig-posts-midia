# Reel "Agenda da semana 14-18/12/2026" (voz clone Saullo Professional Clone 01).
# Uso: PREVIEW=1 python render.py -> PNGs de conferencia em previa/ ; python render.py -> video final reel_agenda.mp4
# FONTS aponta para a pasta node_modules/@fontsource (variavel FONTS). Dados de candle em dados.py (MT5 real).
import json, math, os, subprocess, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont
from dados import GBPUSD_H1, EURUSD_H1, USDJPY_H1, EURUSD_M5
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
    d.ellipse([80,150,94,164],fill=BRAND); d.text((108,142),"@saullo_algotrader",font=JB(28,False),fill=MUTED)
    seg=(W-160-(N-1)*8)/N
    for i in range(N):
        x0=80+i*(seg+8); d.rounded_rectangle([x0,196,x0+seg,202],radius=3,fill=BRAND if i<=idx else LINE)
def scene_idx(t):
    idx=0
    for i,s in enumerate(starts):
        if t>=s-0.2: idx=i
    return idx
def captions(d,t,idx):
    s=starts[idx]; dur=D[idx]; words=L[idx].split(" ")
    chunks=[" ".join(words[i:i+4]) for i in range(0,len(words),4)]
    k=min(len(chunks)-1,int(max(0,t-s)/dur*len(chunks)))
    f=SG(52); txt=chunks[k]; w=tw(d,txt,f); x=(W-w)/2; y=1560
    d.rounded_rectangle([x-28,y-14,x+w+28,y+78],radius=20,fill=(0,0,0,170)); d.text((x,y),txt,font=f,fill=TEXT)
def panel(d,x0,y0,x1,y1): d.rounded_rectangle([x0,y0,x1,y1],radius=26,fill=PANEL,outline=LINE,width=2)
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
BOE=dict(tag="BANCO DA INGLATERRA  ·  QUI 09:00",title="Taxa básica (Bank Rate), marcos das decisões",
 miles=[("INÍCIO 2026",3.75,False),("NOV/26",4.00,False),("QUI 17/12",4.25,True)],data=GBPUSD_H1,lab="GBPUSD,H1",
 A=("CENÁRIO · alta para 4,25% como esperado: já precificada",GOLD,0.0),B=("CENÁRIO · se segurar: libra tende a perder força",RED,-1))
ECB=dict(tag="BANCO CENTRAL EUROPEU  ·  QUI 10:15",title="Taxa de depósito, marcos das decisões",
 miles=[("INÍCIO 2026",2.00,False),("HOJE",2.50,False),("QUI 17/12",2.75,True)],data=EURUSD_H1,lab="EURUSD,H1",
 A=("CENÁRIO · 2,75% como esperado: já precificado",GOLD,0.0),B=("CENÁRIO · se vier diferente: euro tende a reagir forte",UP,2))
BOJ=dict(tag="BANCO DO JAPÃO  ·  SEX (SEM HORÁRIO)",title="Taxa de juros de curto prazo, marcos das decisões",
 miles=[("INÍCIO 2026",0.75,False),("JUN/26",1.00,False),("HOJE",1.25,False),("SEX 18/12",1.50,True)],data=USDJPY_H1,lab="USDJPY,H1",
 A=("CENÁRIO · alta para 1,50% esperada: já precificada",GOLD,0.0),B=("CENÁRIO · se segurar: iene tende a enfraquecer (USD/JPY sobe)",UP,1))
def bank_scene(d,lt,p,S,a):
    ctext(d,S["tag"],JB(30),262,BRAND,a)
    rate_chart(d,(80,330,1000,790),S["miles"],min(1,lt/(D_cur*0.45)),S["title"])
    box=(80,830,1000,1330); panel(d,80,810,1000,1480)
    nvis=int(48*min(1,max(0,(lt-0.2)/(D_cur*0.35))))
    X,Y,sw,pxr=mt5_chart(d,(110,850,982,1260),S["data"],nvis,S["lab"],extra=12,price_fmt="{:.3f}" if "JPY" in S["lab"] else "{:.5f}",xlabels=[(0,"10/12"),(24,"11/12")])
    if nvis>=48:
        xd=X(53)+sw/2; dashed(d,(xd,860),(xd,1250),GOLD,2,8,8); d.text((xd-36,866),"DECISÃO",font=JB(18),fill=GOLD)
        last=S["data"][-1][3]; xl=X(47)+sw/2; yl=Y(last); fr=ease((lt/D_cur-0.55)/0.18)
        for key in ("A","B"):
            txt,col,dr=S[key]
            if key=="A": arrow(d,(xl+10,yl),(xl+4*sw,yl-14),col,4,fr)
            else:
                if dr==2: arrow(d,(xl+10,yl),(xl+4*sw,yl-75),UP,4,fr); arrow(d,(xl+10,yl),(xl+4*sw,yl+75),RED,4,fr)
                else: arrow(d,(xl+10,yl),(xl+4*sw,yl+dr*-75),col,5,fr)
        d.text((100,1312),S["A"][0] if fr>0 else "",font=SG(28,False),fill=GOLD)
        fr2=ease((lt/D_cur-0.7)/0.15)
        if fr2>0: d.text((100,1362),S["B"][0],font=SG(28),fill=fade(S["B"][1] if S["B"][2]!=2 else GOLD,fr2))
    d.text((100,1420),"Fonte: MT5 (FTMO-Server4), dados reais · taxas: bancos centrais e Reuters",font=JB(19,False),fill=MUTED)
BARS={}
def frame(t):
    global D_cur
    idx=scene_idx(t); lt=t-starts[idx]; p=lt/D[idx]; D_cur=D[idx]; im=BG.copy(); d=ImageDraw.Draw(im,"RGBA")
    header(d,idx); a=ease(lt/0.5)
    if idx==0:
        ctext(d,"AGENDA DA SEMANA  ·  14 A 18/12",JB(32),320,BRAND,a)
        ctext(d,"A semana dos",SG(104),400+int((1-a)*40),TEXT,a); ctext(d,"bancos centrais",SG(104),520+int((1-a)*40),GOLD,a)
        cards=[("INGLATERRA","Banco da Inglaterra","QUI 17/12 · 09:00"),("ZONA DO EURO","Banco Central Europeu","QUI 17/12 · 10:15"),("JAPÃO","Banco do Japão","SEX 18/12")]
        for i,(c1,c2,c3) in enumerate(cards):
            v=ease((lt-1.4-i*1.6)/0.5); y=760+i*220
            if v<=0: continue
            panel(d,100+int((1-v)*60),y,980,y+190); xo=int((1-v)*60)
            d.text((140+xo,y+22),c1,font=JB(26),fill=fade(BRAND,v)); d.text((140+xo,y+66),c2,font=SG(48),fill=fade(TEXT,v)); d.text((140+xo,y+130),c3,font=JB(30,False),fill=fade(GOLD,v))
    elif idx in (1,2,3): bank_scene(d,lt,p,[BOE,ECB,BOJ][idx-1],a)
    elif idx==4:
        ctext(d,"ANTES DISSO, NOS EUA",JB(32),320,BRAND,a)
        days=[("SEG",None),("TER","PPI\n10:30"),("QUA","Varejo\n10:30"),("QUI","BoE 09:00\nBCE 10:15"),("SEX","BoJ")]
        for i,(dn,ev) in enumerate(days):
            x=90+i*180; on=(i==1 and lt>0.5) or (i==2 and lt>2.6); dim=i>=3
            d.rounded_rectangle([x,520,x+160,860],radius=18,fill=(30,40,34) if on else PANEL,outline=GOLD if on else LINE,width=3)
            d.text((x+80-tw(d,dn,SG(40))/2,545),dn,font=SG(40),fill=GOLD if on else (MUTED if i!=0 else (90,90,90)))
            if ev and (on or dim):
                for k,ln in enumerate(ev.split("\n")):
                    f=SG(32) if i in (1,2) else JB(17,False)
                    d.text((x+80-tw(d,ln,f)/2,640+k*(48 if i in (1,2) else 30)),ln,font=f,fill=TEXT if on else MUTED)
        if lt>0.5: ctext(d,"Terça: inflação ao produtor (PPI) dos EUA",SG(40),950,TEXT,ease((lt-0.5)/0.4))
        if lt>2.6: ctext(d,"Quarta: vendas no varejo dos EUA",SG(40),1015,TEXT,ease((lt-2.6)/0.4))
        ctext(d,"Horários de Brasília · consenso: ainda não confirmado",JB(22,False),1100,MUTED,a)
    elif idx==5:
        ctext(d,"JANELA DE NOTÍCIA  ·  FED 09/12",JB(32),262,BRAND,a)
        panel(d,80,330,1000,1250)
        nvis=int(60*min(1,max(0,(lt-0.2)/(D[5]*0.4)))); z=ease((p-0.5)/0.3)
        # zoom: vista passa de 0..60+6 para 24..43 e escala vertical acompanha
        vi0=0+24*z; vi1=66-(66-43)*z
        win=EURUSD_M5[24:43]; lo_f=min(c[2] for c in EURUSD_M5); hi_f=max(c[1] for c in EURUSD_M5)
        lo_w=min(c[2] for c in win); hi_w=max(c[1] for c in win)
        lo=lo_f+(lo_w-lo_f)*z; hi=hi_f+(hi_w-hi_f)*z; m=(hi-lo)*0.06
        shv=ease((lt-0.8)/0.5)
        shade=(27,37,(0,255,136,int(50*shv))) if shv>0 else None
        X,Y,sw,pxr=mt5_chart(d,(110,350,982,1170),EURUSD_M5,nvis,"EURUSD,M5",extra=6,view=(vi0,vi1),lo_hi=(lo-m,hi+m),shade=shade,
            xlabels=[(0,"13:30"),(30,"16:00"),(59,"18:25")])
        if shv>0.5:
            xs_=X(27)+sw/2; lx=max(300,xs_+8); d.text((lx,372),"JANELA DE NOTÍCIA",font=JB(24),fill=fade(BRAND,shv))
            d.text((lx,404),"15 min antes a 30 min depois",font=JB(18,False),fill=fade(MUTED,shv))
        if nvis>=31:
            xd=X(30)+sw/2; dashed(d,(xd,430),(xd,1160),GOLD,2,8,8); d.text((xd+8,1130),"FED 16:00",font=JB(20),fill=GOLD)
        if p>0.55:
            ctext(d,"volatilidade explode no anúncio",SG(40),1275,GOLD,ease((p-0.55)/0.15))
        d.text((100,1215),"Fonte: MT5 (FTMO-Server4), dados reais · horário de Brasília",font=JB(19,False),fill=MUTED)
        if p>0.72: ctext(d,"Quem opera com robô: revise a janela de notícia",SG(38,False),1340,TEXT,ease((p-0.72)/0.15))
    else:
        ctext(d,"FALA COMIGO",JB(34),300,BRAND,a)
        ctext(d,"Robô com filtro",SG(92),400,TEXT,a); ctext(d,"de notícia?",SG(92),510,TEXT,a)
        ctext(d,"Me chama no Telegram",SG(56),700,MUTED,a)
        v=ease((lt-0.8)/0.5)
        panel(d,120,800,960,1000); ctext(d,"@SaulloAlgotrader",SG(84),850,GOLD,v)
        ctext(d,"t.me/SaulloAlgotrader",JB(30,False),1030,MUTED,v)
        ctext(d,"Salva este vídeo e siga @saullo_algotrader",SG(36),1120,BRAND,v)
        f=JB(21,False)
        for i,tx in enumerate(["Conteúdo educacional e informativo. Não é recomendação","de investimento. Trading envolve risco de perda.","Resultados passados não garantem resultados futuros."]):
            ctext(d,tx,f,1330+i*30,(130,130,130),a)
    captions(d,t,idx)
    return im
if PREVIEW:
    os.makedirs("previa",exist_ok=True)
    for i in range(N): frame(starts[i]+D[i]*0.92).save(f"previa/c{i}.png")
    frame(starts[5]+D[5]*0.35).save("previa/c5b.png"); frame(starts[0]+D[0]*0.5).save("previa/c0b.png")
    print("previa ok",round(TOTAL,1)); raise SystemExit
# ---- audio: voz + efeitos reais
sr=44100; out=np.zeros(int(TOTAL*sr)+sr,dtype=np.int16)
for i in range(N):
    w=wave.open(f"l{i}.wav"); a_=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16); s=int(starts[i]*sr); out[s:s+len(a_)]=a_
def ld(n):
    w=wave.open(f"sfx/{n}.wav"); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)/32768
WH,KY,TK,CH,IM,SU=[ld(n) for n in ("whoosh","keys","tick","chime","impact","success")]
ev=[(starts[i]-0.2,WH,0.30) for i in range(1,N)]
ev+=[(starts[0]+1.4+i*1.6,TK,0.28) for i in range(3)]
for i in (1,2,3): ev+=[(starts[i]+D[i]*0.45,CH,0.30),(starts[i]+D[i]*0.55,TK,0.22)]
ev+=[(starts[4]+0.5,TK,0.3),(starts[4]+2.6,TK,0.3)]
ev+=[(starts[5]+0.8,CH,0.3),(starts[5]+D[5]*0.4+0.2,IM,0.45)]
ev+=[(starts[6]+0.8,SU,0.30)]
fx=np.zeros(len(out))
for t0,snd,v in ev:
    s=int(t0*sr)
    if 0<=s<len(fx): e=min(len(fx),s+len(snd)); fx[s:e]+=snd[:e-s]*v
mixed=np.clip((out.astype(np.float64)+fx*32767*0.5)*0.85,-32767,32767).astype(np.int16)
wf=wave.open("voz_full.wav","wb");wf.setnchannels(1);wf.setsampwidth(2);wf.setframerate(sr);wf.writeframes(mixed.tobytes());wf.close()
ff=os.environ.get("FFMPEG","ffmpeg")
p_=subprocess.Popen([ff,"-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","voz_full.wav",
 "-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-preset","fast","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart","reel_agenda.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for i in range(int(TOTAL*FPS)): p_.stdin.write(frame(i/FPS).tobytes())
p_.stdin.close();p_.wait(); print("ok",round(TOTAL,1))
