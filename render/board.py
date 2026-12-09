"""Quadro da marca (1920×1080): paleta, tipografia e elementos de assinatura. Usado nos guias de identidade."""
from .brand import brand, color
from .canvas import Canvas
from .layouts import _series
from .text import layout_lines, font

W, H = 1920, 1080
NAMES = [
    ("background", "Fundo", "Azul-meia-noite", "Fundo de tudo"),
    ("surface", "Superfície", "Azul-noite", "Faixas e rodapés"),
    ("card", "Cartão", "Azul profundo", "Cartões e painéis"),
    ("elevated", "Elevado", "Azul elevado", "Menus e hover"),
    ("border", "Linha", "Azul-aço", "Bordas e grade"),
    ("text", "Texto", "Off-white", "Títulos e texto"),
    ("textMuted", "Apoio", "Cinza-azulado", "Legendas e rótulos"),
    ("accent", "Destaque", "Dourado champagne", "Uma ênfase por área"),
    ("accentDeep", "Destaque 2", "Dourado queimado", "Gradiente e hover"),
    ("gain", "Ganho", "Verde suave", "Só dado positivo"),
    ("loss", "Perda", "Vermelho suave", "Só dado negativo"),
]


def _t(cv, text, x, y, size, weight, col, kind="text", align="left", width=0, lh=1.2):
    cv.draw_lines([[(text, None, kind)]], x, y, size, weight, col, lh=lh, align=align, width=width)


def render_board(path):
    cv = Canvas(W, H, candles=False)
    b = brand()["colors"]
    # cabeçalho
    lw = cv.logo(72, 56, 96)
    _t(cv, "Saullo AlgoTrader", 72 + lw + 32, 62, 56, 700, color("text"))
    _t(cv, "Identidade visual · Azul-meia-noite + dourado champagne · Sora + JetBrains Mono", 72 + lw + 32, 130, 28, 400, color("muted"))
    cv.hairline(72, 190, W - 144)

    # paleta (4 colunas × 3 linhas)
    _t(cv, "PALETA", 72, 224, 26, 600, color("accent"))
    tw, th, gap = 252, 168, 18
    for i, (key, role, name, use) in enumerate(NAMES):
        x = 72 + (i % 4) * (tw + gap)
        y = 268 + (i // 4) * (th + gap)
        cv.rrect([x, y, x + tw, y + th], fill=color("card"), outline=color("border"), width=2, radius=20)
        cv.rrect([x + 14, y + 14, x + tw - 14, y + 84], fill=tuple(int(b[key].lstrip("#")[j:j + 2], 16) for j in (0, 2, 4)), outline=color("border") if key in ("background", "surface") else None, width=2, radius=12)
        _t(cv, name, x + 18, y + 98, 22, 600, color("text"))
        _t(cv, b[key].upper(), x + 18, y + 128, 24, 500, color("accent"), kind="mono")
    # proporção 70/20/10 na 12ª posição
    x, y = 72 + 3 * (tw + gap), 268 + 2 * (th + gap)
    cv.rrect([x, y, x + tw, y + th], fill=color("card"), outline=color("border"), width=2, radius=20)
    _t(cv, "PROPORÇÃO", x + 18, y + 16, 22, 600, color("muted"))
    bx0, bx1, by = x + 18, x + tw - 18, y + 64
    wd = bx1 - bx0
    cv.rrect([bx0, by, bx0 + wd * .7, by + 36], fill=color("card"), outline=color("border"), width=2, radius=8)
    cv.rrect([bx0 + wd * .7, by, bx0 + wd * .9, by + 36], fill=color("text"), radius=8)
    cv.rrect([bx0 + wd * .9, by, bx1, by + 36], fill=color("accent"), radius=8)
    _t(cv, "70% azul · 20% off-white", x + 18, y + 108, 17, 500, color("text"))
    _t(cv, "10% dourado", x + 18, y + 134, 19, 500, color("accent"))

    # tipografia
    rx = 72 + 4 * (tw + gap) + 56
    _t(cv, "TIPOGRAFIA", rx, 224, 26, 600, color("accent"))
    _t(cv, "Aa", rx, 262, 190, 700, color("text"), lh=1.0)
    _t(cv, "Sora 700", rx + 290, 292, 38, 700, color("text"))
    _t(cv, "títulos e texto", rx + 290, 340, 28, 400, color("muted"))
    _t(cv, "clareza e tecnologia", rx + 290, 376, 28, 400, color("muted"))
    _t(cv, "+R$ 1.240", rx, 486, 84, 500, color("gain"), kind="mono")
    _t(cv, "JetBrains Mono 500 · números", rx, 590, 28, 400, color("muted"))

    # assinatura: card com colchetes + gráfico mini + botão
    cx0, cy0, cx1, cy1 = rx + 12, 668, rx + 592, 900
    cv.card([cx0, cy0, cx1, cy1], brackets=True)
    cv.area_chart((cx0 + 30, cy0 + 40, cx1 - 40, cy1 - 36), _series({"seed": 7, "n": 60, "start": 100, "drift": 1.4, "vol": 5}), width=5)
    cv.rrect([rx, 940, rx + 250, 1012], fill=color("accent"), radius=16)
    cv.d.text(((rx + 125) * 2, 976 * 2), "Link na bio", font=font("text", 600, 32, 2), fill=color("background"), anchor="mm")
    _t(cv, "Colchetes, filete e curva", rx + 276, 950, 24, 500, color("muted"))
    _t(cv, "= assinatura de terminal", rx + 276, 980, 24, 500, color("muted"))

    # rodapé
    _t(cv, "Fonte única: docs/BRAND_IDENTITY.md  ·  Posts e reels: docs/instagram/GUIA_VISUAL_POSTS_REELS.md", 72, 1040, 22, 400, color("muted"))
    cv.save(path)
