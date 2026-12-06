# Reel B2 (overfitting). Uso: PREVIEW=1 python render.py  -> so PNGs de conferencia (usa voz_estimada.json)
#                            python render.py            -> video final (usa voz.json e l0..l5.wav)
import json, math, os, random, subprocess, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont
PREVIEW=bool(os.environ.get("PREVIEW"))
W,H,FPS=1080,1920,24
FD="node_modules/@fontsource/"
BG0=(11,11,11);BG1=(26,26,26);PANEL=(23,23,23);LINE=(48,48,48);TEXT=(240,240,240);MUTED=(150,150,150)
BRAND=(0,255,136);GOLD=(245,184,61);RED=(255,84,112);UP=(45,212,191);GLOW=(0,70,36)
def SG(s,b=True): return ImageFont.truetype(FD+f"space-grotesk/files/space-grotesk-latin-{'700' if b else '500'}-normal.woff",s)
def JB(s,b=True): return ImageFont.truetype(FD+f"jetbrains-mono/files/jetbrains-mono-latin-{'700' if b else '400'}-normal.woff",s)
V=json.load(open("voz_estimada.json" if PREVIEW else "voz.json",encoding="utf8")); L=V["lines"]; D=V["durs"]
PAD=0.35; starts=[]; t=0.4
for d in D: starts.append(t); t+=d+PAD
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
def wrap(d,text,f,mw):
    out,cur=[],""
    for w in text.split(" "):
        tt=(cur+" "+w).strip()
        if tw(d,tt,f)<=mw: cur=tt
        else: out.append(cur);cur=w
    if cur: out.append(cur)
    return out
def header(d,idx):
    d.ellipse([80,150,94,164],fill=BRAND); d.text((108,142),"@saullo_algotrader",font=JB(28,False),fill=MUTED)
    seg=(W-160-5*8)/6
    for i in range(6):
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
    f=SG(52); txt=chunks[k]; w=tw(d,txt,f); x=(W-w)/2; y=1480
    d.rounded_rectangle([x-28,y-14,x+w+28,y+78],radius=20,fill=(0,0,0,170)); d.text((x,y),txt,font=f,fill=TEXT)
def panel(d,x0,y0,x1,y1): d.rounded_rectangle([x0,y0,x1,y1],radius=26,fill=PANEL,outline=LINE,width=2)
def poly(d,pts,col,w=6):
    if len(pts)>1: d.line(pts,fill=col,width=w,joint="curve")
# dados ilustrativos (sementes fixas = resultado sempre igual)
rs=random.Random(11)
BT=[0.0]; RL=[0.0]
for i in range(1,60):
    s=0.55+rs.uniform(-.25,.25); BT.append(BT[-1]+s); RL.append(RL[-1]+ (s if i<30 else rs.uniform(-.55,.2)))
rp=random.Random(5); PX=[i/11 for i in range(12)]; PY=[0.25+0.5*x+rp.uniform(-.16,.16) for x in PX]
LIN=np.polyfit(PX,PY,1)
rb=random.Random(23); BARS=[rb.gauss(0,1) for _ in range(40)]
def frame(t):
    idx=scene_idx(t); lt=t-starts[idx]; p=lt/D[idx]; im=BG.copy(); d=ImageDraw.Draw(im,"RGBA")
    header(d,idx); a=ease(lt/0.5)
    if idx==0:
        ctext(d,"OVERFITTING",JB(34),320,BRAND,a)
        ctext(d,"Backtest lindo,",SG(100),420+int((1-a)*40),TEXT,a)
        ctext(d,"conta real fraca?",SG(100),540+int((1-a)*40),GOLD,a)
        X0,X1,Y0,Y1=130,950,780,1230; panel(d,100,740,980,1340)
        n=int(60*min(1,lt/3.5)); lo=min(min(BT),min(RL)); hi=max(BT)
        pt=lambda arr,i:(X0+i*(X1-X0)/59,Y1-(arr[i]-lo)/(hi-lo)*(Y1-Y0))
        poly(d,[pt(BT,i) for i in range(n)],UP)
        if n>30: poly(d,[pt(RL,i) for i in range(29,n)],RED)
        d.text((130,1285),"Backtest",font=SG(32),fill=UP); d.text((330,1285),"Conta real",font=SG(32),fill=RED)
        d.text((700,1295),"DADOS ILUSTRATIVOS",font=JB(20,False),fill=MUTED)
    elif idx==1:
        ctext(d,"O ROBÔ DECORA O PASSADO",JB(34),320,BRAND,a)
        panel(d,100,460,980,1130); X0,X1,Y0,Y1=150,930,500,1090
        mp=lambda x,y:(X0+x*(X1-X0),Y1-y*(Y1-Y0))
        nd=int(12*min(1,lt/2.2)+0.0001)
        for i in range(nd):
            x,y=mp(PX[i],PY[i]); d.ellipse([x-9,y-9,x+9,y+9],fill=TEXT)
        if p>0.40:
            k=int(12*min(1,(p-0.40)/0.2)+0.0001)
            poly(d,[mp(PX[i],PY[i]) for i in range(max(k,1))],GOLD)
        if p>0.72:
            poly(d,[mp(x,float(np.polyval(LIN,x))) for x in (0,1)],UP)
        d.text((150,1150),"Dourada: passa por todos os pontos",font=SG(34),fill=GOLD) if p>0.5 else None
        d.text((150,1200),"Reta: o padrão simples",font=SG(34),fill=UP) if p>0.72 else None
        d.text((700,1090-10),"",font=JB(20,False),fill=MUTED)
        d.text((620,1100),"DADOS ILUSTRATIVOS",font=JB(20,False),fill=MUTED)
    elif idx==2:
        ctext(d,"MAIS TESTES, MAIS SORTE",JB(34),320,BRAND,a)
        panel(d,100,460,980,1130); base=800; n=int(40*min(1,lt/(D[2]*0.75))); n=max(n,0)
        for i in range(n):
            x=130+i*20; h=BARS[i]*95; d.rectangle([x,base-max(h,0),x+13,base-min(h,0)],fill=(120,120,120))
        if n>=40:
            bi=max(range(40),key=lambda i:BARS[i]); x=130+bi*20; h=BARS[bi]*95
            d.rectangle([x,base-h,x+13,base],fill=GOLD)
        d.line([(120,base),(960,base)],fill=LINE,width=2)
        d.text((130,1000),"combinações testadas",font=SG(34,False),fill=MUTED); d.text((560,985),str(n),font=JB(70),fill=TEXT)
        if n>=40: ctext(d,"a melhor pode ser só sorte",SG(50),1170,GOLD,ease((p-0.75)/0.15))
        d.text((620,1100),"DADOS ILUSTRATIVOS",font=JB(20,False),fill=MUTED)
    elif idx==3:
        ctext(d,"O CAMPO FORWARD NO MT5",JB(34),320,BRAND,a)
        wL=int(780*2/3); x0=100; y0=520
        if lt>0.3:
            d.rounded_rectangle([x0,y0,x0+wL,y0+140],radius=16,fill=(0,45,26),outline=BRAND,width=3)
            d.text((x0+24,y0+44),"Otimização",font=SG(40),fill=BRAND)
        if lt>1.6:
            d.rounded_rectangle([x0+wL+10,y0,x0+780+100,y0+140],radius=16,fill=(60,44,10),outline=GOLD,width=3)
            d.text((x0+wL+34,y0+44),"Forward",font=SG(40),fill=GOLD)
        if lt>0.8: d.text((x0,y0+165),"histórico que o robô conhece",font=SG(30,False),fill=MUTED)
        if lt>2.0: d.text((x0+wL-80,y0+205),"parte mais recente, nunca vista",font=SG(30,False),fill=GOLD)
        for i,tx in enumerate(["No","1/2","1/3","1/4","Custom"]):
            cx=100+i*180; on=(tx=="1/3" and lt>3.0)
            d.rounded_rectangle([cx,860,cx+150,940],radius=16,fill=PANEL,outline=GOLD if on else LINE,width=3)
            d.text((cx+75-tw(d,tx,JB(34))/2,882),tx,font=JB(34),fill=GOLD if on else MUTED)
        d.text((100,970),"opções do campo Forward",font=SG(30,False),fill=MUTED)
    elif idx==4:
        ctext(d,"COMO LER O RESULTADO",JB(34),320,BRAND,a)
        panel(d,100,420,980,1010); base=940
        h1=int(380*ease(lt/0.8)); h2=int(120*ease((lt-1.6)/0.8))
        d.rectangle([250,base-h1,450,base],fill=UP); d.rectangle([630,base-max(h2,2),830,base],fill=RED if lt>1.6 else LINE)
        d.text((260,base+14),"Otimização",font=SG(30),fill=MUTED); d.text((660,base+14),"Forward",font=SG(30),fill=MUTED)
        ctext(d,"queda grande = desconfie",SG(54),1060,TEXT,ease((lt-2.6)/0.5))
        al=ease((lt-4.0)/0.5)
        for i,ln in enumerate(wrap(d,"Ajustou olhando o forward? Ele deixa de ser um teste cego.",SG(38,False),880)): ctext(d,ln,SG(38,False),1150+i*52,GOLD,al)
    else:
        ctext(d,"SALVA E COMENTA",JB(34),320,BRAND,a)
        ctext(d,"Comenta",SG(110),470,TEXT,a); ctext(d,"ROBÔ",SG(200),600,GOLD,a)
        ctext(d,"para falar do seu projeto",SG(46,False),860,MUTED,a); ctext(d,"Siga @saullo_algotrader",SG(46),960,BRAND,a)
        f=JB(22,False)
        for i,tx in enumerate(["Conteúdo educacional e informativo.","Não é recomendação de investimento.","Trading envolve risco de perda. Resultados","passados não garantem resultados futuros."]):
            ctext(d,tx,f,1200+i*32,(130,130,130),a)
    captions(d,t,idx)
    return im
if PREVIEW:
    os.makedirs("previa",exist_ok=True)
    for i in range(6): frame(starts[i]+D[i]*0.85).save(f"previa/c{i}.png")
    print("previa ok",round(TOTAL,1)); raise SystemExit
# ---- audio: voz + efeitos reais (sfx/*.wav, gerados por el_sfx.py no reel B1)
sr=44100; out=np.zeros(int(TOTAL*sr)+sr,dtype=np.int16)
for i in range(6):
    w=wave.open(f"l{i}.wav"); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16); s=int(starts[i]*sr); out[s:s+len(a)]=a
def ld(n):
    w=wave.open(f"sfx/{n}.wav"); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)/32768
WH,KY,TK,CH,IM,SU=[ld(n) for n in ("whoosh","keys","tick","chime","impact","success")]
ev=[(starts[i]-0.2,WH,0.30) for i in range(1,6)]
ev+=[(starts[1]+0.3+k*0.18,TK,0.20) for k in range(12)]                 # pontos aparecendo
ev+=[(starts[2]+k*(D[2]*0.75/40)*3,TK,0.16) for k in range(13)]        # combinacoes testadas
ev+=[(starts[2]+D[2]*0.75,CH,0.35),(starts[3]+1.6,CH,0.30),(starts[3]+3.0,TK,0.30)]
ev+=[(starts[4]+1.6,IM,0.45),(starts[5]+0.9,SU,0.30)]
fx=np.zeros(len(out))
for t0,snd,v in ev:
    s=int(t0*sr)
    if 0<=s<len(fx): e=min(len(fx),s+len(snd)); fx[s:e]+=snd[:e-s]*v
mixed=np.clip((out.astype(np.float64)+fx*32767*0.5)*0.85,-32767,32767).astype(np.int16)
wf=wave.open("voz_full.wav","wb");wf.setnchannels(1);wf.setsampwidth(2);wf.setframerate(sr);wf.writeframes(mixed.tobytes());wf.close()
ff=os.environ.get("FFMPEG","ffmpeg")
p=subprocess.Popen([ff,"-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","voz_full.wav",
 "-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-preset","fast","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart","reel_b2.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for i in range(int(TOTAL*FPS)): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close();p.wait(); print("ok",round(TOTAL,1))
