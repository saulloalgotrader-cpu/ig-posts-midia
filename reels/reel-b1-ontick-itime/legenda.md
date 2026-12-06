Seu robô roda a lógica a cada tick? 👀

O OnTick dispara a cada novo tick de preço. Sem controle, a mesma lógica pode executar dezenas de vezes dentro de um único candle.

A correção é simples:
1️⃣ Guarde o horário do último candle processado.
2️⃣ Leia o horário do candle atual com iTime.
3️⃣ Se for igual, saia da função. Se for novo, siga e atualize.

Pronto: a lógica roda uma vez por candle.

💾 Salva este post para consultar depois.
💬 Comenta ROBÔ e me conta sobre o seu projeto.

⚠️ Conteúdo educacional. Não é recomendação de compra ou venda e não promete resultado. Operar mercados envolve risco de perda.

#mql5 #metatrader5 #algotrading #robodetrading #expertadvisor #programacao #trading
