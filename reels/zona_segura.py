# Zona segura do Reels (1080x1920). Regras da skill ig-reel: nada acima de y=230, abaixo de y=1440
# nem nos 230 px da direita (x>850). Em vez de reescrever cada cena, a cena e desenhada em duas camadas
# (fundo preto e fundo branco), o canal alfa sai da diferenca entre as duas, e o conteudo e reduzido
# centralizado, com y 231..1437. Cabecalho (barra de progresso) e legenda sao desenhados depois,
# ja dentro das margens. Uso em frame(): return zona_segura(bgfn, cena, header, captions, CUR, t, idx)
import numpy as np
from PIL import Image, ImageDraw

W, H = 1080, 1920
S = 0.95            # escala do conteudo (era 0.87: letras pequenas e conteudo fora do centro)
DX = 540 * (1 - S)  # x'=x*S+DX: reduz em torno do centro (x=540), mantendo o conteudo centralizado
TOP = 250           # y de referencia que nao se move
Y0, Y1 = 230, 1500  # faixa do quadro original que e reduzida

def zona_segura(bgfn, cena, header, captions, cur, t, idx):
    """bgfn(): fundo RGB novo. cena(d): desenha a cena (sem cabecalho nem legenda) em cur[0]."""
    bg = bgfn()
    camadas = []
    for v in (0, 255):
        im = Image.new("RGB", (W, H), (v, v, v)); cur[0] = im
        cena(ImageDraw.Draw(im, "RGBA")); camadas.append(np.asarray(im, np.float32))
    A, B = camadas
    alfa = np.clip(1 - (B - A).mean(axis=2) / 255.0, 0, 1)
    w, h = int(W * S), int((Y1 - Y0) * S)
    Ac = Image.fromarray(np.clip(A[Y0:Y1], 0, 255).astype("uint8")).resize((w, h), Image.LANCZOS)
    ac = Image.fromarray((alfa[Y0:Y1] * 255).astype("uint8")).resize((w, h), Image.LANCZOS)
    ox, oy = int(round(DX)), int(round(TOP + (Y0 - TOP) * S))
    out = np.asarray(bg, np.float32).copy()
    sx0 = max(0, -ox); dx0 = ox + sx0; wx = min(w - sx0, W - dx0)
    Aa = np.asarray(Ac, np.float32)[:, sx0:sx0 + wx]; aa = np.asarray(ac, np.float32)[:, sx0:sx0 + wx, None] / 255.0
    reg = out[oy:oy + h, dx0:dx0 + wx]
    out[oy:oy + h, dx0:dx0 + wx] = reg * (1 - aa) + Aa
    im = Image.fromarray(np.clip(out, 0, 255).astype("uint8")); cur[0] = im
    d = ImageDraw.Draw(im, "RGBA"); header(d, idx); captions(d, t, idx)
    return im
