# Reel S1 (serie "Backtest x conta real"): custos. 10 pontos no teste viram 4 na conta real.
# Voz do Saullo gerada por ele no ElevenLabs (sem tags), atempo 1.15. Numeros 10/4 e 3/2/1 sao EXEMPLO (falado como exemplo).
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
def head(d,tag,txt,a,col=TEXT):
    ctext(d,tag,JB(32),290,BRAND,a); ctext(d,txt,SG(72),350+int((1-a)*24),col,a)
def bigpair(d,lt,a,second):
    # placar +10 (teste) e +4 (conta real)
    panel(d,100,520,980,860,"base",alpha=1); d.text((150,560),"BACKTEST",font=JB(30),fill=MUTED)
    ctext(d,"+10 pontos",SG(130),640,BRAND,1)
    if second:
        v=ease((lt-0.1)/0.4); y=int((1-v)*40)
        panel(d,100,900,980,1240,"feature",alpha=v); d.text((150,940+y),"CONTA REAL",font=JB(30),fill=fade(MUTED,v))
        ctext(d,"+4 pontos",SG(130),1020+y,GOLD,v)
def s0(d,lt,a): head(d,"CUSTOS","Seu robô ganha 10 no teste",a); bigpair(d,lt,a,False)
def s1(d,lt,a): head(d,"CUSTOS","Na conta real, 4",a,GOLD); bigpair(d,lt,a,True)
def s2(d,lt,a):
    head(d,"ONDE FOI O GANHO","6 pontos sumiram",a,RED)
    panel(d,100,520,980,1240)
    for i,(nm,val,col) in enumerate((("TESTE",10,BRAND),("CONTA REAL",4,GOLD))):
        y=600+i*250; d.text((150,y-10),nm,font=JB(28),fill=MUTED)
        v=ease((lt-0.2-i*0.25)/0.5); d.rounded_rectangle([150,y+40,150+val*66*v,y+120],radius=12,fill=col)
        d.text((150+16,y+48),f"{val} pts",font=SG(48),fill=(11,11,11))
    v=ease((lt-1.0)/0.5)
    if v>0:
        x0=150+4*66; x1=150+10*66; y=840
        d.rounded_rectangle([x0,y+40,x0+(x1-x0)*v,y+120],radius=12,outline=RED,width=4)
        ctext(d,"6 pontos têm dono",SG(48),1100,RED,v)
def s3(d,lt,a):
    head(d,"OS 3 CUSTOS","Spread, comissão e swap",a)
    for i,(ic,nm,val) in enumerate((("custos","Spread","-3 pts"),("code","Comissão","-2 pts"),("clip","Swap","-1 pt"))):
        v=ease((lt-0.15-i*0.3)/0.4); y=520+i*250+int((1-v)*40)
        panel(d,100,y,980,y+220,"base",alpha=v); badge(d,140,y+55,110,ic,v)
        d.text((290,y+70),nm,font=SG(52),fill=fade(TEXT,v)); d.text((700,y+70),val,font=SG(52),fill=fade(RED,v))
def s4(d,lt,a):
    head(d,"CUSTO 1 · SPREAD","No teste, spread fixo",a)
    panel(d,100,560,980,1100,"base"); d.text((150,600),"BACKTEST",font=JB(30),fill=MUTED)
    ctext(d,"Spread",SG(60,False),700,MUTED,1); ctext(d,"FIXO",SG(170),790,BRAND,ease(lt/0.4))
def s5(d,lt,a):
    head(d,"CUSTO 1 · SPREAD","Na notícia, ele abre",a,GOLD)
    panel(d,80,520,1000,1220)
    nvis=int(30*min(1,max(0,(lt-0.1)/1.6)))
    X,Y,sw,pxr=mt5_chart(d,(110,550,982,1150),EURUSD_M1,nvis,"EURUSD,M1",extra=2,xlabels=[(0,"20:50"),(10,"21:00"),(20,"21:10")])
    if nvis>=11:
        xd=X(10)+sw/2; dashed(d,(xd,560),(xd,1140),GOLD,2,8,8); d.text((xd+10,590),"DECISÃO DO FED",font=JB(20),fill=GOLD)
    d.text((100,1240),"Fonte: MT5 (FTMO-Server4), EURUSD, 09/12/2026 · dados reais",font=JB(19,False),fill=MUTED)
def s6(d,lt,a):
    head(d,"CUSTO 2 · COMISSÃO","Sai de cada operação",a)
    panel(d,100,560,980,1180,"base")
    for k in range(12):
        v=ease((lt-0.2-k*0.12)/0.3); cx=170+(k%4)*215; cy=640+(k//4)*170
        panel(d,cx,cy,cx+190,cy+140,"base",alpha=v); ctext_at=d.text((cx+40,cy+30),"op.",font=JB(30,False),fill=fade(MUTED,v)); d.text((cx+40,cy+75),"− $",font=SG(40),fill=fade(RED,v))
def s7(d,lt,a):
    head(d,"CUSTO 3 · SWAP","Cobra cada noite",a)
    panel(d,100,560,980,1180,"base")
    for k in range(5):
        v=ease((lt-0.2-k*0.3)/0.35); cx=190+k*160; cy=720
        d.ellipse([cx,cy,cx+110,cy+110],outline=fade(GOLD,v),width=6); d.ellipse([cx+30,cy-8,cx+130,cy+92],fill=fade(BG1,1) if v>0.01 else None)
        d.text((cx+15,cy+135),f"noite {k+1}",font=JB(22,False),fill=fade(MUTED,v)); d.text((cx+25,cy+175),"− swap",font=JB(24),fill=fade(RED,v))
    ctext(d,"Posicionado de um dia para o outro",SG(36,False),1040,MUTED,ease((lt-1.0)/0.4))
def s8(d,lt,a):
    head(d,"A CONTA","10 − 3 − 2 − 1 = 4",a)
    panel(d,80,520,1000,1300)
    rows=[("Backtest",10,TEXT),("Spread",-3,RED),("Comissão",-2,RED),("Swap",-1,RED),("Líquido",4,BRAND)]
    y=570; scale=44; ox=420; run_=0
    for i,(nm,v,col) in enumerate(rows):
        vis=ease((lt-0.15-i*0.18)/0.35)
        d.text((120,y+14),nm,font=SG(30,False),fill=fade(MUTED if v<0 else TEXT,max(vis,0.0001)))
        if vis>0:
            if nm=="Backtest": xa,xb=ox,ox+10*scale; lab="10"
            elif v<0: xb=ox+(10+run_)*scale; xa=xb+v*scale; lab=str(v)
            else: xa,xb=ox,ox+4*scale; lab="4"
            d.rounded_rectangle([xa,y,xa+(xb-xa)*vis,y+64],radius=10,fill=col if col!=TEXT else (90,90,90))
            d.text((max(xa,xb)+16,y+10),lab,font=SG(38),fill=fade(col if col!=TEXT else TEXT,vis))
        if v<0: run_+=v
        y+=130
def s9(d,lt,a):
    head(d,"CUSTO x OPERAÇÕES","Mais operações, mais custo",a)
    panel(d,100,560,980,1240,"base")
    tot=48; vis_n=int(tot*ease(lt/(D[9]*0.85)))
    for k in range(tot):
        cx=150+(k%8)*100; cy=620+(k//8)*95
        col=RED if k<vis_n else (60,60,60); d.rounded_rectangle([cx,cy,cx+78,cy+64],radius=10,fill=col if k<vis_n else None,outline=(70,70,70),width=2)
        if k<vis_n: d.text((cx+22,cy+12),"−",font=SG(36),fill=(255,255,255))
    ctext(d,"Cada operação paga custo",SG(40),1160,MUTED,1)
def s10(d,lt,a):
    head(d,"A REGRA","Só olho o líquido",a)
    v=ease((lt-0.2)/0.5)
    panel(d,100,600,980,1060,"feature",hot=0.0,alpha=1); badge(d,150,660,140,"liquido",v)
    d.text((330,670),"Resultado",font=SG(60),fill=fade(TEXT,v)); d.text((330,750),"líquido",font=SG(60),fill=fade(BRAND,v))
    ctext(d,"depois de spread, comissão e swap",SG(32,False),960,MUTED,v)
def s11(d,lt,a):
    ctext(d,"NO FIM",JB(32),290,BRAND,a)
    v=ease(lt/0.35); ctext(d,"+10",SG(200),500,MUTED,v)
    v2=ease((lt-0.35)/0.35); ctext(d,"↓",SG(150),760,GOLD,v2)
    v3=ease((lt-0.6)/0.35); ctext(d,"+4",SG(240),960,BRAND,v3)
def s12(d,lt,a):
    ctext(d,"ROBÔ TESTADO COM CUSTO REAL",JB(30),290,BRAND,a)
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
def evs(snd): return [(starts[i]+0.12,"tick",0.30) for i in (2,3,6,7,9)]+[(starts[11]+0.1,"impact",0.30),(starts[12]+0.7,"success",0.30)]
if __name__=="__main__": run_cont(B,frame,evs,"reel_s1.mp4")
