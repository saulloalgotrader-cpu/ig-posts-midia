"""Layouts de slide (feed 1080×1350), story/reel (1080×1920) e legendas queimadas. Tudo vem de brand.json."""
import json
import random
from pathlib import Path

from .brand import LayoutError, brand, color
from .canvas import Canvas
from .text import fit, font, layout_lines, line_width, plain, word_count

W = 1080
MX = 64
CW = W - 2 * MX  # largura útil
FEED_H = 1350
VERT_H = 1920


def _tone(tone):
    return {"gain": color("gain"), "loss": color("loss"), "accent": color("accent"), None: color("accent"), "neutral": color("muted")}[tone]


class Flow:
    """Cursor vertical que falha se o conteúdo passar do limite (a peça nunca sai fora da margem)."""

    def __init__(self, y, limit, what):
        self.y, self.limit, self.what = y, limit, what

    def add(self, dy):
        self.y += dy
        if self.y > self.limit + 0.5:
            raise LayoutError(f"{self.what}: conteúdo passa do limite ({self.y:.0f} > {self.limit:.0f}px). Reduza texto, itens ou imagem.")


# ============================== FEED (carrossel / post) ==============================
def _footer_lines(spec, slide):
    parts = []
    if slide.get("source"):
        parts.append(slide["source"])
    if spec.get("risk_notice") and (slide.get("risk") or slide.get("layout") == "cta"):
        parts.append(spec["risk_notice"])
    lines = []
    for p in parts:
        lines += layout_lines(p, 400, 27, CW)
    if len(lines) > 3:
        raise LayoutError("Rodapé (fonte + aviso) passa de 3 linhas; encurte.")
    return lines


def _chrome_feed(cv, spec, idx, total, footer):
    handle = spec.get("handle", brand()["handle"])
    cv.draw_lines([[(handle, None, "text")]], MX, 72, 29, 500, color("muted"), lh=1.2)
    num = f"{idx + 1:02d}/{total:02d}"
    wnum = cv.text_width(num, "text", 500, 29)
    cv.draw_lines([[(num, None, "text")]], W - MX - wnum, 72, 29, 500, color("muted"), lh=1.2)
    bottom = 1190
    lh = 27 * 1.35
    top = bottom - len(footer) * lh
    if footer:
        cv.draw_lines(footer, MX, top, 27, 400, color("muted"), lh=1.35)
    lw = cv.logo(MX, 1206, 72, spec.get("logo", "white"))
    x0, x1, y = MX + lw + 40, W - MX, 1242
    gap, n = 10, total
    segw = (x1 - x0 - gap * (n - 1)) / n
    for i in range(n):
        cv.rrect([x0 + i * (segw + gap), y - 3, x0 + i * (segw + gap) + segw, y + 3], fill=color("accent") if i <= idx else color("border"), radius=3)
    return (top - 28) if footer else 1170


def _label(cv, slide, y):
    """Rótulo dourado em caixa alta + filete dourado (assinatura da marca)."""
    if slide.get("label"):
        yy = cv.caps(slide["label"], MX, y, 32, 600, color("accent"))
        cv.hairline(MX, yy + 2, CW)
        return yy + 12
    return y


def _card(cv, y, h, border=None, brackets=False):
    cv.card([MX, y, W - MX, y + h], border=border, brackets=brackets, radius=brand()["card"]["radius"])


def _number_block(cv, flow, spec, value, label, tone, fmt="feed", max_h=None):
    """Cartão com número de destaque (JetBrains Mono 500) e rótulo."""
    lo, hi = brand()["sizes_px"][fmt]["big_number"]
    inner = CW - 96
    size = hi
    while size > lo and cv.text_width(value, "mono", 500, size) > inner:
        size -= 4
    if cv.text_width(value, "mono", 500, size) > inner:
        raise LayoutError(f"Número '{value}' não cabe no tamanho mínimo {lo}px.")
    pad = 44
    lab_lines = layout_lines(label, 500, 32, inner) if label else []
    h = pad + size * 1.0 + 20 + len(lab_lines) * 32 * 1.35 + pad
    while max_h and h > max_h and size - 4 >= lo:  # cabe no espaço que sobrou, sem sair da faixa da marca
        size -= 4
        h = pad + size * 1.0 + 20 + len(lab_lines) * 32 * 1.35 + pad
    y0 = flow.y
    flow.add(h)
    _card(cv, y0, h, brackets=True)
    cv.draw_lines([[(value, None, "mono")]], MX + 48, y0 + pad - 4, size, 500, _tone(tone), lh=1.0, mono_weight=500)
    if lab_lines:
        cv.draw_lines(lab_lines, MX + 48, y0 + pad + size + 20, 32, 500, color("muted"), lh=1.35)
    return y0


def _feed_cover(cv, spec, slide, flow):
    flow.y = _label(cv, slide, 160) + 24
    size, lines = fit(slide["headline"], "feed", "cover_headline", CW, 3, 700)
    flow.add(len(lines) * size * 1.08)
    cv.draw_lines(lines, MX, flow.y - len(lines) * size * 1.08, size, 700, color("text"), lh=1.08)
    if slide.get("subtitle"):
        flow.add(28)
        size, lines = fit(slide["subtitle"], "feed", "cover_subtitle", CW, 4, 400)
        y0 = flow.y
        flow.add(len(lines) * size * 1.4)
        cv.draw_lines(lines, MX, y0, size, 400, color("muted"), lh=1.4)
    if slide.get("number"):
        flow.add(36)
        n = slide["number"]
        room = flow.limit - 52 - 16 - flow.y if slide.get("cta") else None
        _number_block(cv, flow, spec, n["value"], n.get("label", ""), n.get("tone"), max_h=room)
    if slide.get("cta"):
        cta_y = flow.limit - 52
        if flow.y > cta_y - 16:
            raise LayoutError("Capa: chamada ('Deslize...') não cabe abaixo do conteúdo.")
        wcta = cv.text_width(slide["cta"], "text", 600, 40)
        cv.draw_lines([[(slide["cta"], "accent", "text")]], W - MX - 64 - wcta, cta_y, 40, 600, color("accent"), lh=1.3)
        cv.arrow(W - MX, cta_y + 26, 44, color("accent"), 4)


def _bullets(cv, flow, items):
    lo, hi = brand()["sizes_px"]["feed"]["list_item"]
    size = min(fit(t, "feed", "list_item", CW - 40, 3, 500)[0] for t in items)
    for t in items:
        lines = layout_lines(t, 500, size, CW - 40)
        y0 = flow.y
        flow.add(len(lines) * size * 1.4 + 14)
        cv.rect([MX, y0 + size * 0.55, MX + 12, y0 + size * 0.55 + 12], color("accent"))
        cv.draw_lines(lines, MX + 40, y0, size, 500, color("text"), lh=1.4)


def _cards(cv, flow, cards):
    size = min(fit(c["text"], "feed", "card_text", CW - 72, 5, 400)[0] for c in cards)
    for c in cards:
        tone = c.get("tone")
        lines = layout_lines(c["text"], 400, size, CW - 72)
        lab = c.get("label")
        h = 34 + (46 if lab else 0) + len(lines) * size * 1.4 + 30
        y0 = flow.y
        flow.add(h + 22)
        border = {"gain": color("gain"), "loss": color("loss")}.get(tone, color("border"))
        _card(cv, y0, h, border)
        yy = y0 + 34
        if lab:
            lc = {"gain": color("gain"), "loss": color("loss")}.get(tone, color("accent"))
            cv.caps(lab, MX + 36, yy, 30, 600, lc)
            yy += 46
        cv.draw_lines(lines, MX + 36, yy, size, 400, color("text"), lh=1.4)


def _feed_content(cv, spec, slide, flow, base_dir):
    flow.y = _label(cv, slide, 160) + 20
    if slide.get("title"):
        size, lines = fit(slide["title"], "feed", "slide_title", CW, 3, 700)
        y0 = flow.y
        flow.add(len(lines) * size * 1.1 + 26)
        cv.draw_lines(lines, MX, y0, size, 700, color("text"), lh=1.1)
    if slide.get("body"):
        if word_count(slide["body"]) > brand()["limits"]["slide_words"]:
            raise LayoutError(f"Corpo do slide com mais de {brand()['limits']['slide_words']} palavras. Divida em dois slides.")
        size, lines = fit(slide["body"], "feed", "body", CW, 6, 400)
        y0 = flow.y
        flow.add(len(lines) * size * 1.45 + 24)
        cv.draw_lines(lines, MX, y0, size, 400, color("text"), lh=1.45)
    if slide.get("items"):
        _bullets(cv, flow, slide["items"])
        flow.add(10)
    if slide.get("cards"):
        _cards(cv, flow, slide["cards"])
    if slide.get("image"):
        box_h = flow.limit - flow.y
        if box_h < 300:
            raise LayoutError("Sobrou menos de 300px para a imagem; reduza o texto do slide.")
        path = (base_dir / slide["image"]).resolve()
        cv.rrect([MX, flow.y, W - MX, flow.y + box_h], fill=color("card"), outline=color("border"), width=2, radius=24)
        cv.paste_fit(path, (MX + 16, flow.y + 16, W - MX - 16, flow.y + box_h - 16))
        flow.y = flow.limit


def _feed_number(cv, spec, slide, flow):
    flow.y = _label(cv, slide, 160) + 20
    if slide.get("title"):
        size, lines = fit(slide["title"], "feed", "slide_title", CW, 3, 700)
        y0 = flow.y
        flow.add(len(lines) * size * 1.1 + 30)
        cv.draw_lines(lines, MX, y0, size, 700, color("text"), lh=1.1)
    _number_block(cv, flow, spec, slide["number"], slide.get("number_label", ""), slide.get("tone"))
    if slide.get("body"):
        flow.add(32)
        size, lines = fit(slide["body"], "feed", "body", CW, 5, 400)
        y0 = flow.y
        flow.add(len(lines) * size * 1.45)
        cv.draw_lines(lines, MX, y0, size, 400, color("text"), lh=1.45)


def _feed_table(cv, spec, slide, flow):
    flow.y = _label(cv, slide, 160) + 20
    if slide.get("title"):
        size, lines = fit(slide["title"], "feed", "slide_title", CW, 3, 700)
        y0 = flow.y
        flow.add(len(lines) * size * 1.1 + 30)
        cv.draw_lines(lines, MX, y0, size, 700, color("text"), lh=1.1)
    cols, rows = slide["columns"], slide["rows"]
    if len(rows) > 7:
        raise LayoutError("Tabela com mais de 7 linhas; divida em dois slides.")
    fr = slide.get("widths") or [1 / len(cols)] * len(cols)
    inner = CW - 64
    xs, x = [], MX + 32
    for f in fr:
        xs.append((x, x + f * inner)); x += f * inner
    lo, hi = brand()["sizes_px"]["feed"]["table_cell"]
    size = hi
    def ok(s):
        return all(cv.text_width(str(c), "mono" if any(ch.isdigit() for ch in str(c)) else "text", 500, s) <= (xs[i][1] - xs[i][0]) - 16 for r in rows for i, c in enumerate(r))
    while size > lo and not ok(size):
        size -= 2
    if not ok(size):
        raise LayoutError("Células da tabela não cabem no tamanho mínimo; encurte ou reduza colunas.")
    row_h = size * 1.9
    head_h = 30 * 1.8
    h = 24 + head_h + len(rows) * row_h + 16
    y0 = flow.y
    flow.add(h)
    _card(cv, y0, h)
    yy = y0 + 24
    for i, c in enumerate(cols):
        a, b = xs[i]
        cv.draw_lines([[(c, None, "text")]], a, yy, 29, 600, color("muted"), lh=1.2, align="left" if i == 0 else "right", width=b - a)
    yy += head_h
    cv.line([(MX + 32, yy - 6), (W - MX - 32, yy - 6)], color("border"), 2)
    for r in rows:
        for i, c in enumerate(r):
            a, b = xs[i]
            c = str(c)
            st = None
            if slide.get("color_signs") and i > 0:
                st = "gain" if c.startswith("+") else "loss" if c.startswith(("-", "−")) else None
            kind = "mono" if any(ch.isdigit() for ch in c) else "text"
            cv.draw_lines([[(c, st, kind)]], a, yy + (row_h - size) / 2 - 4, size, 500, color("text"), lh=1.0, align="left" if i == 0 else "right", width=b - a)
        yy += row_h


def _feed_cta(cv, spec, slide, flow):
    flow.y = _label(cv, slide, 160) + 20
    size, lines = fit(slide["headline"], "feed", "cta_headline", CW, 3, 700)
    y0 = flow.y
    flow.add(len(lines) * size * 1.1 + 26)
    cv.draw_lines(lines, MX, y0, size, 700, color("text"), lh=1.1)
    if slide.get("body"):
        size, lines = fit(slide["body"], "feed", "body", CW, 4, 400)
        y0 = flow.y
        flow.add(len(lines) * size * 1.45 + 28)
        cv.draw_lines(lines, MX, y0, size, 400, color("text"), lh=1.45)
    offer = slide.get("offer")
    if offer:
        tsize, tlines = fit(offer["title"], "feed", "offer_title", CW - 80, 2, 700)
        lo, hi = brand()["sizes_px"]["feed"]["offer_price"]
        h = 40 + len(tlines) * tsize * 1.15 + 18 + hi * 1.0 + (44 if offer.get("price_note") else 0) + 36
        y0 = flow.y
        flow.add(h + 30)
        _card(cv, y0, h)
        yy = y0 + 40
        cv.draw_lines(tlines, MX + 40, yy, tsize, 700, color("text"), lh=1.15)
        yy += len(tlines) * tsize * 1.15 + 18
        cv.draw_lines([[(offer["price"], None, "mono")]], MX + 40, yy, hi, 500, color("accent"), lh=1.0)
        if offer.get("price_note"):
            cv.draw_lines(layout_lines(offer["price_note"], 400, 30, CW - 80), MX + 40, yy + hi + 12, 30, 400, color("muted"), lh=1.3)
    if slide.get("button"):
        bh = 112
        bsize = 44
        bw = cv.text_width(slide["button"], "text", 600, bsize) + 96
        y0 = flow.y
        flow.add(bh)
        cv.rrect([MX, y0, MX + bw, y0 + bh], fill=color("accent"), radius=brand()["card"]["radius"])
        f = font("text", 600, bsize, 2)
        cv.d.text(((MX + bw / 2) * 2, (y0 + bh / 2) * 2), slide["button"], font=f, fill=color("background"), anchor="mm")


def _series(spec):
    if isinstance(spec, list):
        return [float(v) for v in spec]
    rnd = random.Random(spec.get("seed", 7))
    v, out = float(spec.get("start", 0)), []
    for _ in range(spec.get("n", 120)):
        v += spec.get("drift", 1.0) + rnd.gauss(0, spec.get("vol", 4.0))
        out.append(v)
    return out


def _br(v, dec=0):
    return f"{v:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _feed_chart(cv, spec, slide, flow):
    """Curva de capital (ou qualquer série): linha dourada, área em degradê, grade, eixos em JetBrains Mono."""
    flow.y = _label(cv, slide, 160) + 20
    if slide.get("title"):
        size, lines = fit(slide["title"], "feed", "slide_title", CW, 3, 700)
        y0 = flow.y
        flow.add(len(lines) * size * 1.1 + 26)
        cv.draw_lines(lines, MX, y0, size, 700, color("text"), lh=1.1)
    body_h = 0
    if slide.get("body"):
        bsize, blines = fit(slide["body"], "feed", "body", CW, 3, 400)
        body_h = len(blines) * bsize * 1.45 + 28
    ch = slide["chart"]
    series = _series(ch["series"])
    h = min(560, flow.limit - flow.y - body_h)
    if h < 360:
        raise LayoutError("Sobrou menos de 360px para o gráfico; reduza título/texto.")
    y0 = flow.y
    _card(cv, y0, h, brackets=True)
    if ch.get("caption"):
        cv.draw_lines([[(ch["caption"], None, "text")]], MX + 36, y0 + 28, 30, 500, color("muted"), lh=1.2)
    px0, px1 = MX + 150, W - MX - 56
    py0, py1 = y0 + 96, y0 + h - 84
    lo, hi = min(series), max(series)
    pad = (hi - lo) * 0.08
    lo, hi = lo - pad, hi + pad
    for i in range(5):  # grade horizontal + rótulos do eixo Y (mono)
        yy = py0 + (py1 - py0) * i / 4
        cv.line([(px0, yy), (px1, yy)], color("border") + (150,), 1.5)
        val = hi - (hi - lo) * i / 4
        txt = _br(val)
        cv.draw_lines([[(txt, None, "mono")]], MX + 28, yy - 17, 28, 500, color("muted"), lh=1.0, align="right", width=px0 - MX - 44)
    lx, ly = cv.area_chart((px0, py0, px1, py1), series, ymin=lo, ymax=hi)
    xl = ch.get("x_labels")
    if xl:
        cv.draw_lines([[(xl[0], None, "mono")]], px0, y0 + h - 64, 28, 500, color("muted"), lh=1.0)
        cv.draw_lines([[(xl[-1], None, "mono")]], px1 - 220, y0 + h - 64, 28, 500, color("muted"), lh=1.0, align="right", width=220)
    if ch.get("end_label"):
        if ch["end_label"] == "auto":  # resultado = último − primeiro ponto, em R$
            delta = series[-1] - series[0]
            ch = {**ch, "end_label": f"{'+' if delta >= 0 else '-'}R$ {_br(abs(delta))}"}
        tw = cv.text_width(ch["end_label"], "mono", 500, 38) + 40
        bx1 = min(px1 + 40, lx + 30)
        by1 = max(py0 + 10, ly - 36)
        cv.rrect([bx1 - tw, by1 - 58, bx1, by1], fill=color("background"), outline=color("accent"), width=2, radius=14)
        cv.draw_lines([[(ch["end_label"], "gain" if ch.get("end_tone") == "gain" else None, "mono")]], bx1 - tw + 20, by1 - 49, 38, 500, color("accent"), lh=1.0)
    flow.y = y0 + h
    if slide.get("body"):
        flow.add(28)
        y1 = flow.y
        flow.add(len(blines) * bsize * 1.45 - 28 + 28)
        cv.draw_lines(blines, MX, y1, bsize, 400, color("text"), lh=1.45)


FEED_LAYOUTS = {"chart": _feed_chart, "cover": _feed_cover, "content": _feed_content, "number": _feed_number, "table": _feed_table, "cta": _feed_cta}


def render_feed_slide(spec, slide, idx, total, base_dir):
    cv = Canvas(W, FEED_H)
    footer = _footer_lines(spec, slide)
    limit = _chrome_feed(cv, spec, idx, total, footer)
    flow = Flow(160, limit, f"slide {idx + 1} ({slide['layout']})")
    fn = FEED_LAYOUTS[slide["layout"]]
    fn(cv, spec, slide, flow, base_dir) if fn is _feed_content else fn(cv, spec, slide, flow)
    return cv


# ============================== STORY / REEL (1080×1920) ==============================
def _vert_roles(fmt, layout):
    if fmt == "story":
        return dict(label=("story", "label"), head=("story", "headline"), body=("story", "body"), num=("story", "big_number"), button=("feed", "cta_button"), notice=("story", "min_text"))
    head = {"cover": "cover_headline", "end": "end_call"}.get(layout, "hook")
    return dict(label=("reel", "label"), head=("reel", head), body=("reel", "body"), num=("reel", "big_number"), button=("feed", "cta_button"), notice=("reel", "notice"))


def render_vertical(spec, slide, idx, total, fmt):
    cv = Canvas(W, VERT_H)
    sz = brand()["safe_zone"]
    top = sz[fmt]["top"]
    bottom = VERT_H - sz[fmt]["bottom"]
    layout = slide["layout"]
    roles = _vert_roles(fmt, layout)
    lim = brand()["limits"]
    head = slide.get("headline") or slide.get("hook") or slide.get("title") or ""
    if layout == "cover" and fmt == "reel":
        if word_count(head) > lim["cover_words"]:
            raise LayoutError(f"Capa com mais de {lim['cover_words']} palavras: {plain(head)!r}")
        top, bottom = (VERT_H - 1350) // 2, (VERT_H + 1350) // 2  # título dentro da área central 1080×1350
    if layout == "hook" and word_count(head) > lim["reel_hook_words"]:
        raise LayoutError(f"Gancho com mais de {lim['reel_hook_words']} palavras: {plain(head)!r}")
    centered = layout == "cover"
    align = "center" if centered else "left"

    handle = spec.get("handle", brand()["handle"])
    # selo + logo dentro da zona segura (canto inferior esquerdo)
    lw = cv.logo(MX, bottom - 72, 72, spec.get("logo", "white"))
    cv.draw_lines([[(handle, None, "text")]], MX + lw + 24, bottom - 72 + 20, 30, 500, color("muted"), lh=1.2)
    foot_lines = []
    nsize = brand()["sizes_px"][roles["notice"][0]][roles["notice"][1]]
    nsize = nsize if isinstance(nsize, int) else nsize[0]
    if slide.get("source"):
        foot_lines += layout_lines(slide["source"], 400, nsize, CW)
    if spec.get("risk_notice") and (slide.get("risk") or layout == "end"):
        foot_lines += layout_lines(spec["risk_notice"], 400, nsize, CW)
    foot_h = len(foot_lines) * nsize * 1.35
    foot_top = bottom - 72 - 28 - foot_h
    if foot_lines:
        cv.draw_lines(foot_lines, MX, foot_top, nsize, 400, color("muted"), lh=1.35)
    area_bottom = (foot_top - 28) if foot_lines else (bottom - 72 - 28)

    # monta os blocos e mede a altura total para centralizar verticalmente
    blocks = []  # (altura, função de desenho(y))
    if slide.get("label"):
        ls = brand()["sizes_px"][roles["label"][0]][roles["label"][1]][1]
        blocks.append((ls * 1.3 + 24, lambda y, t=slide["label"], s=ls: cv.caps(t, MX, y, s, 600, color("accent"), align=align, width=CW)))
    if head:
        hs, hl = fit(head, roles["head"][0], roles["head"][1], CW, 4 if not centered else 4, 700)
        blocks.append((len(hl) * hs * 1.08 + 28, lambda y, hl=hl, hs=hs: cv.draw_lines(hl, MX, y, hs, 700, color("text"), lh=1.08, align=align, width=CW)))
    if slide.get("number"):
        lo, hi = brand()["sizes_px"][roles["num"][0]][roles["num"][1]]
        ns = hi
        while ns > lo and cv.text_width(slide["number"], "mono", 500, ns) > CW:
            ns -= 4
        if cv.text_width(slide["number"], "mono", 500, ns) > CW:
            raise LayoutError(f"Número {slide['number']!r} não cabe em {lo}px.")
        blocks.append((ns * 1.0 + 12, lambda y, ns=ns: cv.draw_lines([[(slide["number"], None, "mono")]], MX, y, ns, 500, _tone(slide.get("tone")), lh=1.0, align=align, width=CW)))
        if slide.get("number_label"):
            nl = layout_lines(slide["number_label"], 500, 34, CW)
            blocks.append((len(nl) * 34 * 1.35 + 24, lambda y, nl=nl: cv.draw_lines(nl, MX, y, 34, 500, color("muted"), lh=1.35, align=align, width=CW)))
    if slide.get("body"):
        bs, bl = fit(slide["body"], roles["body"][0], roles["body"][1], CW, 6, 400)
        blocks.append((len(bl) * bs * 1.45 + 28, lambda y, bl=bl, bs=bs: cv.draw_lines(bl, MX, y, bs, 400, color("text"), lh=1.45, align=align, width=CW)))
    if slide.get("button"):
        bsz = 44
        bw = cv.text_width(slide["button"], "text", 600, bsz) + 96
        def draw_btn(y, bw=bw, bsz=bsz):
            x0 = MX if not centered else (W - bw) / 2
            cv.rrect([x0, y, x0 + bw, y + 112], fill=color("accent"), radius=brand()["card"]["radius"])
            cv.d.text(((x0 + bw / 2) * 2, (y + 56) * 2), slide["button"], font=font("text", 600, bsz, 2), fill=color("background"), anchor="mm")
        blocks.append((112, draw_btn))
    total_h = sum(h for h, _ in blocks)
    avail = area_bottom - top
    if total_h > avail:
        raise LayoutError(f"{fmt} slide {idx + 1}: conteúdo ({total_h:.0f}px) não cabe na zona segura ({avail:.0f}px).")
    y = top if slide.get("align") == "top" else top + (avail - total_h) / 2
    for h, draw in blocks:
        draw(y)
        y += h
    return cv


def render_caption(text, fmt="reel"):
    """Legenda queimada (PNG transparente 1080×1920): Sora 700, 64–72 px, caixa #0B1426 a 80%, destaque dourado."""
    cv = Canvas(W, VERT_H, transparent=True, grid=False)
    size, lines = fit(text, "reel", "caption_burned", CW - 80, 2, 700)
    lh = 1.2
    text_h = len(lines) * size * lh
    bh = text_h + 40
    bottom = VERT_H - brand()["safe_zone"]["reel"]["bottom"] - 72 - 168  # acima do selo/logo e das linhas de fonte, dentro da zona segura
    y0 = bottom - bh
    widest = max(line_width(ln, 700, size) for ln in lines)
    bw = min(CW, widest + 80)
    x0 = (W - bw) / 2
    cv.rrect([x0, y0, x0 + bw, y0 + bh], fill=color("background") + (204,), radius=16)
    cv.draw_lines(lines, x0 + 40, y0 + 20, size, 700, color("text"), lh=lh, align="center", width=bw - 80)
    return cv


# ============================== ENTRADA ==============================
def render_post(path) -> list:
    """Lê post.json e grava os PNGs na mesma pasta. Retorna os caminhos gerados."""
    p = Path(path)
    spec_path = p / "post.json" if p.is_dir() else p
    base = spec_path.parent
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    fmt = spec.get("formato", "feed")
    slides = spec["slides"]
    out = []
    total = len(slides)
    cap_n = 0
    for i, s in enumerate(slides):
        if s["layout"] == "caption":
            for t in s["texts"]:
                cap_n += 1
                target = base / f"caption_{cap_n:02d}.png"
                render_caption(t).save(target)
                out.append(target)
            continue
        if fmt == "feed":
            cv = render_feed_slide(spec, s, i, total, base)
            name = f"slide_{i + 1:02d}.png"
        else:
            cv = render_vertical(spec, s, i, total, fmt)
            name = "capa.png" if s["layout"] == "cover" and fmt == "reel" else f"{fmt}_{i + 1:02d}.png"
        target = base / name
        cv.save(target)
        out.append(target)
    return out
