# Como as rotinas devem criar as peças (novo design, desde 09/12/2026)

Regras visuais: `docs/instagram/GUIA_VISUAL_POSTS_REELS.md` e `docs/BRAND_IDENTITY.md` (cópias do repositório do site; se mudarem lá, atualize aqui junto com `brand.json`). Azul-meia-noite + dourado, Sora + JetBrains Mono. **Não use mais** preto + verde neon, Space Grotesk nem o `render_carrossel_v3.py` do Drive.

## Passo a passo
1. `git pull --ff-only` neste repositório (branch main) e leia `README.md`, `CLAUDE.md` e os dois guias acima.
2. Crie a pasta `AAAA-MM-DD-assunto-curto/` com um `post.json` (modelos: `_modelo/`, `_modelo-reel/`, `_modelo-story/`, `2026-12-09-exemplo-identidade/`).
3. `pip install -r requirements.txt && python -m render AAAA-MM-DD-assunto-curto` gera `slide_01.png`... (reel: `capa.png`, `reel_NN.png`, `caption_NN.png`).
4. Layouts de feed: `cover`, `content` (cartões, listas, print), `number`, `table`, `chart` (use `series` como lista de números **reais** com fonte citada; série simulada com `seed` só com o rótulo DADOS ILUSTRATIVOS), `cta`.
5. Se der `LayoutError`, encurte o texto. Rode `python -m pytest -q` e confira visualmente cada PNG (cores só da paleta, nada cortado, legível no celular, no máximo 3 elementos de assinatura por slide).
6. Para publicar: `git add` **somente** dos `slide_NN.png` finais (nunca `post.json` nem outros arquivos), commit e push na main; use as URLs raw fixadas no SHA na `ig_queue`, como antes.
7. Regras editoriais seguem como estão (fontes dos números, cenário condicional, aviso de risco, aprovação do Saullo antes de publicar).

Reels: o renderizador entrega capa (1080×1920), quadros e legendas queimadas em PNG; a montagem do vídeo continua na ferramenta de vídeo, com as cores e fontes do guia.
