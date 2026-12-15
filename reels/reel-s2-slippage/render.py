# Reel S2 (serie "Backtest x conta real"): slippage real na decisao do Fed (EURUSD, FTMO-Server4, 09/12/2026).
# Voz do Saullo (ElevenLabs, sem tags), atempo 1.15. Dados reais: ver dados.py e dados_extra.md.
import sys,os; sys.path.insert(0,".."); sys.path.insert(0,"../..")
import reel_base as B
from reel_base import *
from reel_run import run
from reel_continuo import captions_cont, run_cont
from fundo_animado import FundoAnimado
from zona_segura import zona_segura
from dados import EURUSD_M1
FX=FundoAnimado(W,H,TOTAL+2)
CAP=captions_cont(B)
FONTE="Fonte: MT5 (FTMO-Server4), EURUSD, 09/12/2026 · dados reais"
def head(d,tag,txt,a,col=TEXT):
    ctext(d,tag,JB(32),290,BRAND,a); ctext(d,txt,SG(68),350+int((1-a)*24),col,a)
def chart(d,lt,a,vis_dur,y0=520,y1=1060):
    panel(d,80,y0,1000,y1+70)
    nvis=int(30*min(1,max(0,(lt-0.1)/vis_dur)))
    X,Y,sw,pxr=mt5_chart(d,(110,y0+30,982,y1),EURUSD_M1,nvis,"EURUSD,M1",extra=2,xlabels=[(0,"20:50"),(10,"21:00"),(20,"21:10")])
    if nvis>=11:
        xd=X(10)+sw/2; dashed(d,(xd,y0+40),(xd,y1-10),GOLD,2,8,8); d.text((xd+10,y0+70),"DECISÃO DO FED",font=JB(20),fill=GOLD)
def s0(d,lt,a):
    ctext(d,"SLIPPAGE REAL",JB(32),290,BRAND,a)
    ctext(d,"1,1 s",SG(210),420,TEXT,ease(lt/0.3)); ctext(d,"=",SG(90),680,MUTED,ease((lt-0.3)/0.3))
    ctext(d,"15,8 pips",SG(190),800,GOLD,ease((lt-0.5)/0.3)); ctext(d,"em notícia",SG(54,False),1030,MUTED,ease((lt-0.9)/0.4))
def s1(d,lt,a):
    head(d,"O PREÇO ANDOU","Seu robô entra onde?",a)
    panel(d,100,520,980,1100,"base")
    d.text((150,560),"Preço que você viu",font=SG(38,False),fill=MUTED); ctext(d,"1,08711",SG(120),620,TEXT,ease((lt-0.1)/0.3))
    v=ease((lt-0.5)/0.3); d.text((150,800),"1,1 s depois",font=SG(38,False),fill=fade(MUTED,v)); ctext(d,"1,08553",SG(120),860,RED,v)
    ctext(d,"15,8 pips de diferença",SG(44),1010,GOLD,ease((lt-0.9)/0.4))
    d.text((100,1140),FONTE,font=JB(19,False),fill=MUTED)
def s2(d,lt,a):
    head(d,"QUANDO","Decisão do Fed, 09/12",a,GOLD); chart(d,lt,a,1.6)
    d.text((100,1160),FONTE,font=JB(19,False),fill=MUTED)
def s3(d,lt,a):
    head(d,"ONDE","Dado real do meu MT5",a); chart(d,lt+3,a,1.0,520,900)
    panel(d,80,990,1000,1260); d.text((120,1020),"TICKS REAIS · 21:00:00",font=JB(24),fill=MUTED)
    d.text((120,1090),"1,08711",font=SG(60),fill=TEXT); arrow(d,(440,1125),(530,1125),MUTED,5,1.0); d.text((560,1090),"1,08553",font=SG(60),fill=fade(RED,ease((lt-0.5)/0.4)))
    d.text((120,1180),FONTE,font=JB(19,False),fill=MUTED)
def s4(d,lt,a):
    head(d,"A ORDEM A MERCADO","Entra no preço da chegada",a)
    panel(d,100,560,980,1180,"base")
    d.text((150,610),"Você clica",font=JB(30),fill=MUTED); d.text((150,660),"1,08711",font=SG(90),fill=TEXT)
    v=ease((lt-0.8)/0.5); arrow(d,(540,800),(540,930),GOLD,6,v)
    d.text((150,960),"A ordem chega",font=JB(30),fill=fade(MUTED,v)); d.text((150,1010),"1,08553",font=SG(90),fill=fade(RED,v))
def s5(d,lt,a):
    head(d,"NÃO É O PREÇO QUE VOCÊ VIU","Não é esse",a)
    panel(d,100,560,980,1000,"base"); f=SG(150); s="1,08711"; w=tw(d,s,f); x=540-w/2
    d.text((x,680),s,font=f,fill=MUTED); v=ease((lt-0.2)/0.4); d.line([(x-10,775+0),(x+(w+20)*v,775)],fill=RED,width=12)
    ctext(d,"É este",SG(54),1060,BRAND,ease((lt-0.7)/0.4)); ctext(d,"1,08553",SG(120),1130,GOLD,ease((lt-0.7)/0.4))
def s6(d,lt,a):
    head(d,"NO BACKTEST","Esse deslize não aparece",a)
    panel(d,100,560,980,1120,"base"); d.text((150,600),"BACKTEST",font=JB(30),fill=MUTED)
    ctext(d,"Deslize",SG(60,False),700,MUTED,1); ctext(d,"0",SG(280),780,BRAND,ease(lt/0.4))
def s7(d,lt,a):
    head(d,"NA CONTA REAL","Aparece em toda operação",a,GOLD)
    panel(d,100,560,980,1180,"base")
    for k in range(9):
        v=ease((lt-0.15-k*0.17)/0.3); cx=160+(k%3)*270; cy=620+(k//3)*180
        panel(d,cx,cy,cx+240,cy+150,"base",alpha=v); d.text((cx+30,cy+25),"operação",font=JB(24,False),fill=fade(MUTED,v)); d.text((cx+30,cy+70),"deslize",font=SG(40),fill=fade(RED,v))
def bars(d,lt,show_news):
    panel(d,100,560,980,1180,"base")
    v=ease(lt/0.5); d.text((150,610),"MINUTO CALMO (20:00 a 20:49, mediana)",font=JB(24,False),fill=MUTED)
    d.rounded_rectangle([150,660,150+max(8,0.8*34)*v,740],radius=12,fill=BRAND); d.text((150+0.8*34+30,672),"0,8 pip",font=SG(52),fill=fade(BRAND,v))
    if show_news:
        v2=ease((lt-0.1)/0.5); d.text((150,810),"MINUTO DA NOTÍCIA (21:00)",font=JB(24,False),fill=fade(MUTED,v2))
        d.rounded_rectangle([150,860,150+20.3*34*v2,940],radius=12,fill=RED); d.text((150+20.3*34*v2-250,872),"20,3 pips",font=SG(52),fill=fade((255,255,255),v2))
    d.text((100,1230),"Fonte: MT5 (FTMO-Server4), EURUSD, M1, 09/12/2026 · amplitude máx-mín",font=JB(19,False),fill=MUTED)
def s8(d,lt,a): head(d,"AMPLITUDE DE 1 MINUTO","Minuto calmo: menos de 1 pip",a); bars(d,lt,False)
def s9(d,lt,a): head(d,"AMPLITUDE DE 1 MINUTO","Minuto da notícia: mais de 20",a,GOLD); bars(d,lt+3,True) if False else bars(d,lt,True)
def s10(d,lt,a):
    head(d,"O QUE FAZER","Teste com custo realista",a)
    for i,(ic,t1,t2) in enumerate((("custos","Custo realista","Spread, comissão e deslize no teste."),("clip","Filtro de notícia","Robô fora do mercado na hora do dado."))):
        v=ease((lt-0.2-i*0.9)/0.5); y=540+i*320+int((1-v)*40)
        panel(d,100,y,980,y+280,"feature" if i==1 else "base",alpha=v); badge(d,140,y+60,130,ic,v)
        d.text((310,y+60),t1,font=SG(50),fill=fade(TEXT,v)); d.text((310,y+140),t2,font=SG(30,False),fill=fade(MUTED,v))
def s11(d,lt,a):
    ctext(d,"SLIPPAGE REAL",JB(32),290,BRAND,a)
    ctext(d,"1 segundo",SG(170),500,TEXT,ease(lt/0.35)); ctext(d,"15,8 pips",SG(190),760,GOLD,ease((lt-0.35)/0.35))
def s12(d,lt,a):
    ctext(d,"ROBÔ COM FILTRO DE NOTÍCIA",JB(30),290,BRAND,a)
    ctext(d,"COMENTA",SG(110),420,TEXT,a)
    v=ease((lt-0.3)/0.4); panel(d,140,600,940,860,"feature",alpha=1); ctext(d,"ROBÔ",SG(170),640,GOLD,v)
    ctext(d,"e eu te chamo no Direct",SG(48),930,MUTED,ease((lt-0.7)/0.4))
    f=JB(21,False)
    for i,tx in enumerate(["Conteúdo educacional e informativo. Não é recomendação","de investimento. Trading envolve risco de perda.","Resultados passados não garantem resultados futuros."]):
        ctext(d,tx,f,1330+i*30,(130,130,130),a)
SC=[s0,s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12]
def frame(t):
    idx=scene_idx(t); lt=t-starts[idx]; a=ease(lt/0.4)
    def cena(d): SC[idx](d,lt,a)
    return zona_segura(lambda: FX.aplicar(BG,t),cena,header,CAP,CUR,t,idx)
def evs(snd): return [(starts[0]+0.5,"impact",0.32),(starts[5]+0.3,"tick",0.30),(starts[9]+0.1,"impact",0.28),(starts[12]+0.7,"success",0.30)]
if __name__=="__main__": run_cont(B,frame,evs,"reel_s2.mp4")
