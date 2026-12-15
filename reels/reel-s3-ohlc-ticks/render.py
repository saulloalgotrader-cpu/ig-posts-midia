# Reel S3 (serie "Backtest x conta real"): OHLC por minuto x todos os ticks, mesmo robo e mesmo periodo (01/01 a 01/10/2026).
# Dados reais dos relatorios do testador do MT5 (curvas.json = lucro acumulado dos dois relatorios). Robo, ativo e estrategia nao aparecem (confidencial).
# Voz do Saullo (ElevenLabs, sem tags), atempo 1.15, voz continua (reel_continuo).
import sys,os,json; sys.path.insert(0,".."); sys.path.insert(0,"../..")
import reel_base as B
from reel_base import *
from reel_run import run
from reel_continuo import captions_cont, run_cont
from fundo_animado import FundoAnimado
from zona_segura import zona_segura
FX=FundoAnimado(W,H,TOTAL+2)
CAP=captions_cont(B)
CV=json.load(open("curvas.json"))
FONTE="Fonte: testador do MT5 · mesmo robô, 01/01 a 01/10/2026"
SELO="Resultado passado não garante resultado futuro"
def head(d,tag,txt,a,col=TEXT,sz=68):
    ctext(d,tag,JB(32),290,BRAND,a); ctext(d,txt,SG(sz),350+int((1-a)*24),col,a)
def brl(v): return "R$ "+f"{v:,.0f}".replace(",",".")
def s0(d,lt,a):
    ctext(d,"O MESMO TESTE",JB(32),290,BRAND,a)
    ctext(d,"63 s",SG(260),380,RED,ease(lt/0.3)); ctext(d,"contra",SG(54,False),680,MUTED,ease((lt-0.3)/0.3))
    ctext(d,"0,3 s",SG(260),780,BRAND,ease((lt-0.6)/0.3))
def s1(d,lt,a):
    head(d,"MESMO ROBÔ","Mesmo teste, 2 jeitos",a,sz=64)
    for i,(t1,t2,col,sub) in enumerate((("TODOS OS TICKS","63 s",RED,"o mais lento"),("OHLC POR MINUTO","0,3 s",BRAND,"o mais rápido"))):
        v=ease((lt-0.2-i*0.5)/0.5); y=540+i*340+int((1-v)*40)
        panel(d,100,y,980,y+300,"feature" if i else "base",alpha=v)
        d.text((150,y+40),t1,font=JB(30),fill=fade(MUTED,v)); d.text((150,y+100),t2,font=SG(130),fill=fade(col,v)); d.text((600,y+190),sub,font=SG(32,False),fill=fade(MUTED,v))
def s2(d,lt,a):
    head(d,"TICKS USADOS NO TESTE","Muito mais dados",a,sz=64)
    v1=ease(lt/1.6); v2=ease((lt-0.1)/1.6)
    panel(d,100,540,980,820,"base"); d.text((150,580),"TODOS OS TICKS",font=JB(28),fill=MUTED)
    d.text((150,650),f"{int(320934446*v1):,}".replace(",","."),font=SG(96),fill=RED)
    panel(d,100,870,980,1150,"feature"); d.text((150,910),"OHLC POR MINUTO",font=JB(28),fill=MUTED)
    d.text((150,980),f"{int(419740*v2):,}".replace(",","."),font=SG(96),fill=BRAND)
def s3(d,lt,a):
    head(d,"HISTÓRICO","9 meses nos dois",a)
    panel(d,100,560,980,1000,"base"); x0,x1=170,910; y=780
    d.line([(x0,y),(x0+(x1-x0)*ease(lt/1.2),y)],fill=BRAND,width=8)
    for k,(x,t) in enumerate(((x0,"01/01/2026"),(x1,"01/10/2026"))):
        v=ease((lt-0.1-k*1.0)/0.4); d.ellipse([x-14,y-14,x+14,y+14],fill=fade(BRAND,v)); d.text((x-100 if k==0 else x-120,y+40),t,font=SG(40),fill=fade(TEXT,v))
    ctext(d,"mesmo robô e mesmos parâmetros",SG(34,False),880,MUTED,ease((lt-0.8)/0.4))
def s4(d,lt,a):
    head(d,"FATOR DE LUCRO","1,18 contra 1,21",a)
    for i,(t1,t2,col) in enumerate((("TODOS OS TICKS","1,18",GOLD),("OHLC POR MINUTO","1,21",BRAND))):
        v=ease((lt-0.2-i*0.6)/0.5); x=100+i*450
        panel(d,x,560,x+430,1000,"feature" if i else "base",alpha=v)
        d.text((x+30,600),t1,font=JB(24),fill=fade(MUTED,v)); d.text((x+30,700),t2,font=SG(150),fill=fade(col,v))
    d.text((100,1060),FONTE,font=JB(19,False),fill=MUTED)
def s5(d,lt,a):
    head(d,"LUCRO NO PERÍODO","Cerca de 10% de diferença",a,sz=54)
    for i,(t1,val,col) in enumerate((("TODOS OS TICKS",12150,GOLD),("OHLC POR MINUTO",13425,BRAND))):
        v=ease((lt-0.2-i*0.6)/0.5); y=520+i*290
        panel(d,100,y,980,y+260,"feature" if i else "base",alpha=v)
        d.text((150,y+30),t1,font=JB(26),fill=fade(MUTED,v)); d.text((150,y+90),brl(val*v if v<1 else val),font=SG(110),fill=fade(col,v))
    ctext(d,"depósito de R$ 100.000",SG(34,False),1120,MUTED,ease((lt-1.2)/0.4))
    ctext(d,SELO,JB(22,False),1190,MUTED,ease((lt-1.2)/0.4))
def eq(d,lt,vis,y0=520,y1=1100):
    panel(d,80,y0-20,1000,y1+110)
    X0,X1=230,960; lo,hi=-5000,15000
    def X(i): return X0+(X1-X0)*i/120
    def Y(v): return y1-(y1-y0)*(v-lo)/(hi-lo)
    for g in (0,5000,10000,15000):
        d.line([(X0,Y(g)),(X1,Y(g))],fill=(60,60,60,255) if g else (120,120,120,255),width=2)
        d.text((100,Y(g)-14),f"{g//1000} mil" if g else "0",font=JB(22,False),fill=MUTED)
    for lab,i in (("jan",0),("abr",40),("jul",80),("out",120)): d.text((X(i)-20,y1+30),lab,font=JB(22,False),fill=MUTED)
    n=int(120*vis)
    for key,col in (("ticks",GOLD),("ohlc",BRAND)):
        pts=[(X(i),Y(CV[key][i])) for i in range(n+1)]
        if len(pts)>1: d.line(pts,fill=col,width=6,joint="curve")
    return n
def s6(d,lt,a):
    head(d,"CURVA DE LUCRO","As 2 curvas, lado a lado",a,sz=56)
    n=eq(d,lt,ease(lt/2.2))
    d.rounded_rectangle([110,1250,134,1274],radius=6,fill=BRAND); d.text((148,1244),"OHLC por minuto",font=JB(24),fill=TEXT)
    d.rounded_rectangle([480,1250,504,1274],radius=6,fill=GOLD); d.text((518,1244),"Todos os ticks",font=JB(24),fill=TEXT)
    d.text((100,1310),FONTE,font=JB(19,False),fill=MUTED)
def s7(d,lt,a):
    head(d,"ATENÇÃO","Depende do robô",a,GOLD)
    panel(d,100,560,980,940,"feature"); badge(d,140,640,150,"clip",ease((lt-0.2)/0.4))
    v=ease((lt-0.4)/0.5); d.text((330,640),"Um robô, um período",font=SG(48),fill=fade(TEXT,v)); d.text((330,720),"Outro robô pode dar",font=SG(40,False),fill=fade(MUTED,v)); d.text((330,780),"outro resultado",font=SG(40,False),fill=fade(MUTED,v))
def s8(d,lt,a):
    head(d,"O MEU JEITO","Rápido, depois ticks",a,sz=62)
    for i,(ic,t1,t2) in enumerate((("custos","Otimizo em OHLC","Rápido para testar muitas combinações."),("clip","Confirmo em ticks","Só o finalista, no teste mais lento."))):
        v=ease((lt-0.2-i*0.9)/0.5); y=540+i*320+int((1-v)*40)
        panel(d,100,y,980,y+280,"feature" if i==1 else "base",alpha=v); badge(d,140,y+60,130,ic,v)
        d.text((310,y+60),t1,font=SG(50),fill=fade(TEXT,v)); d.text((310,y+140),t2,font=SG(30,False),fill=fade(MUTED,v))
def s9(d,lt,a):
    ctext(d,"ROBÔ TESTADO DO JEITO CERTO",JB(30),290,BRAND,a)
    ctext(d,"COMENTA",SG(110),420,TEXT,a)
    v=ease((lt-0.3)/0.4); panel(d,140,600,940,860,"feature",alpha=1); ctext(d,"ROBÔ",SG(170),640,GOLD,v)
    ctext(d,"e eu te chamo no Direct",SG(48),930,MUTED,ease((lt-0.7)/0.4))
    f=JB(21,False)
    for i,tx in enumerate(["Conteúdo educacional e informativo. Não é recomendação","de investimento. Trading envolve risco de perda.","Resultados passados não garantem resultados futuros."]):
        ctext(d,tx,f,1330+i*30,(130,130,130),a)
SC=[s0,s1,s2,s3,s4,s5,s6,s7,s8,s9]
def frame(t):
    idx=scene_idx(t); lt=t-starts[idx]; a=ease(lt/0.4)
    def cena(d): SC[idx](d,lt,a)
    return zona_segura(lambda: FX.aplicar(BG,t),cena,header,CAP,CUR,t,idx)
def evs(snd): return [(starts[0]+0.5,"impact",0.32),(starts[5]+0.3,"tick",0.30),(starts[6]+0.2,"chime",0.25),(starts[9]+0.7,"success",0.30)]
if __name__=="__main__": run_cont(B,frame,evs,"reel_s3.mp4")
