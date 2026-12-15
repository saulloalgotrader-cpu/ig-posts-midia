# Reel S4 (serie "Backtest x conta real"): poucos parametros. Dados reais: otimizacao de 60 combinacoes (3 parametros) em ~3 s no testador do MT5.
# Conta de exemplo (falada como exemplo): 8 parametros x 20 valores = 20^8 = 25,6 bilhoes. Robo/ativo/estrategia nao aparecem.
import sys,os,json,math; sys.path.insert(0,".."); sys.path.insert(0,"../..")
import reel_base as B
from reel_base import *
from reel_run import run
from reel_continuo import captions_cont, run_cont
from fundo_animado import FundoAnimado
from zona_segura import zona_segura
FX=FundoAnimado(W,H,TOTAL+2)
CAP=captions_cont(B)
FONTE="Fonte: testador do MT5 · otimização de 15/12/2026"
def head(d,tag,txt,a,col=TEXT,sz=68):
    ctext(d,tag,JB(32),290,BRAND,a); ctext(d,txt,SG(sz),350+int((1-a)*24),col,a)
def s0(d,lt,a):
    ctext(d,"OTIMIZAÇÃO NO MT5",JB(32),290,BRAND,a)
    ctext(d,"60",SG(300),370,TEXT,ease(lt/0.3)); ctext(d,"combinações",SG(70),680,MUTED,ease((lt-0.3)/0.3))
    ctext(d,"3 s",SG(230),790,BRAND,ease((lt-0.6)/0.3))
    p=ease((lt-0.9)/1.6); panel(d,140,1100,940,1160,"base"); d.rounded_rectangle([150,1110,150+780*p,1150],radius=14,fill=BRAND)
    d.text((100,1210),FONTE,font=JB(19,False),fill=MUTED)
def s1(d,lt,a):
    head(d,"QUANTOS PARÂMETROS","Eram só 3",a)
    for i,n in enumerate(("A","B","C")):
        v=ease((lt-0.2-i*0.35)/0.4); y=540+i*230+int((1-v)*30)
        panel(d,100,y,980,y+200,"feature" if i==2 else "base",alpha=v); badge(d,140,y+35,130,"custos",v)
        d.text((310,y+50),f"Parâmetro {n}",font=SG(50),fill=fade(TEXT,v)); d.text((310,y+120),"otimizado",font=SG(30,False),fill=fade(MUTED,v))
def s2(d,lt,a):
    head(d,"TEMPO DE CADA TESTE","Cerca de 1 segundo",a,sz=60)
    panel(d,100,560,980,1100,"base")
    ctext(d,"cada teste leva cerca de",SG(46,False),620,MUTED,1); ctext(d,"1 s",SG(300),700,BRAND,ease(lt/0.4))
    p=(lt*1.0)%1.0; ang=2*math.pi*p; cx,cy,r=540,1010,0
    d.rounded_rectangle([150,1040,930,1060],radius=8,fill=LINE); d.rounded_rectangle([150,1040,150+780*p,1060],radius=8,fill=BRAND)
def s3(d,lt,a):
    head(d,"AGORA IMAGINA","8 parâmetros, 20 valores",a,sz=56)
    panel(d,100,520,980,1180,"base")
    for k in range(8):
        v=ease((lt-0.15-k*0.2)/0.3); cx=140+(k%4)*210; cy=570+(k//4)*270
        panel(d,cx,cy,cx+190,cy+240,"base",alpha=v); d.text((cx+25,cy+25),f"P{k+1}",font=JB(30),fill=fade(MUTED,v)); d.text((cx+25,cy+110),"x 20",font=SG(64),fill=fade(GOLD,v)); d.text((cx+25,cy+180),"valores",font=SG(26,False),fill=fade(MUTED,v))
def s4(d,lt,a):
    head(d,"CONTA DE EXEMPLO","20 elevado a 8",a)
    panel(d,100,540,980,1100,"feature")
    v=ease(lt/2.5); val=int(25600000000*v)
    f=SG(84); s=f"{val:,}".replace(",","."); ctext(d,s,f,680,GOLD,1)
    ctext(d,"combinações",SG(54,False),830,MUTED,1); ctext(d,"EXEMPLO",JB(34),950,BRAND,ease((lt-0.3)/0.4))
def s5(d,lt,a):
    head(d,"NA MESMA VELOCIDADE","Mais de 25 anos",a,GOLD)
    panel(d,100,560,980,1100,"base"); ctext(d,"+25",SG(300),620,RED,ease(lt/0.4)); ctext(d,"anos",SG(80,False),900,MUTED,ease((lt-0.3)/0.4))
    p=ease((lt-0.4)/2.5); d.rounded_rectangle([150,1030,930,1060],radius=10,fill=LINE); d.rounded_rectangle([150,1030,150+780*p,1060],radius=10,fill=RED)
def curve(d,box,p_past,p_fut,fail):
    x0,y0,x1,y1=box; xm=x0+(x1-x0)*0.6
    import random; rnd=random.Random(7); ys=[]
    for i in range(61):
        ys.append(0.15+0.7*(i/60)+0.04*math.sin(i*0.9)+0.015*rnd.uniform(-1,1))
    pts=[(x0+(xm-x0)*i/60,y1-(y1-y0)*ys[i]) for i in range(min(61,int(61*p_past)+1))]
    if len(pts)>1: d.line(pts,fill=BRAND,width=7,joint="curve")
    if p_fut>0:
        base=ys[-1]; q=[]
        for i in range(41):
            if i/40>p_fut: break
            q.append((xm+(x1-xm)*i/40,y1-(y1-y0)*(base-fail*(i/40)+0.03*math.sin(i*0.7))))
        if len(q)>1: d.line(q,fill=RED,width=7,joint="curve")
def s6(d,lt,a):
    head(d,"O RISCO","Quanto mais testes, mais sorte",a,sz=54)
    panel(d,100,540,980,1180,"base")
    for k in range(5):
        v=ease((lt-0.1-k*0.3)/0.3); y=580+k*105
        d.rounded_rectangle([140,y,940,y+85],radius=14,fill=(30,30,30,255),outline=LINE if k<4 else BRAND,width=2 if k<4 else 4)
        d.text((170,y+22),f"set {k+1}",font=JB(28),fill=fade(MUTED if k<4 else BRAND,v))
        if k==4: d.text((660,y+22),"o set bonito",font=SG(34),fill=fade(BRAND,v))
def s7(d,lt,a):
    head(d,"O PROBLEMA","Decorou o passado",a,GOLD)
    panel(d,100,560,980,1100,"base")
    curve(d,(150,620,930,1040),ease(lt/1.0),ease((lt-1.2)/1.0),0.55)
    d.text((180,1060),"PASSADO",font=JB(26),fill=MUTED); d.text((720,1060),"FUTURO",font=JB(26),fill=fade(RED,ease((lt-1.2)/0.5)))
def s8(d,lt,a):
    head(d,"MINHA ESCOLHA","Poucos parâmetros",a,sz=64)
    panel(d,100,560,980,980,"feature"); badge(d,140,650,150,"clip",ease((lt-0.2)/0.4))
    v=ease((lt-0.4)/0.5); d.text((330,650),"Menos combinações",font=SG(48),fill=fade(TEXT,v)); d.text((330,730),"Menos chance de",font=SG(40,False),fill=fade(MUTED,v)); d.text((330,790),"achar sorte",font=SG(40,False),fill=fade(MUTED,v))
def s9(d,lt,a):
    head(d,"ROBÔ SIMPLES","Otimiza e valida mais fácil",a,sz=52)
    for i,(ic,t1,t2) in enumerate((("custos","Otimiza","Poucas combinações para testar."),("clip","Valida","Mais fácil confirmar em dados novos."))):
        v=ease((lt-0.2-i*0.9)/0.5); y=540+i*320+int((1-v)*40)
        panel(d,100,y,980,y+280,"feature" if i==1 else "base",alpha=v); badge(d,140,y+60,130,ic,v)
        d.text((310,y+60),t1,font=SG(50),fill=fade(TEXT,v)); d.text((310,y+140),t2,font=SG(30,False),fill=fade(MUTED,v))
def s10(d,lt,a):
    ctext(d,"ROBÔ SIMPLES E BEM TESTADO",JB(30),290,BRAND,a)
    ctext(d,"COMENTA",SG(110),420,TEXT,a)
    v=ease((lt-0.3)/0.4); panel(d,140,600,940,860,"feature",alpha=1); ctext(d,"ROBÔ",SG(170),640,GOLD,v)
    ctext(d,"e eu te chamo no Direct",SG(48),930,MUTED,ease((lt-0.7)/0.4))
    f=JB(21,False)
    for i,tx in enumerate(["Conteúdo educacional e informativo. Não é recomendação","de investimento. Trading envolve risco de perda.","Resultados passados não garantem resultados futuros."]):
        ctext(d,tx,f,1330+i*30,(130,130,130),a)
SC=[s0,s1,s2,s3,s4,s5,s6,s7,s8,s9,s10]
def frame(t):
    idx=scene_idx(t); lt=t-starts[idx]; a=ease(lt/0.4)
    def cena(d): SC[idx](d,lt,a)
    return zona_segura(lambda: FX.aplicar(BG,t),cena,header,CAP,CUR,t,idx)
def evs(snd): return [(starts[0]+0.5,"impact",0.32),(starts[4]+0.3,"tick",0.30),(starts[5]+0.2,"impact",0.25),(starts[7]+1.2,"impact",0.22),(starts[10]+0.7,"success",0.30)]
if __name__=="__main__": run_cont(B,frame,evs,"reel_s4.mp4")
