import subprocess, json, wave
L = [
 "Seu robô no MetaTrader 5 executa a lógica a cada tick? Esse é um erro comum.",
 "O OnTick roda a cada novo tick de preço. Sem controle, a mesma lógica pode rodar dezenas de vezes dentro de um único candle.",
 "A solução é guardar o horário do último candle que você já processou.",
 "Leia o horário do candle atual com iTime. Se for igual ao último, saia da função. Se for novo, siga e atualize.",
 "Pronto. Agora a sua lógica roda uma vez por candle.",
 "Salva esse post para consultar depois, e comenta ROBÔ para falar sobre o seu projeto.",
]
durs=[]
for i,t in enumerate(L):
    subprocess.run(["espeak-ng","-v","mb-br1","-s","160","-p","45",t,"-w",f"l{i}.wav"],check=True)
    w=wave.open(f"l{i}.wav"); durs.append(w.getnframes()/w.getframerate())
json.dump({"lines":L,"durs":durs},open("voz.json","w"),ensure_ascii=False)
print(durs, sum(durs))
