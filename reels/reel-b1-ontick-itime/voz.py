import subprocess, json, wave, sys, os
L = [
 "Seu robô no MetaTrader 5 executa a lógica a cada tick? Esse é um erro comum.",
 "O OnTick roda a cada novo tick de preço. Sem controle, a mesma lógica pode rodar dezenas de vezes dentro de um único candle.",
 "A solução é guardar o horário do último candle que você já processou.",
 "Leia o horário do candle atual com iTime. Se for igual ao último, saia da função. Se for novo, siga e atualize.",
 "Pronto. Agora a sua lógica roda uma vez por candle.",
 "Salva esse post para consultar depois, e comenta ROBÔ para falar sobre o seu projeto.",
]
# Voz ElevenLabs (eleven_multilingual_v2), voz Brian. A chave vem da variavel ELEVENLABS_API_KEY (nunca no repo).
import urllib.request
K=os.environ["ELEVENLABS_API_KEY"]; VID=os.environ.get("VOZ_ID","nPczCjzI2devNBz1zQrb")
FF=os.environ.get("FFMPEG","ffmpeg")
durs=[]
for i,t in enumerate(L):
    r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VID}?output_format=mp3_44100_128",
      data=json.dumps({"text":t,"model_id":"eleven_multilingual_v2","voice_settings":{"stability":0.5,"similarity_boost":0.75,"style":0.2}},ensure_ascii=False).encode("utf8"),
      headers={"xi-api-key":K,"Content-Type":"application/json; charset=utf-8"})
    open(f"l{i}.mp3","wb").write(urllib.request.urlopen(r).read())
    subprocess.run([FF,"-y","-loglevel","error","-i",f"l{i}.mp3","-ar","44100","-ac","1","-af","loudnorm=I=-16:TP=-1.5","-c:a","pcm_s16le",f"l{i}.wav"],check=True)
    os.remove(f"l{i}.mp3")
    w=wave.open(f"l{i}.wav"); durs.append(w.getnframes()/w.getframerate())
json.dump({"lines":L,"durs":durs},open("voz.json","w"),ensure_ascii=False)
print(durs, sum(durs))
