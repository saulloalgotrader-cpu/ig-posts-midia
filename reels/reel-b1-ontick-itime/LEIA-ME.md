# Reel B1: erro comum em MQL5 (OnTick e iTime)

Teste Rodada 1 (variante B). Vídeo aprovado visualmente; áudio regravado com Piper pt_BR-faber-medium (aguarda aprovação do áudio). Legenda em `legenda.md`.

## Como refazer o áudio e o vídeo
1. `npm i @fontsource/space-grotesk @fontsource/jetbrains-mono` nesta pasta (fontes).
2. `python voz.py` gera `l0..l5.wav` com o Piper (`pip install piper-tts` e `python -m piper.download_voices pt_BR-faber-medium`; os arquivos .onnx não vão para o repo).
3. `python3 render.py` monta `voz_full.wav` e `reel_v1.mp4` (1080x1920, 24 fps, precisa de ffmpeg, Pillow e numpy).

Os textos narrados estão em `voz.py` (lista `L`).

Contexto e decisões ficam no Supabase (projeto saullo-algotrader): tabelas `ig_memoria`, `ig_tests`, `ig_learnings`.
