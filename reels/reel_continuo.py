# Voz continua (sem cortar a fala do Saullo): o mp3 acelerado (atempo 1.15) toca inteiro e as cenas
# trocam no instante em que cada fala comeca (tempos por palavra em capt.json, gerados do proprio audio).
# Uso no render.py:  from reel_continuo import captions_cont, run_cont
import json, os, wave, subprocess, numpy as np
def captions_cont(B):
    CT=json.load(open("capt.json",encoding="utf8"))["words_t"]
    def captions(d,t,idx):
        words=B.L[idx].split(" "); wt=CT[idx]
        chunks=[(" ".join(words[i:i+4]),wt[i]) for i in range(0,len(words),4)]
        k=0
        for j,(_,ts) in enumerate(chunks):
            if t>=ts-0.05: k=j
        f=B.SG(56); txt=chunks[k][0]; w=B.tw(d,txt,f)
        while w>860: f=B.SG(f.size-2); w=B.tw(d,txt,f)
        x=540-w/2; y=1456
        d.rounded_rectangle([x-28,y-14,x+w+28,y+78],radius=20,fill=(0,0,0,170)); d.text((x,y),txt,font=f,fill=B.TEXT)
    return captions
def run_cont(B, frame, ev_fn, saida):
    N,D,starts,TOTAL,FPS,W,H=B.N,B.D,B.starts,B.TOTAL,B.FPS,B.W,B.H
    if os.environ.get("PREVIEW"):
        os.makedirs("previa",exist_ok=True)
        for i in range(N):
            for k,q in enumerate((0.35,0.9)): frame(starts[i]+D[i]*q).save(f"previa/c{i}_{k}.png")
        print("previa ok",round(TOTAL,1)); return
    sr=44100; out=np.zeros(int(TOTAL*sr)+sr,dtype=np.int16)
    w=wave.open("voz_cont.wav"); a_=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16); s=int(0.3*sr); out[s:s+len(a_)]=a_[:len(out)-s]
    def ld(n):
        w=wave.open(f"sfx/{n}.wav"); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)/32768
    snd={n:ld(n) for n in ("whoosh","keys","tick","chime","impact","success")}
    ev=[(starts[i]-0.2,"whoosh",0.12) for i in range(1,N)]+ev_fn(snd)
    fx=np.zeros(len(out))
    for t0,nm,v in ev:
        s=int(t0*sr)
        if 0<=s<len(fx): e=min(len(fx),s+len(snd[nm])); fx[s:e]+=snd[nm][:e-s]*v
    mixed=np.clip((out.astype(np.float64)+fx*32767*0.5)*0.85,-32767,32767).astype(np.int16)
    wf=wave.open("voz_mix.wav","wb");wf.setnchannels(1);wf.setsampwidth(2);wf.setframerate(sr);wf.writeframes(mixed.tobytes());wf.close()
    ff=os.environ.get("FFMPEG","ffmpeg")
    p_=subprocess.Popen([ff,"-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","voz_mix.wav",
     "-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-preset","fast","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",saida],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
    for i in range(int(TOTAL*FPS)): p_.stdin.write(frame(i/FPS).tobytes())
    p_.stdin.close();p_.wait(); print("ok",round(TOTAL,1))
