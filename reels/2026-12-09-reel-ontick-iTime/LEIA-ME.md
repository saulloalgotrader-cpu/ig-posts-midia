# Reel B1: erro comum em MQL5 (OnTick e iTime)

Teste Rodada 1 (variante B). Vídeo aprovado visualmente; **falta trocar o áudio por voz neural** (Piper pt_BR-faber-medium ou edge-tts).

## Como refazer o áudio e o vídeo
1. `npm i @fontsource/space-grotesk @fontsource/jetbrains-mono` nesta pasta (fontes).
2. Em `voz.py`, troque a geração `espeak-ng` por Piper. Para cada linha de `L`, gerar `l{i}.wav` com a voz neural. O script mede a duração e grava `voz.json`.
3. `python3 render.py` monta `voz_full.wav` e `reel_v1.mp4` (1080x1920, 24 fps, precisa de ffmpeg, Pillow e numpy).

Os textos narrados estão em `voz.py` (lista `L`). A legenda do Instagram ainda não foi escrita.

Contexto e decisões ficam no Supabase (projeto saullo-algotrader): tabelas `ig_memoria`, `ig_tests`, `ig_learnings`.
