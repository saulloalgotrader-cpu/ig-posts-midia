# Reel sabado 19/12: os 4 numeros do relatorio do testador do MT5. Dados REAIS do backtest rodado no MT5 (ExpertMACD, EURUSD H1, OHLC 1 min).
import sys; sys.path.insert(0,"..")
import reel_base as B
from reel_base import *
from reel_run import run
from fundo_animado import FundoAnimado
from zona_segura import zona_segura
FX=FundoAnimado(W,H,TOTAL+2)
FONTE="Fonte: backtest real no MT5 · robô MT5 · USDJPY H1 · OHLC 1 min · 01/01/2025 a 30/11/2026"
RP=dict(lucro=207.75,pf=1.2191,dd=139.85,ddp=1.40,rf=1.49,ops=84,ganhas=37,perdidas=47,gp=1155.99,gl=948.24)
def br(x,dec=2): return f"{x:,.{dec}f}".replace(",","X").replace(".",",").replace("X",".")
CARDS=[("custos","Lucro líquido","+US$ "+br(RP['lucro']),BRAND,"Resultado final · depósito de US$ 10.000"),
       ("liquido","Fator de lucro",br(RP['pf']),BRAND,f"Ganho bruto / perda bruta · {br(RP['gp'])} / {br(RP['gl'])}"),
       ("queda","Rebaixamento máximo","US$ "+br(RP['dd']),GOLD,f"Maior queda entre um topo e o fundo seguinte · {br(RP['ddp'])}%"),
       ("volta","Fator de recuperação",br(RP['rf']),BRAND,f"Lucro líquido / rebaixamento · {br(RP['lucro'])} / {br(RP['dd'])}")]
def hot_of(i,t):
    s=starts[i+1]; e=s+D[i+1]
    return ease((t-s-0.1)/0.35)*(1-ease((t-(e-0.35))/0.35))
def fit(text,size,maxw,d,fn=SG,b=False):
    f=fn(size,b)
    while tw(d,text,f)>maxw and size>16: size-=1; f=fn(size,b)
    return f
def sceneA(d,lt,a):
    ctext(d,"RELATÓRIO DO TESTADOR",JB(32),290,BRAND,a)
    ctext(d,"Só olha o lucro?",SG(96),380,TEXT,a); ctext(d,"Isso engana.",SG(96),505,GOLD,a)
    ctext(d,"Os 4 números que eu olho primeiro",SG(42,False),690,MUTED,a)
    labs=["Lucro","F. de lucro","Rebaixamento","F. de recup."]; x0=100
    for i,c in enumerate(CARDS):
        v=ease((lt-1.5-i*0.6)/0.4)
        if v<=0: continue
        x=x0+i*215; yo=int((1-v)*40); badge(d,x+22,900+yo,130,c[0],v)
        f=SG(21,False); d.text((x+87-tw(d,labs[i],f)/2,1050+yo),labs[i],font=f,fill=fade(MUTED,v))
    d.text((100,1445),FONTE,font=fit(FONTE,19,880,d,JB),fill=MUTED)
def sceneS(d,t):
    ctext(d,"TESTE REAL NO MT5",JB(30),262,BRAND,1)
    for i,(ic,t1,val,col,sub) in enumerate(CARDS):
        v=ease((t-(starts[i+1]-0.1))/0.5)
        if v<=0: continue
        h=hot_of(i,t); y=320+i*265; yo=int((1-v)*40)
        panel(d,90,y+yo,990,y+250+yo,"base",hot=h,alpha=v); l=lift(h)+yo
        badge(d,128,y+70+l,110,ic,v)
        d.text((276,y+30+l),t1,font=SG(34,False),fill=fade(MUTED,v))
        d.text((276,y+80+l),val,font=SG(84),fill=fade(col,v))
        d.text((276,y+192+l),sub,font=fit(sub,22,690,d,JB),fill=fade(MUTED,v))
    d.text((100,1445),FONTE,font=fit(FONTE,19,880,d,JB),fill=MUTED)
def sceneO(d,lt,p,a):
    ctext(d,"UM CUIDADO",JB(32),290,BRAND,a)
    ctext(d,"Número de operações",SG(64),350,TEXT,a)
    n=int(RP['ops']*ease(lt/1.6)); panel(d,120,520,960,1000,"feature")
    ctext(d,str(n),SG(230),560,BRAND,1); ctext(d,"operações no teste",SG(40,False),830,MUTED,1)
    v=ease((lt-1.8)/0.5)
    d.text((170,910),f"{RP['ganhas']} ganhas",font=SG(36),fill=fade(UP,v)); t_=f"{RP['perdidas']} perdidas"; d.text((910-tw(d,t_,SG(36)),910),t_,font=SG(36),fill=fade(RED,v))
    ctext(d,"Poucas operações = resultado",SG(44),1100,GOLD,v); ctext(d,"pouco confiável",SG(44),1160,GOLD,v)
    d.text((100,1445),FONTE,font=fit(FONTE,19,880,d,JB),fill=MUTED)
def sceneC(d,lt,a):
    ctext(d,"CURSO",JB(34),300,BRAND,a)
    ctext(d,"Teste do jeito",SG(88),400,TEXT,a); ctext(d,"certo",SG(88),510,GOLD,a)
    v=ease((lt-0.8)/0.5)
    panel(d,120,720,960,980,"feature"); ctext(d,"Guia Backtest",SG(88),770,GOLD,v)
    ctext(d,"Link na bio",SG(48,False),900,TEXT,v)
    ctext(d,"Salva este vídeo e siga @saullo_algotrader",SG(36),1090,BRAND,v)
    f=JB(21,False)
    for i,tx in enumerate(["Conteúdo educacional e informativo. Não é recomendação","de investimento. Trading envolve risco de perda.","Resultados passados não garantem resultados futuros."]):
        ctext(d,tx,f,1330+i*30,(130,130,130),a)
def frame(t):
    idx=scene_idx(t); lt=t-starts[idx]; p=lt/D[idx]
    a=ease(lt/0.5)
    def cena(d):
        if idx==0: sceneA(d,lt,a)
        elif idx<=4: sceneS(d,t)
        elif idx==5: sceneO(d,lt,p,a)
        else: sceneC(d,lt,a)
    return zona_segura(lambda: FX.aplicar(BG,t),cena,header,captions,CUR,t,idx)
def evs(snd): return [(starts[i]+0.15,"chime",0.28) for i in range(1,5)]+[(starts[5]+0.5,"impact",0.35),(starts[6]+0.8,"success",0.30)]
if __name__=="__main__": run(B,frame,evs,"reel_relatorio.mp4")
