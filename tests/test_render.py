import json
import shutil
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from render import render_post
from render.brand import ROOT, LayoutError, brand, color
from render.text import layout_lines

MODELOS = ["_modelo", "_modelo-reel", "_modelo-story"]


def _copy(name, tmp_path):
    dst = tmp_path / name
    shutil.copytree(ROOT / name, dst, ignore=shutil.ignore_patterns("*.png"))
    return dst


def _spec(tmp_path, fmt, slides, **extra):
    d = tmp_path / "p"
    d.mkdir(exist_ok=True)
    (d / "post.json").write_text(json.dumps({"formato": fmt, "slides": slides, **extra}, ensure_ascii=False), encoding="utf-8")
    return d


def test_brand_files_exist():
    for f in ("fonts/Sora[wght].ttf", "fonts/JetBrainsMono[wght].ttf", "assets/logo-branco.png", "assets/logo-dourado.png", "brand.json"):
        assert (ROOT / f).exists(), f


def test_forbidden_colors_not_in_brand_json():
    cols = {v.lower() for v in brand()["colors"].values()}
    for bad in ("#00ff88", "#000000", "#0b0b0b", "#ffffff"):
        assert bad not in cols


@pytest.mark.parametrize("name", MODELOS)
def test_models_render_with_correct_size_and_brand_colors(name, tmp_path):
    d = _copy(name, tmp_path)
    files = render_post(d)
    assert files
    for f in files:
        im = Image.open(f)
        if f.name.startswith("caption"):
            assert im.size == (1080, 1920) and im.mode == "RGBA"
            continue
        want = (1080, 1350) if name == "_modelo" else (1080, 1920)
        assert im.size == want, f
        a = np.array(im.convert("RGB")).astype(int)
        # degradê azul: topo ≈ superfície (#0F1B31), base ≈ fundo (#0B1426); o brilho dourado fica só no canto superior direito
        def near(px, ref, tol=16):
            return max(abs(int(px[i]) - ref[i]) for i in range(3)) <= tol
        assert near(a[2, 2], color("surface")) and near(a[-3, 2], color("background"))
        # nenhum verde neon (#00FF88) nem preto puro em área relevante
        neon = (a[..., 1] > 200) & (a[..., 0] < 90) & (a[..., 2] < 190)
        assert neon.sum() == 0, f"verde neon em {f}"
        assert ((a.sum(axis=2)) < 6).mean() < 0.001, f"preto puro em {f}"


def test_feed_title_sizes_stay_within_brand_range(tmp_path):
    lo, hi = brand()["sizes_px"]["feed"]["cover_headline"]
    for txt in ("Curto", "Um título um pouco maior para a capa do carrossel"):
        d = _spec(tmp_path, "feed", [{"layout": "cover", "headline": txt}])
        render_post(d)  # não deve levantar; o tamanho é escolhido dentro de [lo, hi]
    assert (lo, hi) == (84, 100)


def test_too_long_text_is_rejected_not_shrunk(tmp_path):
    d = _spec(tmp_path, "feed", [{"layout": "cover", "headline": "palavra " * 40}])
    with pytest.raises(LayoutError):
        render_post(d)


def test_reel_cover_and_hook_word_limits(tmp_path):
    with pytest.raises(LayoutError):
        render_post(_spec(tmp_path, "reel", [{"layout": "cover", "headline": "um dois três quatro cinco seis sete"}]))
    with pytest.raises(LayoutError):
        render_post(_spec(tmp_path, "reel", [{"layout": "hook", "hook": "um dois três quatro cinco seis sete oito nove"}]))


def test_slide_word_limit(tmp_path):
    with pytest.raises(LayoutError):
        render_post(_spec(tmp_path, "feed", [{"layout": "content", "title": "T", "body": "palavra " * 46}]))


def test_numbers_use_mono_and_punctuation_stays_text():
    lines = layout_lines("RSI acima de 70?", 700, 80, 900)
    kinds = {w: k for ln in lines for w, _, k in ln}
    assert kinds["70"] == "mono" and kinds["RSI"] == "text"
    assert any(w.endswith("?") and k == "text" for ln in lines for w, _, k in ln)


def test_reel_caption_inside_safe_zone(tmp_path):
    d = _spec(tmp_path, "reel", [{"layout": "caption", "texts": ["Teste de legenda com **destaque**"]}])
    f = render_post(d)[0]
    alpha = np.array(Image.open(f))[..., 3]
    ys = np.where(alpha.any(axis=1))[0]
    assert ys.max() < 1920 - brand()["safe_zone"]["reel"]["bottom"]
    assert ys.min() > brand()["safe_zone"]["reel"]["top"]


def test_example_post_and_chart_layout_render(tmp_path):
    d = _copy("2026-12-09-exemplo-identidade", tmp_path)
    files = render_post(d)
    assert len(files) == 7 and all(Image.open(f).size == (1080, 1350) for f in files)


def test_punctuation_after_emphasis_is_glued():
    lines = layout_lines("Seu backtest é **bonito**. Mas ele?", 700, 80, 900)
    flat = [w for ln in lines for w, _, _ in ln]
    assert "\x00." in flat  # ponto colado em "bonito", sem espaço antes


def test_brand_board_renders(tmp_path):
    from render.board import render_board

    out = tmp_path / "board.png"
    render_board(out)
    assert Image.open(out).size == (1920, 1080)
