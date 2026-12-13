"""Fundo animado dos reels: gráfico no estilo MT5 (candles, Bollinger, Ichimoku, médias móveis, volume) que rola devagar para a esquerda.
Série SINTÉTICA e decorativa (semente fixa): não representa dado real nem resultado. Fica bem apagada e esmaecida nas bordas, como o fundo do site.
Uso:  fx = FundoAnimado(W, H, segundos);  im = fx.aplicar(im_rgb, t)
"""
import numpy as np
from PIL import Image, ImageDraw

GREEN = (0, 255, 136); GREY = (150, 150, 150); GOLD = (245, 184, 61); WHITE = (235, 235, 235)


def _serie(n, seed):
    rs = np.random.RandomState(seed)
    p = 100.0; out = []
    for i in range(n):
        alvo = 100 + 9 * np.sin(i / 17.0) + 4 * np.sin(i / 7.0 + 1.3)   # ondas lentas: tendência e correção
        o = p
        c = o + 0.14 * (alvo - o) + rs.normal(0, 1.6)
        h = max(o, c) + abs(rs.normal(0, 0.9)); l = min(o, c) - abs(rs.normal(0, 0.9))
        out.append([o, h, l, c, 25 + rs.rand() * 75]); p = c
    return np.array(out)


def _sma(x, n):
    return np.array([x[max(0, i - n + 1):i + 1].mean() for i in range(len(x))])


def _mid(h, l, n):
    return np.array([(h[max(0, i - n + 1):i + 1].max() + l[max(0, i - n + 1):i + 1].min()) / 2 for i in range(len(h))])


class FundoAnimado:
    def __init__(self, W=1080, H=1920, segundos=110, vel=30, opacidade=0.42, seed=7742026):
        self.W, self.H, self.vel, self.op = W, H, vel, opacidade
        slot = 26; self.slot = slot
        stripW = W + int(vel * segundos) + 3 * slot
        vis = stripW // slot + 1; warm = 80; ahead = 26
        d = _serie(vis + warm, seed); o, h, l, c, v = d.T
        ma20 = _sma(c, 20); sd = np.array([c[max(0, i - 19):i + 1].std() for i in range(len(c))])
        ma50 = _sma(c, 50); tenkan = _mid(h, l, 9); kijun = _mid(h, l, 26)
        spa = (tenkan + kijun) / 2; spb = _mid(h, l, 52)
        top, bot = int(H * 0.10), int(H * 0.88)
        lo = np.percentile(l[warm:], 4) - 2; hi = np.percentile(h[warm:], 96) + 2
        Y = lambda p: top + (hi - p) / (hi - lo) * (bot - top)
        X = lambda k: k * slot + slot / 2
        im = Image.new("RGBA", (stripW, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(im, "RGBA")
        # grade tracejada estilo MT5
        for k in range(0, vis, 3):
            for yy in range(top - 40, bot + 40, 10): dr.point((X(k), yy), fill=(120, 120, 120, 150))
        for pr in range(int(lo // 10) * 10, int(hi) + 10, 10):
            for xx in range(0, stripW, 10): dr.point((xx, Y(pr)), fill=(120, 120, 120, 140))
        # nuvem de Ichimoku (deslocada 26 candles à frente)
        poly_b, poly_r, run, up = [], [], [], True
        def flush():
            nonlocal run
            if len(run) > 1:
                pts = [(X(k + ahead), Y(a)) for k, a, b in run] + [(X(k + ahead), Y(b)) for k, a, b in reversed(run)]
                dr.polygon(pts, fill=(0, 255, 136, 70) if up else (150, 150, 150, 55))
            run = []
        for k in range(vis - ahead):
            a, b = spa[warm + k], spb[warm + k]; bull = a >= b
            if run and bull != up: prev = run[-1]; flush(); run = [prev]
            up = bull; run.append((k, a, b))
        flush()
        # bandas de Bollinger (tracejadas)
        for sign in (1, -1):
            pts = [(X(k), Y(ma20[warm + k] + sign * 2 * sd[warm + k])) for k in range(vis)]
            for i in range(len(pts) - 1):
                if (i // 2) % 2 == 0: dr.line([pts[i], pts[i + 1]], fill=GREEN + (230,), width=2)
        # volume
        for k in range(vis):
            hh = int(v[warm + k] * 1.4); dr.rectangle([X(k) - 8, H - 120 - hh, X(k) + 8, H - 120], fill=GREEN + (110,))
        # candles: alta cheia em verde, baixa vazada em cinza
        for k in range(vis):
            oo, hh, ll, cc = o[warm + k], h[warm + k], l[warm + k], c[warm + k]; upc = cc >= oo
            col = GREEN if upc else GREY
            dr.line([(X(k), Y(hh)), (X(k), Y(ll))], fill=col + (255,), width=2)
            y1, y2 = sorted((Y(oo), Y(cc))); y2 = max(y2, y1 + 3)
            dr.rectangle([X(k) - 8, y1, X(k) + 8, y2], fill=(col + (255,)) if upc else (0, 0, 0, 255), outline=col + (255,), width=2)
        # médias: MA50 dourada, tenkan clara, kijun verde
        for serie, col, w in ((ma50, GOLD, 3), (tenkan, WHITE, 2), (kijun, GREEN, 3)):
            pts = [(X(k), Y(serie[warm + k])) for k in range(vis)]
            dr.line(pts, fill=col + (235,), width=w)
        self.strip = np.asarray(im)
        # máscara: aparece mais no centro e some nas bordas
        yy, xx = np.mgrid[0:H, 0:W]
        dist = np.sqrt(((xx - W * 0.5) / (W * 0.80)) ** 2 + ((yy - H * 0.48) / (H * 0.52)) ** 2)
        self.mask = np.clip(1.15 - dist, 0, 1) ** 1.4

    def aplicar(self, im, t):
        off = int(t * self.vel)
        crop = self.strip[:, off:off + self.W, :].astype(np.float32)
        a = (crop[..., 3] / 255.0 * self.mask * self.op)[..., None]
        base = np.asarray(im, dtype=np.float32)
        out = base * (1 - a) + crop[..., :3] * a
        return Image.fromarray(out.astype(np.uint8))
