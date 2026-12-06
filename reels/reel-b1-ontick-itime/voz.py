import subprocess, json, wave, sys, os
L = [
 "Seu robô no MetaTrader 5 executa a lógica a cada tick? Esse é um erro comum.",
 "O OnTick roda a cada novo tick de preço. Sem controle, a mesma lógica pode rodar dezenas de vezes dentro de um único candle.",
 "A solução é guardar o horário do último candle que você já processou.",
 "Leia o horário do candle atual com iTime. Se for igual ao último, saia da função. Se for novo, siga e atualize.",
 "Pronto. Agora a sua lógica roda uma vez por candle.",
 "Salva esse post para consultar depois, e comenta ROBÔ para falar sobre o seu projeto.",
]
# Voz neural Piper pt_BR-faber-medium (baixar com: python -m piper.download_voices pt_BR-faber-medium)
MODEL=os.environ.get("PIPER_MODEL","pt_BR-faber-medium.onnx")
durs=[]
for i,t in enumerate(L):
    subprocess.run([sys.executable,"-m","piper","-m",MODEL,"-f",f"l{i}.wav","--",t],check=True)
    w=wave.open(f"l{i}.wav"); durs.append(w.getnframes()/w.getframerate())
json.dump({"lines":L,"durs":durs},open("voz.json","w"),ensure_ascii=False)
print(durs, sum(durs))
