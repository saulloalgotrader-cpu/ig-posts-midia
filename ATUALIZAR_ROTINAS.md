# Como atualizar as rotinas para o novo design (passo a passo no painel)

As rotinas foram criadas por API, então **só você** pode editar o texto delas (o assistente não tem permissão para alterar rotinas que não criou). Abra cada link, use Ctrl+F para achar o trecho indicado e troque pelo bloco novo. As regras editoriais, ofertas, aprovação, fila e publicação **não mudam**.

Cada rotina precisa de 3 trocas:
- **A.** O trecho de visual/render (bloco novo abaixo).
- **B.** No passo 2 de "DEPOIS DA APROVAÇÃO", trocar `crie a pasta AAAA-MM-DD-assunto-curto (data de Brasília); copie somente os PNGs finais; commit;` por `use a pasta AAAA-MM-DD-assunto-curto criada no render (data de Brasília); faça git add somente dos slide_NN.png finais (nunca post.json nem outros arquivos); commit;`.
- **C.** No passo 1 de "DEPOIS DA APROVAÇÃO", trocar `(01, 02...)` por `(slide_01, slide_02...)`.

## 1) Calendário e cenário do dia (08:21) — https://claude.ai/code/routines/trig_015NYUeWmnyXb2oHw39sYEt5
## 2) Post técnico do dia (15:07, sai às 18h) — https://claude.ai/code/routines/trig_01W79sunbL1uz3oReXV2TUsk
## 3) Radar de notícias (10:37 e 16:37) — https://claude.ai/code/routines/trig_01EbN1yjSPxikZxjAVrM3ay5
Troca A: apague do parágrafo que começa em `Leia no Google Drive (conector) "Kit Instagram - guia da marca e regras editoriais v3.md"` até o fim da frase `...texto de corpo de no mínimo 25 px.` (rotinas 1 e 2) ou `...slides, informativo e calmo...` (rotina 3; mantenha "informativo e calmo (informar, alertar, acalmar), 1 tema só, rápido de ler" e "Nunca afirme como fato consumado algo que ainda está em curso; use \"a caminho de\".") e coloque no lugar:

> Leia no Google Drive "Kit Instagram - guia da marca e regras editoriais v3.md" (id 1GaWqxTJQ_l6xRrk1bJJFLWkfbPTxwTkC) SOMENTE pelas regras editoriais e de conteúdo (linguagem que qualquer iniciante entende, com um bloco curto para o avançado; regras inegociáveis; legenda; entrega). Os arquivos v2 e os antigos sem versão NÃO devem ser usados.
>
> IDENTIDADE VISUAL E RENDER (obrigatório; nova identidade desde 09/12/2026: azul-meia-noite + dourado, fontes Sora e JetBrains Mono. NÃO use mais a paleta preto e verde neon, a fonte Space Grotesk, o render_carrossel_v3.py nem as partes de visual do guia v3 do Drive; as regras editoriais do guia v3 continuam valendo): (1) No clone de saulloalgotrader-cpu/ig-posts-midia (git pull --ff-only, branch main) leia README.md, CLAUDE.md, ROTINAS.md, docs/instagram/GUIA_VISUAL_POSTS_REELS.md e docs/BRAND_IDENTITY.md. (2) Crie a pasta AAAA-MM-DD-assunto-curto (data de Brasília) com um post.json (formato feed; modelos em _modelo/ e 2026-12-09-exemplo-identidade/) e gere com pip install -r requirements.txt && python -m render AAAA-MM-DD-assunto-curto (saída slide_01.png...). Layouts: cover, content (cartões, listas, print), number, table, chart, cta. (3) Todo número vira visual e vai em JetBrains Mono automaticamente; para gráficos use o layout chart com series como lista de números reais (fechamentos) e a fonte citada; série simulada (seed) só com o rótulo DADOS ILUSTRATIVOS; não existe mais gráfico estilo MetaTrader 5. Ganho em verde suave e perda em vermelho suave só em dados; destaque dourado em uma palavra por bloco; fio condutor entre slides com perguntas-ponte. (4) Se o render acusar LayoutError, encurte o texto (nunca aumente limites nem reduza a fonte). Rode python -m pytest -q e faça a segunda varredura abrindo cada PNG (só cores da paleta, nada cortado, legível no celular, sem verde neon, no máximo 3 elementos de assinatura por slide). Carrossel de 7 a 9 slides, um slide uma ideia, corpo de slide com no máximo 45 palavras.

(Na rotina 3 use `6 a 8 slides` no lugar de `7 a 9 slides`.)

## 4) Resumo da semana (sáb) e preview da semana (dom) — https://claude.ai/code/routines/trig_016QJMZ8gdQQxZWpu9HRn4Wc
## 5) Carrossel pós-pregão (19:07) — https://claude.ai/code/routines/trig_018Lr82Qk7KCoQn9RWU4QdMd
Troca A: no **PASSO 0**, no primeiro item (guia v3) troque `identidade visual (paleta preto e verde neon do site), ` por nada (o guia v3 vale só pelas regras). No segundo item (`Kit Instagram - render_carrossel_v3.py ...`), apague tudo do item até `...Alta em teal e queda em vermelho, nunca o verde da marca para direção de mercado.` e coloque no lugar:

> IDENTIDADE VISUAL E RENDER (obrigatório; nova identidade desde 09/12/2026: azul-meia-noite + dourado, fontes Sora e JetBrains Mono. NÃO use mais a paleta preto e verde neon, a fonte Space Grotesk, o render_carrossel_v3.py nem as partes de visual do guia v3 do Drive; as regras editoriais do guia v3 continuam valendo): (1) No clone de saulloalgotrader-cpu/ig-posts-midia (git pull --ff-only, branch main) leia README.md, CLAUDE.md, ROTINAS.md, docs/instagram/GUIA_VISUAL_POSTS_REELS.md e docs/BRAND_IDENTITY.md. (2) Crie a pasta AAAA-MM-DD-assunto-curto (data de Brasília) com um post.json (formato feed; modelos em _modelo/ e 2026-12-09-exemplo-identidade/) e gere com pip install -r requirements.txt && python -m render AAAA-MM-DD-assunto-curto (saída slide_01.png...). Layouts: cover, content (cartões, listas, print), number, table, chart, cta. (3) Todo número vira visual e vai em JetBrains Mono automaticamente; para gráficos use o layout chart com series como lista de números reais (fechamentos) e a fonte citada; série simulada (seed) só com o rótulo DADOS ILUSTRATIVOS; não existe mais gráfico estilo MetaTrader 5. Ganho em verde suave e perda em vermelho suave só em dados; destaque dourado em uma palavra por bloco; fio condutor entre slides com perguntas-ponte. (4) Se o render acusar LayoutError, encurte o texto (nunca aumente limites nem reduza a fonte). Rode python -m pytest -q e faça a segunda varredura abrindo cada PNG (só cores da paleta, nada cortado, legível no celular, sem verde neon, no máximo 3 elementos de assinatura por slide). Carrossel de 7 a 9 slides, um slide uma ideia, corpo de slide com no máximo 45 palavras.

Mantenha as frases sobre "Nunca afirme como fato consumado..." / "a caminho de" que existirem.

## 6) Relatório semanal (dom 18:07)
Não gera imagens. Pode ficar como está. Opcional: acrescentar ao PASSO 0 a leitura de `docs/instagram/GUIA_VISUAL_POSTS_REELS.md` do ig-posts-midia para o relatório citar o novo padrão.

## Conferência depois de trocar
Na próxima execução, o PNG deve sair com fundo azul-meia-noite, dourado e fontes Sora/JetBrains Mono (compare com `2026-12-09-exemplo-identidade/`). Se sair preto e verde neon, a rotina ainda está lendo o texto antigo.
