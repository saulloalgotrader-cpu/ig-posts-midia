# Gera l0..l5.wav com ElevenLabs (voz Brian, eleven_multilingual_v2) a partir de roteiro.json e grava voz.json.
# Chave em ELEVENLABS_API_KEY (nunca no repo). FFMPEG aponta para o ffmpeg.
import os,sys,json,wave,subprocess,urllib.request
K=os.environ["ELEVENLABS_API_KEY"]; VID=os.environ.get("VOZ_ID","nPczCjzI2devNBz1zQrb"); FF=os.environ.get("FFMPEG","ffmpeg")
L=json.load(open("roteiro.json",encoding="utf8"))["linhas"]
durs=[]
for i,t in enumerate(L):
    r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VID}?output_format=mp3_44100_128",
      data=json.dumps({"text":t,"model_id":"eleven_multilingual_v2","voice_settings":{"stability":0.5,"similarity_boost":0.75,"style":0.2}},ensure_ascii=False).encode("utf8"),
      headers={"xi-api-key":K,"Content-Type":"application/json; charset=utf-8"})
    open(f"l{i}.mp3","wb").write(urllib.request.urlopen(r).read())
    subprocess.run([FF,"-y","-loglevel","error","-i",f"l{i}.mp3","-ar","44100","-ac","1","-af","loudnorm=I=-16:TP=-1.5","-c:a","pcm_s16le",f"l{i}.wav"],check=True)
    os.remove(f"l{i}.mp3")
    w=wave.open(f"l{i}.wav"); durs.append(w.getnframes()/w.getframerate())
json.dump({"lines":L,"durs":durs},open("voz.json","w",encoding="utf8"),ensure_ascii=False)
print([round(d,2) for d in durs],round(sum(durs),1))
