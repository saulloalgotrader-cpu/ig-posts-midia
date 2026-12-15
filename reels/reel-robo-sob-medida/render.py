# Reel quinta 17/12: do briefing ao robo sob medida. Voz do Saullo (gerada por ele no ElevenLabs, sem tags).
import sys,os; sys.path.insert(0,".."); sys.path.insert(0,"../..")
import reel_base as B
from reel_base import *
from reel_run import run
from fundo_animado import FundoAnimado
from zona_segura import zona_segura
FX=FundoAnimado(W,H,TOTAL+2)
ST=[("clip","Briefing","Entrada, saída, risco e horários."),
    ("file","Especificação escrita","Cada condição e parâmetro, confirmados por você."),
    ("code","Programação em MQL5","Travas de risco, horário e filtro de notícia."),
    ("liquido","Testes","Backtest com custos reais e conta demo."),
    ("box","Entrega","Robô compilado, com os parâmetros explicados.")]
def hot_of(i,t):
    s=starts[i+1]; e=s+D[i+1]
    return ease((t-s-0.1)/0.35)*(1-ease((t-(e-0.35))/0.35))
def fit(text,size,maxw,d,b=False):
    f=SG(size,b)
    while tw(d,text,f)>maxw and size>18: size-=1; f=SG(size,b)
    return f
def sceneA(d,lt,a):
    ctext(d,"PROCESSO",JB(32),290,BRAND,a)
    ctext(d,"Do briefing",SG(100),380,TEXT,a); ctext(d,"ao robô pronto",SG(100),505,GOLD,a)
    ctext(d,"Em 5 etapas",SG(48,False),690,MUTED,a)
    labs=["Briefing","Especificação","Código","Testes","Entrega"]; x0=135
    for i,(ic,_,_) in enumerate(ST):
        v=ease((lt-1.4-i*0.55)/0.4)
        if v<=0: continue
        x=x0+i*170; yo=int((1-v)*40)
        badge(d,x,900+yo,130,ic,v)
        f=SG(20,False); d.text((x+65-tw(d,labs[i],f)/2,1050+yo),labs[i],font=f,fill=fade(MUTED,v))
        if i<4: d.line([(x+142,965+yo),(x+158,965+yo)],fill=fade(BRAND,v*0.7),width=3)
def sceneS(d,t,idx):
    ctext(d,"DO BRIEFING À ENTREGA",JB(30),262,BRAND,1)
    for i,(ic,t1,t2) in enumerate(ST):
        v=ease((t-(starts[i+1]-0.1))/0.5)
        if i+1>idx or v<=0: 
            if v<=0: continue
        h=hot_of(i,t); y=330+i*215; yo=int((1-v)*40)
        panel(d,90,y+yo,990,y+200+yo,"base",hot=h,alpha=v); l=lift(h)+yo
        badge(d,128,y+45+l,110,ic,v)
        d.text((276,y+34+l),t1,font=SG(44),fill=fade(TEXT,v))
        d.text((276,y+108+l),t2,font=fit(t2,29,670,d),fill=fade(MUTED,v))
def sceneC(d,lt,a):
    ctext(d,"ROBÔ SOB MEDIDA",JB(34),300,BRAND,a)
    ctext(d,"Tem uma estratégia",SG(82),400,TEXT,a); ctext(d,"para automatizar?",SG(82),510,GOLD,a)
    ctext(d,"Me chama no Telegram",SG(56),700,MUTED,a)
    v=ease((lt-0.8)/0.5)
    panel(d,120,800,960,1000,"feature",hot=0.0,alpha=1.0); ctext(d,"@SaulloAlgotrader",SG(84),850,GOLD,v)
    ctext(d,"t.me/SaulloAlgotrader",JB(30,False),1030,MUTED,v)
    ctext(d,"Salva este vídeo e siga @saullo_algotrader",SG(36),1120,BRAND,v)
    f=JB(21,False)
    for i,tx in enumerate(["Conteúdo educacional e informativo. Não é recomendação","de investimento. Trading envolve risco de perda.","Resultados passados não garantem resultados futuros."]):
        ctext(d,tx,f,1330+i*30,(130,130,130),a)
def frame(t):
    idx=scene_idx(t); lt=t-starts[idx]
    a=ease(lt/0.5)
    def cena(d):
        if idx==0: sceneA(d,lt,a)
        elif idx<=5: sceneS(d,t,idx)
        else: sceneC(d,lt,a)
    return zona_segura(lambda: FX.aplicar(BG,t),cena,header,captions,CUR,t,idx)
def evs(snd): return [(starts[i]+0.15,"chime",0.28) for i in range(1,6)]+[(starts[6]+0.8,"success",0.30)]
if __name__=="__main__": run(B,frame,evs,"reel_robo.mp4")
