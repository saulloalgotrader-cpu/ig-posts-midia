import numpy as np
SR=44100
rng=np.random.default_rng(7)
def add(*a):
    n=max(len(x) for x in a); o=np.zeros(n)
    for x in a: o[:len(x)]+=x
    return o
def env(n,a=0.005,d=0.1):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def tone(f,dur,a=0.004,d=0.08,vol=1.0,f2=None):
    n=int(dur*SR); t=np.arange(n)/SR
    ff=f if f2 is None else np.linspace(f,f2,n)
    ph=2*np.pi*np.cumsum(ff)/SR
    return np.sin(ph)*env(n,a,d)*vol
def click(vol=1.0):
    n=int(0.03*SR); x=rng.standard_normal(n)
    x=np.diff(x,prepend=0)  # passa-alta
    return x*env(n,0.0005,0.006)*0.5*vol
def whoosh(dur=0.45,vol=1.0):
    n=int(dur*SR); x=rng.standard_normal(n)
    # filtro passa-banda varrendo de baixo para alto via media movel variavel
    out=np.zeros(n); y=0.0
    for i in range(n):
        p=i/n; k=0.02+0.5*p
        y+=k*(x[i]-y); out[i]=y
    out-=np.concatenate([[0],out[:-1]])*0.0
    e=np.sin(np.pi*np.arange(n)/n)**2
    return out*e*vol*2.2
def pop(vol=1.0): return tone(900,0.12,0.002,0.03,vol,f2=380)
def blip(vol=1.0): return tone(1400,0.09,0.002,0.025,vol)
def chime(vol=1.0):
    return add(tone(1046,0.7,0.003,0.18),tone(1568,0.7,0.003,0.2,0.6),tone(2093,0.7,0.003,0.12,0.3))*vol*0.5
def thump(vol=1.0): return add(tone(120,0.4,0.002,0.09,vol,f2=45),click(0.4)*vol)
def sel(vol=1.0): return add(tone(660,0.07,0.002,0.02,vol),tone(990,0.1,0.002,0.03,vol*0.7))
def ding(vol=1.0): return add(tone(1319,0.9,0.003,0.25),tone(1760,0.9,0.003,0.25,0.5))*vol*0.5
def mix(events,total):
    out=np.zeros(int(total*SR)+SR)
    for t,snd,v in events:
        s=int(t*SR)
        if s<0 or s>=len(out): continue
        e=min(len(out),s+len(snd)); out[s:e]+=snd[:e-s]*v
    return out
