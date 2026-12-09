# ig-posts-midia — artes e renderizador do @saullo_algotrader

Repositório das artes aprovadas (uma pasta por post) **e do renderizador que gera posts, carrosséis, stories e reels na identidade da marca** (azul-meia-noite + dourado, Sora + JetBrains Mono).

Guias completos (cópia): [`docs/instagram/GUIA_VISUAL_POSTS_REELS.md`](./docs/instagram/GUIA_VISUAL_POSTS_REELS.md) e [`docs/BRAND_IDENTITY.md`](./docs/BRAND_IDENTITY.md). Instrução para as rotinas: [`ROTINAS.md`](./ROTINAS.md).

Regras de marca: [`brand.json`](./brand.json) (cópia legível por máquina do guia `docs/instagram/GUIA_VISUAL_POSTS_REELS.md` e de `docs/BRAND_IDENTITY.md`, repositório `site-saullo-algotrader`). Se o guia mudar lá, atualize `brand.json` aqui.

## Como gerar uma peça
1. Crie a pasta `AAAA-MM-DD-tema/` e dentro dela um `post.json` (modelos em `_modelo/`, `_modelo-reel/`, `_modelo-story/`).
2. `pip install -r requirements.txt`
3. `python -m render AAAA-MM-DD-tema` grava os PNGs na própria pasta.
4. `python -m pytest -q` valida o renderizador (tamanhos, cores da marca, limites).

Se o texto não couber nos limites da marca, o render **falha com a explicação** (não encolhe a fonte abaixo do mínimo nem sai da margem): encurte o texto.

## Formatos e saídas
| `formato` | Tela | Saída |
|---|---|---|
| `feed` | 1080×1350 | `slide_01.png`, `slide_02.png`... (carrossel ou post) |
| `story` | 1080×1920 (zona segura 250/250) | `story_01.png`... |
| `reel` | 1080×1920 (zona segura 250/400) | `capa.png` (layout `cover`), `reel_NN.png` (quadros), `caption_NN.png` (legendas queimadas transparentes para sobrepor no vídeo) |

## Layouts de `slides[]`
- **Feed:** `cover` (rótulo, `headline`, `subtitle`, `number{value,label,tone}`, `cta`), `content` (`title`, `body` ≤ 45 palavras, `items[]`, `cards[{label,text,tone}]`, `image` com caminho de print/gráfico), `number` (`title`, `number`, `number_label`, `tone`, `body`), `table` (`columns`, `rows`, `widths`, `color_signs`), `cta` (`headline`, `body`, `offer{title,price,price_note}`, `button`).
- **Feed, gráfico:** `chart` (`title`, `body`, `chart{series, caption, x_labels, end_label, end_tone}`). `series` é uma lista de números **ou** `{seed, n, start, drift, vol}` para uma série **simulada** (deve ser rotulada como dado ilustrativo). `end_label: "auto"` escreve o resultado (último − primeiro ponto) em R$.
- **Story/reel:** `cover` (capa de reel, máx. 6 palavras, dentro da área central 1080×1350), `hook` (máx. 8 palavras), `number`, `end`, `story`, `caption` (`texts[]`).
- Campos comuns: `label` (rótulo dourado em caixa alta), `source` (fonte do dado no rodapé), `risk: true` (mostra o aviso de risco do `risk_notice` do post; o slide `cta`/`end` mostra sempre).
- `tone`: `gain` (verde), `loss` (vermelho) ou omitido (dourado). Verde e vermelho **só em dado**.

## Acabamento automático (assinatura da marca)
Todo slide já sai com: fundo em degradê azul com brilho dourado e grade, marca d'água de candles, filete dourado sob o rótulo, cartões premium em degradê e colchetes dourados no dado-chave (número de destaque e gráfico). Regras em `docs/BRAND_IDENTITY.md` seção 5 e `docs/instagram/GUIA_VISUAL_POSTS_REELS.md` seção 4B (repositório do site). Máximo de 3 elementos de assinatura por slide.

- Quadro da marca: `python -m render --board docs/brand/brand-board.png` (gera a imagem usada nos guias).
- Exemplo completo: `2026-12-09-exemplo-identidade/` (carrossel de 7 slides; **exemplo, não foi para a fila de publicação**).

## Marcação de texto
`**palavra**` = dourado (uma ênfase por bloco) · `[g]+R$ 1.240[/g]` = ganho · `[r]-8,3%[/r]` = perda. Todo número vai automaticamente em JetBrains Mono; o resto em Sora.

## Estrutura
```
brand.json        cores, tamanhos, pesos, zonas seguras e limites da marca
fonts/            Sora e JetBrains Mono (variáveis, licença OFL incluída)
assets/           logo branco e dourado (triângulo, sem o texto pequeno)
render/           renderizador (Pillow)
tests/            testes automáticos
_modelo*/         exemplos (post.json + PNGs gerados)
2026-12-09-exemplo-identidade/  carrossel de exemplo com todos os acabamentos (dados ilustrativos)
AAAA-MM-DD-*/     posts publicados. Os anteriores a 09/12/2026 usam a identidade antiga (preto e verde neon) e ficam só como histórico.
```
