"""Texto com marcação, fontes variáveis, quebra de linha e ajuste de tamanho dentro da faixa da marca."""
import re
from functools import lru_cache

from PIL import ImageFont

from .brand import FONT_FILES, LayoutError, brand

# Marcação: **dourado**, [g]ganho[/g], [r]perda[/r]. Palavra com dígito vai em JetBrains Mono.
_TAG = re.compile(r"(\*\*|\[g\]|\[/g\]|\[r\]|\[/r\])")
_HAS_DIGIT = re.compile(r"\d")
GLUE = "\x00"  # prefixo: pedaço colado à palavra anterior (pontuação final fica em Sora, o número em JetBrains Mono)


@lru_cache(maxsize=256)
def font(kind: str, weight: int, size: float, scale: int = 1) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONT_FILES[kind]), int(round(size * scale)))
    f.set_variation_by_axes([weight])
    return f


TIGHT = ",."  # em JetBrains Mono a vírgula/ponto ocupam a célula inteira; aqui ocupam 55%


def measure(kind: str, weight: int, size: float, text: str) -> float:
    """Largura do trecho. Em mono, vírgula e ponto decimais são aproximados dos algarismos (leitura de número)."""
    f = font(kind, weight, size)
    w = f.getlength(text)
    if kind == "mono":
        w -= 0.45 * f.getlength("0") * sum(text.count(c) for c in TIGHT)
    return w


def parse(text: str) -> list:
    """Retorna lista de (palavra, estilo) onde estilo ∈ {None, 'accent', 'gain', 'loss'}; '\\n' vira ('\\n', None)."""
    spans, style, accent = [], None, False
    for part in _TAG.split(text):
        if part == "**":
            accent = not accent
            style = "accent" if accent else None
        elif part == "[g]":
            style = "gain"
        elif part == "[r]":
            style = "loss"
        elif part in ("[/g]", "[/r]"):
            style = "accent" if accent else None
        elif part:
            for i, line in enumerate(part.split("\n")):
                if i:
                    spans.append(("\n", None))
                words = [w for w in line.split(" ") if w]
                # pontuação colada logo após uma marcação (ex.: "**bonito**.") fica junto da palavra anterior
                if words and i == 0 and not line.startswith(" ") and spans and spans[-1][0] != "\n" and words[0][0] in "?!.,;:)":
                    words[0] = GLUE + words[0]
                spans.extend((w, style) for w in words)
    return spans


def plain(text: str) -> str:
    return _TAG.sub("", text)


def word_count(text: str) -> int:
    return len(plain(text).split())


def _kind(word: str, force: str | None) -> str:
    if force:
        return force
    return "mono" if _HAS_DIGIT.search(word) else "text"


_TRAIL = re.compile(r"^(.*?\d%?)([?!.,;:)\]\u201d\u2019]+)$")


def split_word(w: str, force):
    """'70?' -> [('70','mono'), ('\\x00?','text')]: números em mono, pontuação final em Sora."""
    k = _kind(w, force)
    if k == "mono" and not force:
        m = _TRAIL.match(w)
        if m:
            return [(m.group(1), "mono"), (GLUE + m.group(2), "text")]
    return [(w, k)]


def line_width(line, weight: int, size: float, mono_weight: int = 500) -> float:
    sp = font("text", weight, size).getlength(" ")
    total = 0.0
    for i, (w, _, k) in enumerate(line):
        glued = w.startswith(GLUE)
        total += measure(k, mono_weight if k == "mono" else weight, size, w.lstrip(GLUE)) + (0 if glued or i == 0 else sp)
    return total


def layout_lines(text: str, weight: int, size: float, width: float, force: str | None = None, mono_weight: int = 500):
    """Quebra o texto em linhas de no máximo `width`. Cada linha: lista de (palavra, estilo, tipo_fonte)."""
    sp = font("text", weight, size).getlength(" ")
    lines, cur, cur_w = [], [], 0.0
    for w, st in parse(text):
        if w == "\n":
            lines.append(cur); cur, cur_w = [], 0.0
            continue
        parts = split_word(w, force)
        ww = sum(measure(k, mono_weight if k == "mono" else weight, size, t.lstrip(GLUE)) for t, k in parts)
        glued = w.startswith(GLUE)
        extra = ww if (not cur or glued) else sp + ww
        if cur and not glued and cur_w + extra > width:
            lines.append(cur); cur, cur_w = [], 0.0
            extra = ww
        for t, k in parts:
            cur.append((t, st, k))
        cur_w += extra
    if cur:
        lines.append(cur)
    return lines


def fit(text: str, fmt: str, role: str, width: float, max_lines: int, weight: int, force: str | None = None, mono_weight: int = 500):
    """Escolhe o MAIOR tamanho da faixa da marca em que o texto cabe em `max_lines`. Erro se nem no mínimo cabe."""
    rng = brand()["sizes_px"][fmt][role]
    lo, hi = (rng, rng) if isinstance(rng, int) else rng
    size = hi
    while size >= lo:
        lines = layout_lines(text, weight, size, width, force, mono_weight)
        if len(lines) <= max_lines:
            return size, lines
        size -= 2
    raise LayoutError(f"Texto não cabe em {max_lines} linha(s) no tamanho mínimo {lo}px ({fmt}/{role}): {plain(text)[:70]!r}. Encurte o texto.")
