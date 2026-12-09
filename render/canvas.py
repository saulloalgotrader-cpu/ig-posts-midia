"""Tela com supersampling 2x (formas e texto suavizados). Todas as coordenadas são em pixels da peça final."""
from PIL import Image, ImageDraw

from .brand import LOGO, color
from .text import GLUE, TIGHT, font, line_width, measure

S = 2  # fator de supersampling


class Canvas:
    def __init__(self, w: int, h: int, transparent: bool = False, grid: bool = True):
        self.w, self.h = w, h
        mode, bg = ("RGBA", (0, 0, 0, 0)) if transparent else ("RGB", color("background"))
        self.img = Image.new(mode, (w * S, h * S), bg)
        self.d = ImageDraw.Draw(self.img, "RGBA")
        if grid and not transparent:
            self._grid()

    # ---- fundo -------------------------------------------------------------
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
        alpha = layer.getchannel("A")
        from PIL import ImageChops
        layer.putalpha(ImageChops.multiply(alpha, mask))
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
