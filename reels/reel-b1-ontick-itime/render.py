import json, math, random, subprocess, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,24
FD="node_modules/@fontsource/"
BG0=(11,11,11);BG1=(26,26,26);PANEL=(23,23,23);LINE=(48,48,48);TEXT=(240,240,240);MUTED=(150,150,150)
BRAND=(0,255,136);GOLD=(245,184,61);RED=(255,84,112);UP=(45,212,191);GLOW=(0,70,36)
def SG(s,b=True): return ImageFont.truetype(FD+f"space-grotesk/files/space-grotesk-latin-{'700' if b else '500'}-normal.woff",s)
def JB(s,b=True): return ImageFont.truetype(FD+f"jetbrains-mono/files/jetbrains-mono-latin-{'700' if b else '400'}-normal.woff",s)
V=json.load(open("voz.json")); L=V["lines"]; D=V["durs"]
PAD=0.35
starts=[];t=0.4
for d in D: starts.append(t); t+=d+PAD
TOTAL=t+0.5
# audio concat
sr=44100
import sfx  # (so a funcao mix e usada)
out=np.zeros(int(TOTAL*sr)+sr,dtype=np.int16)
for i in range(len(L)):
    w=wave.open(f"l{i}.wav"); fr=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16)
    if fr!=sr:
        a=np.interp(np.arange(0,len(a),fr/sr),np.arange(len(a)),a).astype(np.int16)
    s=int(starts[i]*sr); out[s:s+len(a)]=a
# efeitos sonoros reais (ElevenLabs, pasta sfx/), poucos e discretos
def ld(n):
    w=wave.open(f"sfx/{n}.wav"); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)/32768
WH,KY,TK,CH,IM,SU=[ld(n) for n in ("whoosh","keys","tick","chime","impact","success")]
ev=[]
for i in range(1,6): ev.append((starts[i]-0.2,WH,0.30))
for k in range(10): ev.append((starts[1]+0.6+k*0.55,TK,0.22))                  # contador de execucoes
for i in range(5): ev.append((starts[2]+i/2.2,TK,0.20))                        # caixas de horario
for k in range(12): ev.append((starts[3]+0.2+k*0.2,KY,0.28))                   # digitacao do codigo
for q in (0.4,0.7): ev.append((starts[3]+q*D[3],CH,0.35))                      # destaque de linha
ev.append((starts[4]+0.1,IM,0.45))
ev.append((starts[5]+0.9,SU,0.30))
fx=sfx.mix(ev,TOTAL)[:len(out)]
mixed=out.astype(np.float64)+fx*32767*0.5
mixed=np.clip(mixed*0.85,-32767,32767).astype(np.int16)
wf=wave.open("voz_full.wav","wb");wf.setnchannels(1);wf.setsampwidth(2);wf.setframerate(sr);wf.writeframes(mixed.tobytes());wf.close()

def bg():
    ys=np.linspace(0,1,H)[:,None];xs=np.linspace(0,1,W)[None,:]
    img=np.array(BG1,float)[None,None,:]*(1-ys[...,None])+np.array(BG0,float)[None,None,:]*ys[...,None]
    img=np.broadcast_to(img,(H,W,3)).copy()
    g=np.exp(-(((xs-.95)**2)/.12+((ys-.02)**2)/.05))[...,None]
    img+=g*np.array(GLOW,float)*.9
    im=Image.fromarray(np.clip(img,0,255).astype("uint8"))
    d=ImageDraw.Draw(im,"RGBA")
    for gx in range(0,W,90): d.line([(gx,0),(gx,H)],fill=(90,90,90,14))
    for gy in range(0,H,90): d.line([(0,gy),(W,gy)],fill=(90,90,90,14))
    return im
BG=bg()
def ease(p): p=max(0,min(1,p)); return 1-(1-p)**3
def tw(d,t,f): return d.textlength(t,font=f)
def wrap(d,text,f,mw):
    lines,cur=[],""
    for w in text.split(" "):
        t=(cur+" "+w).strip()
        if tw(d,t,f)<=mw: cur=t
        else: lines.append(cur);cur=w
    if cur: lines.append(cur)
    return lines
def fade(c,a): return tuple(int(BG0[i]+(c[i]-BG0[i])*a) for i in range(3))
def ctext(d,text,f,y,fill,a=1):
    d.text(((W-tw(d,text,f))/2,y),text,font=f,fill=fade(fill,a))
def candles(d,x0,y0,n,p,seed=1,hh=260):
    r=random.Random(seed);y=y0
    for i in range(n):
        if i/n>p: break
        x=x0+i*52;st=r.randint(-34,26);o=y;c=y+st;y=c
        hi=min(o,c)-r.randint(10,36);lo=max(o,c)+r.randint(10,36)
        col=UP if c<o else RED
        d.line([(x,hi),(x,lo)],fill=col,width=4)
        d.rectangle([x-16,min(o,c),x+16,max(o,c)+4],fill=col)
CODE=["static datetime ultimaBarra = 0;","","datetime barra = iTime(_Symbol, _Period, 0);","if(barra == ultimaBarra) return;","ultimaBarra = barra;"]
def code_panel(d,t_in,hl,y0=520):
    d.rounded_rectangle([60,y0,W-60,y0+520],radius=26,fill=PANEL,outline=LINE,width=2)
    for k,c in enumerate([RED,GOLD,BRAND]): d.ellipse([92+k*40,y0+30,112+k*40,y0+50],fill=c)
    d.text((W-60-30-tw(d,"OnTick()",JB(24,False)),y0+26),"OnTick()",font=JB(24,False),fill=MUTED)
    total=sum(len(c) for c in CODE); shown=int(total*min(1,t_in)); y=y0+90; n=0
    for i,line in enumerate(CODE):
        txt=line[:max(0,shown-n)]; n+=len(line)
        if hl is not None and i==hl and line:
            d.rounded_rectangle([76,y-6,W-76,y+54],radius=10,fill=(0,60,34))
        kw=BRAND if hl is not None and i==hl else TEXT
        d.text((100,y),txt,font=JB(31),fill=kw); y+=82
def header(d,t,idx):
    d.ellipse([80,150,94,164],fill=BRAND)
    d.text((108,142),"@saullo_algotrader",font=JB(28,False),fill=MUTED)
    seg=(W-160-5*8)/6
    for i in range(6):
        x0=80+i*(seg+8)
        d.rounded_rectangle([x0,196,x0+seg,202],radius=3,fill=BRAND if i<=idx else LINE)
def scene_idx(t):
    idx=0
    for i,s in enumerate(starts):
        if t>=s-0.2: idx=i
    return idx
def captions(d,t,idx):
    s=starts[idx]; dur=D[idx]; words=L[idx].split(" ")
    chunks=[" ".join(words[i:i+4]) for i in range(0,len(words),4)]
    k=min(len(chunks)-1,int(max(0,t-s)/dur*len(chunks)))
    f=SG(52); txt=chunks[k]
    w=tw(d,txt,f); x=(W-w)/2; y=1400
    d.rounded_rectangle([x-28,y-14,x+w+28,y+78],radius=20,fill=(0,0,0,170))
    d.text((x,y),txt,font=f,fill=TEXT)
def frame(t):
    idx=scene_idx(t); lt=t-starts[idx]; im=BG.copy(); d=ImageDraw.Draw(im,"RGBA")
    header(d,t,idx); a=ease(lt/0.5)
    f2=lambda: None
    if idx==0:
        ctext(d,"ERRO COMUM EM MQL5",JB(34),320,BRAND,a)
        for i,(ln,c) in enumerate([("Seu robô roda",TEXT),("a lógica a cada",TEXT),("TICK?",GOLD)]):
            ctext(d,ln,SG(112 if i<2 else 150),420+i*150+int((1-a)*40),c,a)
        d2=Image.new("RGBA",(W,H),(0,0,0,0)); dd=ImageDraw.Draw(d2)
        candles(dd,130,1130,17,min(1,lt/3.5),seed=4); im.paste(d2,(0,0),d2); d=ImageDraw.Draw(im,"RGBA")
    elif idx==1:
        ctext(d,"UM CANDLE, VÁRIOS TICKS",JB(32),320,BRAND,a)
        n=int(min(1,lt/6)*57)
        d.rounded_rectangle([140,460,W-140,1000],radius=26,fill=PANEL,outline=LINE,width=2)
        d.rectangle([W/2-60,640,W/2+60,900],fill=UP); d.line([(W/2,560),(W/2,980)],fill=UP,width=5)
        r=random.Random(2)
        for i in range(n):
            px=W/2+r.randint(-260,260); py=r.randint(540,960)
            d.ellipse([px-6,py-6,px+6,py+6],fill=GOLD)
        ctext(d,"execuções neste candle",SG(34,False),1040,MUTED,a)
        ctext(d,str(n),JB(140),1090,RED,a)
    elif idx==2:
        ctext(d,"A SOLUÇÃO",JB(32),320,BRAND,a)
        ctext(d,"Guarde o horário",SG(84),470+int((1-a)*30),TEXT,a)
        ctext(d,"do último candle",SG(84),575+int((1-a)*30),TEXT,a)
        ctext(d,"processado",SG(84),680+int((1-a)*30),GOLD,a)
        for i in range(5):
            x=110+i*180; on=lt*2.2>i
            d.rounded_rectangle([x,930,x+150,1050],radius=16,fill=PANEL,outline=BRAND if on else LINE,width=3)
            d.text((x+22,968),f"{9+i}:00",font=JB(34),fill=BRAND if on else MUTED)
    elif idx==3:
        ctext(d,"O CÓDIGO",JB(32),320,BRAND,a)
        p=lt/D[3]; hl=None if p<.1 else (2 if p<.4 else (3 if p<.7 else 4))
        code_panel(d,min(1,lt/2.5),hl)
    elif idx==4:
        ctext(d,"RESULTADO",JB(32),320,BRAND,a)
        ctext(d,"execuções neste candle",SG(34,False),560,MUTED,a)
        ctext(d,"1",JB(300),640,BRAND,a)
        ctext(d,"uma vez por candle",SG(60),1000,TEXT,a)
    else:
        ctext(d,"SALVA E COMENTA",JB(32),320,BRAND,a)
        ctext(d,"Comenta",SG(110),470,TEXT,a)
        ctext(d,"ROBÔ",SG(200),600,GOLD,a)
        ctext(d,"para falar do seu projeto",SG(46,False),860,MUTED,a)
        ctext(d,"Siga @saullo_algotrader",SG(46),960,BRAND,a)
        f=JB(22,False)
        for i,tx in enumerate(["Conteúdo educacional e informativo.","Não é recomendação de investimento.","Trading envolve risco de perda. Resultados","passados não garantem resultados futuros."]):
            ctext(d,tx,f,1200+i*32,(130,130,130),a)
    captions(d,t,idx) if idx<5 or True else None
    return im
n=int(TOTAL*FPS)
p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","voz_full.wav",
 "-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-preset","fast","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart","reel_v1.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for i in range(n): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close();p.wait()
for name,tt in [("f1",starts[0]+2.5),("f2",starts[1]+6),("f4",starts[3]+4),("f6",starts[5]+2)]:
    frame(tt).save(f"{name}.png")
print(TOTAL)
