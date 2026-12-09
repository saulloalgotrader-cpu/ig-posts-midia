# Como as rotinas de posts devem criar as peças (novo design)

Cole este bloco no texto de cada rotina em claude.ai/code/routines (08:21, 12:07, 19:07, radar de notícias, fim de semana, educativo):

```
IDENTIDADE VISUAL (obrigatória, desde 09/12/2026): não use mais preto + verde neon.
1. Clone/atualize saulloalgotrader-cpu/ig-posts-midia (branch main) e leia README.md e CLAUDE.md.
2. Leia docs/instagram/GUIA_VISUAL_POSTS_REELS.md e docs/BRAND_IDENTITY.md do repositório saulloalgotrader-cpu/site-saullo-algotrader (branch main).
3. Crie a pasta AAAA-MM-DD-tema/ no ig-posts-midia com um post.json (modelos: _modelo/, _modelo-reel/, _modelo-story/, 2026-12-09-exemplo-identidade/).
4. pip install -r requirements.txt && python -m render AAAA-MM-DD-tema  (gera slide_NN.png; para reel gera capa.png, reel_NN.png e caption_NN.png).
5. Se der LayoutError, encurte o texto (nunca aumente limite nem diminua fonte). Rode python -m pytest -q.
6. Confira visualmente os PNGs, faça commit na main do ig-posts-midia e use as URLs raw fixadas no commit na ig_queue, como hoje.
7. Todas as regras editoriais atuais seguem valendo (fontes dos números, cenário condicional, aviso de risco, aprovação do Saullo antes de publicar).
```

Reels: o renderizador entrega capa (1080×1920), quadros e legendas queimadas em PNG; a montagem do vídeo continua sendo feita pela rotina/ferramenta de vídeo, usando esses quadros e a paleta e as fontes do guia.
