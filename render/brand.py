"""Carrega brand.json e expõe cores, tamanhos e fontes. Nada de cor ou tamanho fixo fora daqui."""
import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONT_FILES = {"text": ROOT / "fonts" / "Sora[wght].ttf", "mono": ROOT / "fonts" / "JetBrainsMono[wght].ttf"}
LOGO = {"white": ROOT / "assets" / "logo-branco.png", "gold": ROOT / "assets" / "logo-dourado.png"}


class LayoutError(ValueError):
    """Conteúdo não cabe nos limites da marca (tamanho mínimo, linhas, palavras ou zona segura)."""


@lru_cache(maxsize=1)
def brand() -> dict:
    return json.loads((ROOT / "brand.json").read_text(encoding="utf-8"))


def hex_rgb(h: str) -> tuple:
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def color(name: str) -> tuple:
    c = brand()["colors"]
    key = {"text": "text", "muted": "textMuted", "accent": "accent", "accent_deep": "accentDeep"}.get(name, name)
    return hex_rgb(c[key])


def size_range(fmt: str, role: str) -> tuple:
    v = brand()["sizes_px"][fmt][role]
    return (v, v) if isinstance(v, int) else (v[0], v[1])
