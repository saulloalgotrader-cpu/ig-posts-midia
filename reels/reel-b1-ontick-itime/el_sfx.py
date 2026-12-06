# Gera efeitos sonoros reais com o ElevenLabs (Sound Effects) em sfx/*.wav. Chave em ELEVENLABS_API_KEY.
import os,json,subprocess,urllib.request
K=os.environ["ELEVENLABS_API_KEY"]; FF=os.environ.get("FFMPEG","ffmpeg")
FX={
 "whoosh":("short soft whoosh transition, clean, subtle, tech UI",0.6),
 "keys":("single soft mechanical keyboard key press, clean, quiet",0.5),
 "tick":("tiny digital tick click, UI counter, very short",0.5),
 "chime":("soft pleasant UI notification chime, clean, single note",1.2),
 "impact":("deep soft cinematic impact thud with short sub bass, clean",1.0),
 "success":("short positive UI success sound, two ascending notes, clean",1.2),
}
os.makedirs("sfx",exist_ok=True)
for n,(p,d) in FX.items():
    if os.path.exists(f"sfx/{n}.wav"): continue
    r=urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128",
      data=json.dumps({"text":p,"duration_seconds":d,"prompt_influence":0.5}).encode(),headers={"xi-api-key":K,"Content-Type":"application/json"})
    open(f"sfx/{n}.mp3","wb").write(urllib.request.urlopen(r).read())
    subprocess.run([FF,"-y","-loglevel","error","-i",f"sfx/{n}.mp3","-ar","44100","-ac","1","-c:a","pcm_s16le",f"sfx/{n}.wav"],check=True); os.remove(f"sfx/{n}.mp3"); print(n,"ok")
