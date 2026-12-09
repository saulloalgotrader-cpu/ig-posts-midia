"""Tela com supersampling 2x (formas e texto suavizados). Todas as coordenadas são em pixels da peça final."""
import random

import numpy as np
from PIL import Image, ImageChops, ImageDraw

from .brand import LOGO, brand, color
from .text import GLUE, TIGHT, font, line_width, measure

S = 2  # fator de supersampling


class Canvas:
    def __init__(self, w: int, h: int, transparent: bool = False, grid: bool = True, candles: bool = True, seed: int = 7):
        self.w, self.h = w, h
        if transparent:
            self.img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        else:
            self.img = self._background(w * S, h * S)
        self.d = ImageDraw.Draw(self.img, "RGBA")
        if grid and not transparent:
            self._grid()
        if candles and not transparent:
            self._candles(seed)

    # ---- fundo -------------------------------------------------------------
    @staticmethod
    def _background(w, h):
        """Degradê vertical (superfície → fundo) + brilho dourado muito suave no canto superior direito."""
        top, bot = np.array(color("surface"), float), np.array(color("background"), float)
        t = np.linspace(0, 1, h)[:, None, None]
        base = top * (1 - t) + bot * t
        base = np.broadcast_to(base, (h, w, 3)).copy()
        yy, xx = np.mgrid[0:h, 0:w]
        cx, cy, r = w * 1.0, 0.0, max(w, h) * 0.62
        a = np.clip(1 - np.hypot(xx - cx, yy - cy) / r, 0, 1) ** 2 * 0.13  # brilho dourado, no máx. 13%
        gold = np.array(color("accent"), float)
        base = base * (1 - a[..., None]) + gold * a[..., None]
        return Image.fromarray(base.astype("uint8"), "RGB")

    def _candles(self, seed):
        """Marca d'água de candles (muito sutil) na parte de baixo, em azul-aço e dourado."""
        rnd = random.Random(seed)
        n, y_mid, amp = 26, self.h * S * 0.86, self.h * S * 0.07
        step = self.img.width / n
        px = y_mid
        layer = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        for i in range(n):
            o = px
            c = o + rnd.uniform(-1, 1) * amp * 0.9
            hi = min(o, c) - rnd.uniform(0.1, 0.8) * amp * 0.5
            lo = max(o, c) + rnd.uniform(0.1, 0.8) * amp * 0.5
            up = c < o
            col = color("accent") + (30,) if up else color("border") + (70,)
            x = i * step + step / 2
            ld.line([(x, hi), (x, lo)], fill=col, width=2 * S)
            ld.rectangle([x - step * 0.22, min(o, c), x + step * 0.22, max(o, c) + 2], fill=col)
            px = c + (y_mid - c) * 0.18
        fade = Image.linear_gradient("L").resize(self.img.size)  # 0 em cima → 255 embaixo
        fade = fade.point(lambda v: min(255, int(v * 1.6)))
        layer.putalpha(ImageChops.multiply(layer.getchannel("A"), fade))
        self.img.paste(layer, (0, 0), layer)

    def _grid(self):
        """Grade sutil (linhas #263A5C a ~35%) que some nas bordas, como no site."""
        layer = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        line = color("border") + (90,)
        step = 54 * S
        for x in range(0, self.img.width, step):
            ld.line([(x, 0), (x, self.img.height)], fill=line, width=S)
        for y in range(0, self.img.height, step):
            ld.line([(0, y), (self.img.width, y)], fill=line, width=S)
        mask = Image.radial_gradient("L").resize(self.img.size)  # 0 no centro, 255 nas bordas
        mask = mask.point(lambda v: max(0, 255 - int(v * 1.5)))
        layer.putalpha(ImageChops.multiply(layer.getchannel("A"), mask))
        self.img.paste(layer, (0, 0), layer)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    # ---- formas ------------------------------------------------------------
    @staticmethod
    def _s(box):
        return [v * S for v in box]

    def rect(self, box, fill):
        self.d.rectangle(self._s(box), fill=fill)

    def rrect(self, box, fill=None, outline=None, width=0, radius=24):
        self.d.rounded_rectangle(self._s(box), radius=radius * S, fill=fill, outline=outline, width=int(width * S))

    def card(self, box, border=None, brackets=False, radius=24):
        """Cartão premium: degradê vertical sutil, borda de 2 px e realce de 1 px no topo; colchetes dourados opcionais."""
        x0, y0, x1, y1 = [round(v * S) for v in box]
        wpx, hpx = x1 - x0, y1 - y0
        top, bot = np.array(color("elevated"), float), np.array(color("card"), float)
        t = np.linspace(0, 1, hpx)[:, None, None] ** 0.6
        g = np.broadcast_to(top * (1 - t) + bot * t, (hpx, wpx, 3)).astype("uint8")
        tile = Image.fromarray(g, "RGB")
        mask = Image.new("L", (wpx, hpx), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, wpx - 1, hpx - 1], radius=radius * S, fill=255)
        self.img.paste(tile, (x0, y0), mask)
        self.rrect(box, outline=border or color("border"), width=brand()["card"]["border"], radius=radius)
        hl = color("text") + (26,)
        self.d.line([(x0 + radius * S, y0 + S), (x1 - radius * S, y0 + S)], fill=hl, width=S)
        if brackets:
            self.brackets(box)

    def brackets(self, box, size=30, width=4, off=10, fill=None):
        """Colchetes de canto dourados (assinatura 'terminal') em volta de um dado-chave."""
        fill = fill or color("accent")
        x0, y0, x1, y1 = box
        x0, y0, x1, y1 = x0 - off, y0 - off, x1 + off, y1 + off
        for (cx, cy, dx, dy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
            self.line([(cx + dx * size, cy), (cx, cy), (cx, cy + dy * size)], fill, width)

    def hairline(self, x, y, w, fill=None, solid=96):
        """Filete: trecho dourado sólido + resto em degradê até sumir (marca de seção)."""
        fill = fill or color("accent")
        self.rect([x, y, x + solid, y + 4], fill)
        steps = int(w - solid)
        for i in range(0, steps, 4):
            a = int(160 * (1 - i / steps) ** 1.4)
            self.d.rectangle([(x + solid + i) * S, (y + 1) * S, (x + solid + i + 4) * S, (y + 3) * S], fill=fill + (a,))

    def line(self, pts, fill, width):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill, width=int(width * S), joint="curve")

    def arrow(self, x, y, length, fill, width=4):
        """Seta → desenhada (a fonte não garante o glifo). (x, y) = ponta direita."""
        h = length * 0.28
        self.line([(x - length, y), (x, y)], fill, width)
        self.line([(x - h, y - h), (x, y), (x - h, y + h)], fill, width)

    def logo(self, x, y, height, variant="white"):
        lg = Image.open(LOGO[variant])
        w = round(lg.width * height / lg.height)
        lg = lg.resize((w * S, height * S), Image.LANCZOS)
        self.img.paste(lg, (x * S, y * S), lg)
        return w

    def area_chart(self, box, series, line=None, width=6, ymin=None, ymax=None):
        """Curva com área em degradê dourado sob a linha e marcador no último ponto. Retorna (x, y) do último ponto."""
        x0, y0, x1, y1 = box
        lo = min(series) if ymin is None else ymin
        hi = max(series) if ymax is None else ymax
        n = len(series)
        pts = [(x0 + (x1 - x0) * i / (n - 1), y1 - (y1 - y0) * (v - lo) / (hi - lo)) for i, v in enumerate(series)]
        line = line or color("accent")
        layer = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        poly = [(x * S, y * S) for x, y in pts] + [(x1 * S, y1 * S), (x0 * S, y1 * S)]
        mask = Image.new("L", self.img.size, 0)
        ImageDraw.Draw(mask).polygon(poly, fill=255)
        fade = Image.linear_gradient("L").resize((self.img.width, int((y1 - y0) * S))).transpose(Image.FLIP_TOP_BOTTOM)
        fa = Image.new("L", self.img.size, 0)
        fa.paste(fade.point(lambda v: int(v * 0.30)), (0, int(y0 * S)))
        layer.paste(Image.new("RGBA", self.img.size, line + (255,)), (0, 0), ImageChops.multiply(mask, fa))
        self.img.paste(layer, (0, 0), layer)
        self.d = ImageDraw.Draw(self.img, "RGBA")
        self.line(pts, line, width)
        lx, ly = pts[-1]
        for r, a in ((26, 40), (16, 90)):
            self.d.ellipse([(lx - r) * S, (ly - r) * S, (lx + r) * S, (ly + r) * S], fill=line + (a,))
        self.d.ellipse([(lx - 9) * S, (ly - 9) * S, (lx + 9) * S, (ly + 9) * S], fill=color("text"), outline=line, width=3 * S)
        return lx, ly

    def paste_fit(self, path, box, radius=16):
        """Cola uma imagem (print, gráfico) dentro de `box`, preservando proporção e cantos arredondados."""
        x0, y0, x1, y1 = box
        im = Image.open(path).convert("RGB")
        bw, bh = (x1 - x0) * S, (y1 - y0) * S
        r = min(bw / im.width, bh / im.height)
        im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
        mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.width, im.height], radius=radius * S, fill=255)
        ox = x0 * S + (bw - im.width) // 2
        oy = y0 * S + (bh - im.height) // 2
        self.img.paste(im, (ox, oy), mask)
        return im.width // S, im.height // S

    # ---- texto -------------------------------------------------------------
    def _style_color(self, style, default):
        return {"accent": color("accent"), "gain": color("gain"), "loss": color("loss")}.get(style, default)

    def draw_lines(self, lines, x, y, size, weight, fill, lh=1.45, align="left", width=0, mono_weight=500):
        """Desenha linhas já quebradas (text.layout_lines). Retorna o y abaixo do bloco."""
        f_ref = font("text", weight, size, S)
        asc, desc = f_ref.getmetrics()
        line_h = size * lh
        sp = font("text", weight, size).getlength(" ")
        for i, line in enumerate(lines):
            base = (y + i * line_h) * S + ((line_h * S) - (asc + desc)) / 2 + asc
            total = line_width(line, weight, size, mono_weight)
            cx = x if align == "left" else x + (width - total) / 2 if align == "center" else x + width - total
            for j, (w, st, k) in enumerate(line):
                glued = w.startswith(GLUE)
                if j and not glued:
                    cx += sp
                t = w.lstrip(GLUE)
                f = font(k, mono_weight if k == "mono" else weight, size, S)
                col = self._style_color(st, fill)
                if k == "mono" and any(c in t for c in TIGHT):
                    zero = font("mono", mono_weight, size).getlength("0")
                    for ch in t:  # caractere a caractere: vírgula/ponto decimais mais juntos dos algarismos
                        off = -0.225 * zero if ch in TIGHT else 0.0  # centraliza o glifo na célula estreita
                        self.d.text(((cx + off) * S, base), ch, font=f, fill=col, anchor="ls")
                        cx += zero * (0.55 if ch in TIGHT else 1.0)
                else:
                    self.d.text((cx * S, base), t, font=f, fill=col, anchor="ls")
                    cx += measure(k, mono_weight if k == "mono" else weight, size, t)
        return y + len(lines) * line_h

    def caps(self, text, x, y, size, weight, fill, tracking=0.06, align="left", width=0):
        """Rótulo em CAIXA ALTA com espaçamento de letras (+6%)."""
        f = font("text", weight, size, S)
        text = text.upper()
        asc, desc = f.getmetrics()
        adv = [font("text", weight, size).getlength(ch) + size * tracking for ch in text]
        total = sum(adv) - size * tracking
        cx = x if align == "left" else x + (width - total) / 2 if align == "center" else x + width - total
        base = y * S + asc
        for ch, a in zip(text, adv):
            self.d.text((cx * S, base), ch, font=f, fill=fill, anchor="ls")
            cx += a
        return y + size * 1.3

    def text_width(self, text, kind, weight, size):
        return measure(kind, weight, size, text)

    # ---- saída -------------------------------------------------------------
    def save(self, path):
        out = self.img.reduce(S)  # média exata 2x2 (LANCZOS "estoura" a cor em linhas finas)
        if out.mode == "RGBA" and self.img.getpixel((0, 0))[3] != 0:
            out = out.convert("RGB")
        out.save(path, optimize=True)
        return out
