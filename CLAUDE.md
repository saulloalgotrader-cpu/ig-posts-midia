# Regras para o assistente neste repositório

## Identidade visual (obrigatória)
- Toda peça nova (post, carrossel, story, reel, capa, legenda queimada) é gerada por `python -m render <pasta>` a partir de um `post.json`. **Não desenhe peças à mão nem em HTML solto**: o renderizador aplica paleta, fontes, tamanhos, margens, zona segura e limites de texto da marca.
- Valores de cor/fonte/tamanho vêm só de `brand.json` (cópia do guia `docs/instagram/GUIA_VISUAL_POSTS_REELS.md` do repositório `site-saullo-algotrader`). Não escreva hex, fonte ou tamanho em outro lugar. Para mudar a marca, mude o guia e `brand.json` juntos.
- Paleta: azul-meia-noite `#0B1426` + dourado `#C9A55C` (uma ênfase por bloco). Verde `#3FB68B` e vermelho `#E96565` só para dado. **Proibido:** verde neon (`#00FF88`), preto puro, fundo claro, segunda cor de destaque, terceira fonte.
- Fontes: Sora (títulos e texto) e JetBrains Mono (todo número).
- Se o render acusar `LayoutError`, **encurte o texto**; nunca reduza fonte abaixo da faixa nem aumente o limite.
- Antes de entregar: `python -m pytest -q` verde e conferir visualmente os PNGs.

## Conteúdo
- Regras editoriais (sem venda fora das ofertas permitidas, cenário condicional, fonte dos números, aviso de risco, aprovação do Saullo antes de publicar) estão em `docs/instagram/` do repositório `site-saullo-algotrader`.
- Pastas anteriores a 09/12/2026 são histórico (identidade antiga); não regenerar.
