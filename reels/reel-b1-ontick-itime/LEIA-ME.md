# Reel B1: erro comum em MQL5 (OnTick e iTime)

Teste Rodada 1 (variante B). Vídeo aprovado visualmente; áudio com voz neural edge-tts pt-BR-AntonioNeural (Piper faber foi reprovado) e efeitos sonoros em sfx.py; aguarda aprovação do áudio. Legenda em `legenda.md`.

## Como refazer o áudio e o vídeo
1. `npm i @fontsource/space-grotesk @fontsource/jetbrains-mono` nesta pasta (fontes).
2. `VOZ=pt-BR-AntonioNeural FFMPEG=ffmpeg python voz.py` gera `l0..l5.wav` com edge-tts (`pip install edge-tts`; vozes pt-BR: Antonio, Francisca, ThalitaMultilingual).
3. `python3 render.py` monta `voz_full.wav` e `reel_v1.mp4` (1080x1920, 24 fps, precisa de ffmpeg, Pillow e numpy).

Os textos narrados estão em `voz.py` (lista `L`).

Contexto e decisões ficam no Supabase (projeto saullo-algotrader): tabelas `ig_memoria`, `ig_tests`, `ig_learnings`.
