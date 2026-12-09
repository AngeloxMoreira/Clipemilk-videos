"""Renderizador dos vídeos de games do Clipe Milk (9:16, 1080x1920, 30 fps).

uso: python3 render.py roteiro.json [--timing narr.timing.json] [--out arquivo.mp4] [--preview]

O roteiro (veja ../roteiros/exemplo.json) tem uma lista de cenas:
  {"tag": "CURIOSIDADE 1", "title": "O mais vendido do", "key": "PS2",
   "image": "caminho.jpg", "icon": "🏆", "stat": "17 MI", "stat_sub": "cópias só no PS2",
   "say": "texto que o dono narra, com *palavras* de destaque"}
  A última cena com "type": "cta" vira o card final com a logo e o botão de seguir.

Sem --timing, o tempo de cada palavra é estimado (serve para a prévia sem voz).
Com --timing (gerado pelo narracao.py), as cenas e as legendas seguem a voz do dono.
"""
import json, sys, os, math, subprocess, random, argparse, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
W, H, FPS = 1080, 1920, 30

FD = "/usr/share/fonts/opentype/inter/"
F_TITLE = FD + "InterDisplay-Bold.otf"
F_KEY = FD + "InterDisplay-MediumItalic.otf"
F_BLACK = FD + "InterDisplay-Black.otf"
F_SEMI = FD + "InterDisplay-SemiBold.otf"
F_CAP = FD + "InterDisplay-Bold.otf"
F_EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

# paleta da marca: branco + roxo + rosa (neon, pegada Vice City)
WHITE = (255, 255, 255)
PINK = (255, 61, 166)
HOTPINK = (255, 110, 199)
PURPLE = (139, 61, 255)
LILAC = (196, 150, 255)
DIM = (125, 112, 150)
BG_TOP = (18, 6, 34)
BG_BOT = (6, 2, 14)

_fc = {}
def font(p, n):
    k = (p, n)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, n)
    return _fc[k]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in_out(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def ease_back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

# ---------------------------------------------------------------- texto
def tokens_of(say):
    """Divide a fala em palavras, marcando as que estão entre *asteriscos*."""
    out, acc = [], False
    for raw in say.split():
        if raw.startswith("*"): acc = True
        out.append({"text": raw.replace("*", ""), "accent": acc})
        if raw.rstrip(".,!?:;…").endswith("*"): acc = False
    return out

def estimate_timing(words):
    t = 0.35
    for w in words:
        d = 0.13 + 0.052 * len(w["text"])
        w["start"], w["end"] = t, t + d
        t += d + 0.04
        if w["text"][-1:] in ".!?…": t += 0.38
        elif w["text"][-1:] in ",:;": t += 0.16

# ---------------------------------------------------------------- fundo
def make_background(seed):
    rng = random.Random(seed)
    y = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array(BG_TOP, float), np.array(BG_BOT, float)
    grad = (top * (1 - y) + bot * y) * np.ones((1, W, 1))
    bg = Image.fromarray(grad.astype(np.uint8), "RGB").convert("RGBA")
    # holofote vindo de cima
    spot = Image.new("L", (W, H), 0)
    ImageDraw.Draw(spot).polygon([(W / 2 - 70, -10), (W / 2 + 70, -10), (W / 2 + 470, H * 0.66), (W / 2 - 470, H * 0.66)], fill=46)
    spot = spot.filter(ImageFilter.GaussianBlur(60))
    bg.alpha_composite(Image.new("RGBA", (W, H), (235, 200, 255, 0)), (0, 0))
    lay = Image.new("RGBA", (W, H), (230, 190, 255, 0)); lay.putalpha(spot)
    bg.alpha_composite(lay)
    # vinheta
    vig = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vig).ellipse((-W * 0.35, -H * 0.15, W * 1.35, H * 1.1), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    dark.putalpha(Image.eval(vig, lambda v: int((255 - v) * 0.75)))
    bg.alpha_composite(dark)
    # bokeh (camada maior que a tela para poder flutuar)
    BW, BH = W + 300, H + 300
    bok = Image.new("RGBA", (BW, BH), (0, 0, 0, 0))
    d = ImageDraw.Draw(bok)
    cols = [PINK, PURPLE, HOTPINK, LILAC, (255, 140, 90)]
    for _ in range(26):
        r = rng.randint(28, 70)
        x, yy = rng.randint(0, BW), rng.randint(0, BH)
        c = rng.choice(cols)
        d.ellipse((x - r, yy - r, x + r, yy + r), fill=c + (rng.randint(40, 90),))
    bok = bok.filter(ImageFilter.GaussianBlur(14))
    return bg, bok

# ---------------------------------------------------------------- peças
def emoji_img(ch, size):
    e = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(e).text((10, 10), ch, font=font(F_EMOJI, 109), embedded_color=True)
    bb = e.getbbox() or (0, 0, 160, 160)
    e = e.crop(bb)
    s = size / max(e.size)
    return e.resize((max(1, int(e.width * s)), max(1, int(e.height * s))), Image.LANCZOS)

def rounded_mask(w, h, r):
    m = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255)
    return m.resize((w, h), Image.LANCZOS)

def gradient_rect(w, h, c1, c2, horizontal=True):
    a = np.linspace(0, 1, w if horizontal else h)
    a = a[None, :, None] if horizontal else a[:, None, None]
    g = np.array(c1, float) * (1 - a) + np.array(c2, float) * a
    g = g * np.ones((h, w, 1)) if horizontal else g * np.ones((h, w, 1))
    return Image.fromarray(g.astype(np.uint8), "RGB").convert("RGBA")

CW, CH, CR = 950, 548, 40  # cartão da imagem

def synth_art(w, h, icon, label):
    """Arte própria (sem imagem do jogo): céu degradê, sol neon e grade synthwave, com o ícone e o nome."""
    im = gradient_rect(w, h, (40, 8, 80), (255, 70, 160), horizontal=False).convert("RGB")
    d = ImageDraw.Draw(im)
    hz = int(h * 0.62)
    # sol com faixas
    r = int(h * 0.30); cx = w // 2
    sun = Image.new("L", (w, h), 0)
    ImageDraw.Draw(sun).ellipse((cx - r, hz - r * 1.5, cx + r, hz + r * 0.5), fill=255)
    for k in range(6):
        y = int(hz - r * 0.5 + k * r * 0.17)
        ImageDraw.Draw(sun).rectangle((0, y, w, y + 4 + k * 2), fill=0)
    sunc = gradient_rect(w, h, (255, 220, 120), (255, 60, 170), horizontal=False)
    im.paste(sunc.convert("RGB"), (0, 0), sun)
    d.rectangle((0, hz, w, h), fill=(18, 4, 36))
    for i in range(-14, 15):
        d.line([(cx + i * 40, hz), (cx + i * 260, h)], fill=(255, 80, 200), width=2)
    y, k = hz, 6
    while y < h:
        d.line([(0, y), (w, y)], fill=(255, 80, 200), width=2); y += k; k = int(k * 1.45) + 2
    if icon:
        e = emoji_img(icon, int(h * 0.36))
        im.paste(e, ((w - e.width) // 2, int(h * 0.30)), e)
    if label:
        f = font(F_BLACK, 80)
        tw = f.getlength(label)
        if tw > w * 0.7: f = font(F_BLACK, int(80 * w * 0.7 / tw)); tw = f.getlength(label)
        d.text(((w - tw) / 2, int(h * 0.11)), label, font=f, fill=WHITE, stroke_width=6, stroke_fill=(30, 4, 60))
    return im

def pin_layer(text):
    """Etiqueta de local por cima da imagem: 📍 + nome, numa pílula escura com borda rosa."""
    f = font(F_TITLE, 40)
    ic = emoji_img("📍", 44)
    tw = int(f.getlength(text))
    w, h = 24 + ic.width + 12 + tw + 28, 70
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(14, 4, 28, 215), outline=PINK + (255,), width=3)
    lay.alpha_composite(ic, (22, (h - ic.height) // 2))
    d.text((24 + ic.width + 12, h // 2), text, font=f, fill=WHITE, anchor="lm")
    return lay

class Card:
    """Cartão com a imagem do jogo, borda neon e brilho."""
    PAD = 70
    def __init__(self, path, icon=None, label=None, pin=None):
        self.src = None
        self.pin = pin_layer(pin) if pin else None
        BW, BH = int(CW * 1.12), int(CH * 1.12)
        if path and os.path.exists(path):
            im = Image.open(path).convert("RGB")
            if im.width / im.height < 1.3:
                # capa em pé (box art): mostra inteira sobre uma versão desfocada dela mesma
                s = max(BW / im.width, BH / im.height)
                bg = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
                bg = bg.crop(((bg.width - BW) // 2, (bg.height - BH) // 2, (bg.width - BW) // 2 + BW, (bg.height - BH) // 2 + BH))
                bg = bg.filter(ImageFilter.GaussianBlur(28))
                bg = Image.blend(bg, Image.new("RGB", bg.size, (20, 6, 40)), 0.35)
                s2 = BH * 0.86 / im.height
                fg = im.resize((int(im.width * s2), int(im.height * s2)), Image.LANCZOS)
                bg.paste(fg, ((BW - fg.width) // 2, (BH - fg.height) // 2))
                im = bg
            else:
                s = max(BW / im.width, BH / im.height)
                im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
            self.src = im
        elif icon or label:
            self.src = synth_art(BW, BH, icon, label)
        self.mask = rounded_mask(CW, CH, CR)
        P = self.PAD
        # moldura: brilho + borda degradê
        frame = Image.new("RGBA", (CW + 2 * P, CH + 2 * P), (0, 0, 0, 0))
        glow = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).rounded_rectangle((P - 6, P - 6, P + CW + 6, P + CH + 6), CR + 6, fill=PINK + (170,))
        glow = glow.filter(ImageFilter.GaussianBlur(28))
        frame.alpha_composite(glow)
        border = gradient_rect(CW + 12, CH + 12, PINK, PURPLE)
        border.putalpha(rounded_mask(CW + 12, CH + 12, CR + 6))
        frame.alpha_composite(border, (P - 6, P - 6))
        self.frame = frame

    def render(self, k):
        """k: 0..1 progresso da cena (zoom lento na imagem)."""
        P = self.PAD
        out = self.frame.copy()
        if self.src is not None:
            z = 1.0 + 0.10 * k
            iw, ih = self.src.size
            # janela de recorte com proporção do cartão
            win_w = iw / z; win_h = win_w * CH / CW
            if win_h > ih: win_h = ih / z; win_w = win_h * CW / CH
            x0 = (iw - win_w) / 2 + (iw - win_w) * 0.25 * (k - 0.5)
            y0 = (ih - win_h) / 2
            crop = self.src.crop((int(x0), int(y0), int(x0 + win_w), int(y0 + win_h))).resize((CW, CH), Image.BILINEAR)
        else:
            crop = gradient_rect(CW, CH, (40, 14, 70), (20, 6, 40), horizontal=False).convert("RGB")
        # leve escurecida embaixo (para o selo de número aparecer)
        shade = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shade)
        for i in range(160):
            sd.line([(0, CH - i), (CW, CH - i)], fill=(10, 0, 20, int(110 * (1 - i / 160))))
        c = crop.convert("RGBA"); c.alpha_composite(shade)
        c.putalpha(self.mask)
        out.alpha_composite(c, (P, P))
        if self.pin is not None:
            out.alpha_composite(self.pin, (P + 26, P + 24))
        return out

def perspective(img, tilt):
    """Inclinação 3D leve (tilt -1..1) usando transformação de perspectiva."""
    w, h = img.size
    d = int(46 * tilt)
    # pontos de destino: lado esquerdo/direito encolhe
    src = [(0, 0), (w, 0), (w, h), (0, h)]
    dst = [(0, max(0, d)), (w, max(0, -d)), (w, h - max(0, -d)), (0, h - max(0, d))]
    A, B = [], []
    for (x, y), (X, Y) in zip(src, dst):
        A.append([X, Y, 1, 0, 0, 0, -x * X, -x * Y]); B.append(x)
        A.append([0, 0, 0, X, Y, 1, -y * X, -y * Y]); B.append(y)
    coeffs = np.linalg.solve(np.array(A, float), np.array(B, float))
    return img.transform((w, h), Image.PERSPECTIVE, tuple(coeffs), Image.BILINEAR)

def plaque(text):
    """Selo tipo 'placa de troféu' embaixo do cartão (como o 'PASSO 1' da referência)."""
    f = font(F_BLACK, 42)
    tw = int(f.getlength(text))
    w, h = tw + 70, 74
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    g = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).rounded_rectangle((20, 20, 20 + w, 20 + h), 16, fill=PINK + (200,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(12)))
    body = gradient_rect(w, h, HOTPINK, PURPLE)
    body.putalpha(rounded_mask(w, h, 16))
    im.alpha_composite(body, (20, 20))
    d = ImageDraw.Draw(im)
    d.text((20 + 35, 20 + 12), text, font=f, fill=WHITE)
    return im

def stat_badge(stat, sub):
    fb = font(F_BLACK, 96); fs = font(F_SEMI, 36)
    tw = fb.getlength(stat); sw = fs.getlength(sub) if sub else 0
    w = int(max(tw, sw) + 80); h = 150 + (50 if sub else 0)
    im = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    g = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).rounded_rectangle((30, 30, 30 + w, 30 + h), 34, fill=PURPLE + (190,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)))
    body = Image.new("RGBA", (w, h), (24, 8, 44, 240))
    body.putalpha(rounded_mask(w, h, 34))
    im.alpha_composite(body, (30, 30))
    bd = ImageDraw.Draw(im)
    bd.rounded_rectangle((30, 30, 30 + w, 30 + h), 34, outline=HOTPINK, width=4)
    # número com degradê rosa->lilás
    txt = Image.new("L", (int(tw) + 10, 120), 0)
    ImageDraw.Draw(txt).text((0, 0), stat, font=fb, fill=255)
    grad = gradient_rect(txt.width, txt.height, HOTPINK, LILAC)
    grad.putalpha(txt)
    im.alpha_composite(grad, (30 + (w - int(tw)) // 2, 30 + 18))
    if sub:
        bd.text((30 + (w - sw) / 2, 30 + 142), sub, font=fs, fill=(230, 220, 250))
    return im

def selection_box(text, f):
    """Palavra-chave em itálico dentro de uma 'caixa de seleção' (estilo editor de design)."""
    tw = f.getlength(text)
    asc, desc = f.getmetrics()
    padx, pady = 22, 8
    w, h = int(tw + padx * 2), int(asc + desc + pady * 2 - 6)
    im = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((12, 12, 12 + w, 12 + h), fill=(139, 61, 255, 70), outline=LILAC, width=3)
    for (x, y) in [(12, 12), (12 + w, 12), (12, 12 + h), (12 + w, 12 + h)]:
        d.rectangle((x - 9, y - 9, x + 9, y + 9), fill=WHITE, outline=PURPLE, width=3)
    d.text((12 + padx, 12 + pady - 4), text, font=f, fill=WHITE)
    return im, (12, 12)

def title_layer(title, key, tag):
    """Camada do título (topo). Retorna imagem RGBA larga = W."""
    ft = font(F_TITLE, 78); fk = font(F_KEY, 84)
    box, _ = selection_box(key, fk) if key else (None, None)
    gap = 18
    tw = ft.getlength(title) if title else 0
    line_w = tw + (gap + box.width if box else 0)
    two_lines = line_w > W - 80
    h = 300 if two_lines else 200
    im = Image.new("RGBA", (W, h + 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = 0
    if tag:
        fg = font(F_BLACK, 34)
        tg = " ".join(tag.upper())
        gw = fg.getlength(tg)
        d.text(((W - gw) / 2, 0), tg, font=fg, fill=HOTPINK)
        y = 56
    if not two_lines:
        x = (W - line_w) / 2
        if title:
            d.text((x, y + 16), title, font=ft, fill=WHITE)
            x += tw + gap
        if box: im.alpha_composite(box, (int(x), y))
    else:
        if title:
            d.text(((W - tw) / 2, y + 6), title, font=ft, fill=WHITE)
        if box: im.alpha_composite(box, (int((W - box.width) / 2), y + 104))
    return im

def caption_layer(chunk, t):
    """Legenda palavra por palavra: falada = branca, destaque = rosa, ainda não falada = apagada."""
    f = font(F_CAP, 60)
    parts = []
    for w in chunk:
        spoken = t >= w["start"] - 0.02
        col = (PINK if w["accent"] else WHITE) if spoken else DIM
        parts.append((w["text"], col, spoken and t < w["end"] + 0.05))
    space = f.getlength(" ")
    # quebra em até 2 linhas
    lines, cur, cw = [], [], 0
    for p in parts:
        pw = f.getlength(p[0])
        if cur and cw + space + pw > W - 140:
            lines.append(cur); cur, cw = [], 0
        cur.append(p); cw += (space if cw else 0) + pw
    if cur: lines.append(cur)
    im = Image.new("RGBA", (W, 90 * len(lines) + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for li, ln in enumerate(lines):
        lw = sum(f.getlength(p[0]) for p in ln) + space * (len(ln) - 1)
        x = (W - lw) / 2
        for txt, col, cur_w in ln:
            yy = 10 + li * 90 - (6 if cur_w else 0)
            d.text((x, yy), txt, font=f, fill=col, stroke_width=4, stroke_fill=(12, 2, 24))
            x += f.getlength(txt) + space
    return im

def cursor_img():
    im = Image.new("RGBA", (70, 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(6, 4), (6, 70), (22, 55), (34, 82), (46, 76), (34, 50), (56, 50)]
    d.polygon(pts, fill=WHITE, outline=(20, 6, 40))
    d.line(pts + [pts[0]], fill=(20, 6, 40), width=3)
    return im

def follow_button(state):
    w, h = 400, 104
    im = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    if state == 0:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).rounded_rectangle((30, 30, 30 + w, 30 + h), 52, fill=PINK + (200,))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(16)))
        body = gradient_rect(w, h, HOTPINK, PURPLE)
        txt, col = "Seguir", WHITE
    else:
        body = Image.new("RGBA", (w, h), (40, 18, 70, 255))
        txt, col = "Seguindo ✓", (230, 215, 255)
    body.putalpha(rounded_mask(w, h, 52))
    im.alpha_composite(body, (30, 30))
    d = ImageDraw.Draw(im)
    if state: d.rounded_rectangle((30, 30, 30 + w, 30 + h), 52, outline=LILAC, width=3)
    f = font(F_BLACK, 44)
    d.text((30 + (w - f.getlength(txt)) / 2, 30 + 24), txt, font=f, fill=col)
    return im

def ring_img(size, ang):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.arc((8, 8, size - 8, size - 8), ang, ang + 200, fill=PINK, width=10)
    d.arc((8, 8, size - 8, size - 8), ang + 200, ang + 330, fill=PURPLE, width=10)
    g = im.filter(ImageFilter.GaussianBlur(10))
    g.alpha_composite(im)
    return g

# ---------------------------------------------------------------- montagem
def build(spec, timing=None, preview=False):
    scenes = spec["scenes"]
    words = []
    for si, sc in enumerate(scenes):
        sc["_w0"] = len(words)
        for tk in tokens_of(sc.get("say", "")):
            tk["scene"] = si; words.append(tk)
        sc["_w1"] = len(words)
    audio_dur = None
    if timing:
        tm = json.load(open(timing))
        if len(tm["words"]) != len(words):
            sys.exit(f"timing tem {len(tm['words'])} palavras e o roteiro {len(words)}: rode o narracao.py de novo")
        for w, (s, e) in zip(words, tm["words"]): w["start"], w["end"] = s, e
        audio_dur = tm.get("dur")
    else:
        estimate_timing(words)
    for si, sc in enumerate(scenes):
        sc["start"] = 0.0 if si == 0 else words[sc["_w0"]]["start"] - 0.18 if sc["_w1"] > sc["_w0"] else scenes[si - 1]["start"] + 2
    total = words[-1]["end"] + 2.8
    if audio_dur: total = max(total, audio_dur + 0.4)
    for si, sc in enumerate(scenes):
        sc["end"] = scenes[si + 1]["start"] if si + 1 < len(scenes) else total
    # legendas em blocos (sem atravessar cena)
    chunks, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        brk = (w["text"][-1:] in ".!?…,:;" or len(cur) >= 5 or sum(len(x["text"]) for x in cur) > 24
               or nxt is None or nxt["scene"] != w["scene"])
        if brk: chunks.append(cur); cur = []
    for ci, ch in enumerate(chunks):
        ch_start = ch[0]["start"] - 0.08
        ch_end = chunks[ci + 1][0]["start"] - 0.08 if ci + 1 < len(chunks) else ch[-1]["end"] + 0.6
        for w in ch: w["chunk"] = ci
        chunks[ci] = {"words": ch, "start": ch_start, "end": ch_end}
    return scenes, words, chunks, total

def render(spec, timing, out, preview=False):
    scenes, words, chunks, total = build(spec, timing, preview)
    seed = spec.get("seed", 1)
    bg, bok = make_background(seed)
    n_items = sum(1 for s in scenes if s.get("tag"))
    # pré-render por cena
    for sc in scenes:
        sc["_title"] = title_layer(sc.get("title", ""), sc.get("key", ""), sc.get("tag", ""))
        if sc.get("type") == "cta":
            continue
        sc["_card"] = Card(sc.get("image"), sc.get("art_icon"), sc.get("art_label"), sc.get("pin"))
        sc["_icon"] = emoji_img(sc["icon"], 150) if sc.get("icon") else None
        sc["_stat"] = stat_badge(sc["stat"], sc.get("stat_sub", "")) if sc.get("stat") else None
        sc["_plaque"] = plaque(sc["plaque"] if sc.get("plaque") else (f"Nº {sc['n']}" if sc.get("n") else "")) if (sc.get("plaque") or sc.get("n")) else None
    logo = Image.open(os.path.join(ROOT, "assets", "logo_clipemilk.png")).convert("RGBA").resize((520, 520), Image.LANCZOS)
    cur = cursor_img()
    btn0, btn1 = follow_button(0), follow_button(1)
    handle_f = font(F_SEMI, 46)

    N = int(total * FPS)
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast" if not preview else "ultrafast", "-crf", "18", "-pix_fmt", "yuv420p", out + ".video.mp4"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    CARD_Y = 600
    for n in range(N):
        t = n / FPS
        fr = bg.copy()
        fr.alpha_composite(bok.crop((int(150 + 120 * math.sin(t * 0.21)), int(150 + 140 * math.cos(t * 0.17)),
                                     int(150 + 120 * math.sin(t * 0.21)) + W, int(150 + 140 * math.cos(t * 0.17)) + H)))
        si = next(i for i, s in enumerate(scenes) if s["start"] <= t < s["end"] or i == len(scenes) - 1)
        sc = scenes[si]
        lt = t - sc["start"]; dur = sc["end"] - sc["start"]
        k_in = ease_out(lt / 0.45)
        k_out = ease_in_out((lt - (dur - 0.22)) / 0.22) if si + 1 < len(scenes) else 0
        # ---- título
        tl = sc["_title"]
        a = clamp(lt / 0.3) * (1 - k_out)
        ty = 250 + int(40 * (1 - ease_out(lt / 0.35))) - int(30 * k_out)
        if a > 0:
            tl2 = tl if a >= 1 else Image.blend(Image.new("RGBA", tl.size, (0, 0, 0, 0)), tl, a)
            fr.alpha_composite(tl2, (0, ty))
        if sc.get("type") == "cta":
            # ---- card final: logo + @ + botão seguir com clique
            pop = ease_back(lt / 0.55)
            s = max(0.01, 0.4 + 0.6 * pop)
            pulse = 1 + 0.025 * math.sin(lt * 4)
            size = int(520 * s * pulse)
            ring = ring_img(size + 90, (lt * 140) % 360)
            cx, cy = W // 2, 860
            fr.alpha_composite(ring, (cx - ring.width // 2, cy - ring.height // 2))
            lg = logo.resize((size, size), Image.BILINEAR)
            fr.alpha_composite(lg, (cx - size // 2, cy - size // 2))
            d = ImageDraw.Draw(fr)
            ha = clamp((lt - 0.35) / 0.3)
            if ha > 0:
                txt = "@clipemilk"
                d.text(((W - handle_f.getlength(txt)) / 2, 1170 + int(20 * (1 - ha))), txt, font=handle_f,
                       fill=(255, 255, 255, int(255 * ha)))
            ba = ease_back((lt - 0.6) / 0.4)
            if lt > 0.6:
                clicked = lt > 1.75
                b = btn1 if clicked else btn0
                bs = max(0.01, ba) * (0.92 if 1.62 < lt < 1.78 else 1.0)
                bw, bh = int(b.width * bs), int(b.height * bs)
                bb = b.resize((max(1, bw), max(1, bh)), Image.BILINEAR)
                fr.alpha_composite(bb, (W // 2 - bw // 2, 1290 + (b.height - bh) // 2))
                # cursor entra, clica e sai
                ck = ease_in_out((lt - 0.9) / 0.7)
                if lt > 0.9:
                    x = int(W * 0.85 + (W // 2 + 60 - W * 0.85) * ck)
                    y = int(1650 + (1355 - 1650) * ck)
                    if lt > 2.2: y += int(400 * ease_in_out((lt - 2.2) / 0.6))
                    fr.alpha_composite(cur, (x, y))
        else:
            # ---- cartão com a imagem
            k = clamp(lt / max(dur, 0.1))
            card = sc["_card"].render(k)
            tilt = 0.35 * math.sin(t * 0.9 + si)
            card = perspective(card, tilt)
            s_in = 0.75 + 0.25 * ease_back(lt / 0.5)
            s_out = 1 - 0.25 * k_out
            sc_ = s_in * s_out
            cw, ch_ = int(card.width * sc_), int(card.height * sc_)
            card = card.resize((cw, ch_), Image.BILINEAR)
            dx = int(700 * (1 - k_in)) - int(700 * k_out ** 2)
            fy = int(10 * math.sin(t * 1.6))
            if k_out > 0 or k_in < 1:
                card.putalpha(Image.eval(card.getchannel("A"), lambda v, f=min(k_in, 1 - k_out): int(v * clamp(f * 1.3))))
            cx = W // 2 - cw // 2 + dx
            cy = CARD_Y + (Card.PAD * 2 + CH) // 2 - ch_ // 2 + fy
            # disco de luz embaixo (palco)
            fr.alpha_composite(card, (cx, cy))
            if sc["_plaque"] is not None:
                pl = sc["_plaque"]
                pa = ease_back((lt - 0.25) / 0.4)
                if lt > 0.25 and k_out < 0.5:
                    pw, ph = int(pl.width * max(0.01, pa)), int(pl.height * max(0.01, pa))
                    fr.alpha_composite(pl.resize((max(1, pw), max(1, ph))), ((W // 2 - 230 if sc["_stat"] is not None else W // 2) - pw // 2 + dx, CARD_Y + Card.PAD + CH - 10 + fy))
            if sc["_icon"] is not None:
                ia = ease_back((lt - 0.35) / 0.45)
                if lt > 0.35 and k_out < 0.6:
                    ic = sc["_icon"]
                    isz = max(1, int(ic.width * ia))
                    ic2 = ic.resize((isz, max(1, int(ic.height * ia))))
                    ic2 = ic2.rotate(8 * math.sin(t * 2.2), resample=Image.BICUBIC, expand=True)
                    fr.alpha_composite(ic2, (110 - ic2.width // 2 + 40 + dx, CARD_Y + 20 - ic2.height // 2 + int(14 * math.sin(t * 2.0))))
            if sc["_stat"] is not None:
                sa = ease_back((lt - 0.7) / 0.45)
                if lt > 0.7 and k_out < 0.6:
                    st = sc["_stat"]
                    sw, sh = max(1, int(st.width * sa)), max(1, int(st.height * sa))
                    fr.alpha_composite(st.resize((sw, sh)), (W - 30 - sw + dx // 2, CARD_Y + Card.PAD + CH - 40 - sh // 2 + fy))
        # ---- legenda
        ci = next((i for i, c in enumerate(chunks) if c["start"] <= t < c["end"]), None)
        if ci is not None:
            cap = caption_layer(chunks[ci]["words"], t)
            fr.alpha_composite(cap, (0, 1500 if sc.get("type") != "cta" else 1480))
        # ---- flash na troca de cena
        if 0 < lt < 0.07 and si > 0:
            fl = Image.new("RGBA", (W, H), (255, 220, 250, int(34 * (1 - lt / 0.07))))
            fr.alpha_composite(fl)
        p.stdin.write(fr.convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    return scenes, total

# ---------------------------------------------------------------- áudio
def whoosh_track(times, total, path, sr=44100):
    n = int(total * sr) + sr
    x = np.zeros(n)
    rng = np.random.default_rng(7)
    L = int(0.32 * sr)
    tt = np.arange(L) / sr
    envl = np.sin(np.pi * np.clip(tt / 0.32, 0, 1)) ** 2
    for t0 in times:
        o = int(max(0, t0 - 0.12) * sr)
        if o + L < n:
            x[o:o + L] += rng.standard_normal(L) * envl * 0.5
    x = x[: int(total * sr)]
    st = (np.stack([x, x], 1) * 32767 * 0.6).clip(-32767, 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(st.tobytes())

def mix_audio(spec, scenes, total, voice, out_video, out):
    tmp = out + ".tmp"
    os.makedirs(tmp, exist_ok=True)
    music = os.path.join(tmp, "music.wav")
    subprocess.run([sys.executable, os.path.join(HERE, "music.py"), music, str(total + 0.5), str(spec.get("seed", 1))], check=True, capture_output=True)
    wh = os.path.join(tmp, "whoosh.wav")
    whoosh_track([s["start"] for s in scenes[1:]], total + 0.5, wh)
    # trilha quase imperceptível: -33 LUFS por baixo da voz em -14 (na prévia sem voz, -24 para dar para ouvir)
    mus_lufs = -33 if voice else -24
    # o loudnorm roda num passo separado: dentro do amix ele cortava os últimos segundos da voz
    music_n = os.path.join(tmp, "music_norm.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", music, "-af",
                    f"lowpass=f=1500,loudnorm=I={mus_lufs}:TP=-6:LRA=7", "-ar", "48000", music_n], check=True)
    inputs = ["-i", out_video, "-i", music_n, "-i", wh]
    if voice: inputs += ["-i", voice]  # a voz já sai do narracao.py normalizada em -14 LUFS
    fc = "[1:a]apad[m];[2:a]bandpass=f=1800:width_type=h:w=2400,volume=0.16,apad[w];"
    if voice:
        fc += "[3:a]aresample=48000,apad[v];[v][m][w]amix=inputs=3:normalize=0:duration=longest[a]"
    else:
        fc += "[m][w]amix=inputs=2:normalize=0:duration=longest[a]"
    cmd = ["ffmpeg", "-loglevel", "error", "-y"] + inputs + ["-filter_complex", fc, "-map", "0:v", "-map", "[a]",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total:.2f}", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    # conferência: o áudio precisa cobrir o vídeo inteiro
    adur = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=duration",
                                 "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip() or 0)
    if adur < total - 0.2:
        sys.exit(f"ERRO: o áudio tem {adur:.1f}s e o vídeo {total:.1f}s")
    if voice:
        vdur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voice],
                                    capture_output=True, text=True).stdout.strip())
        print(f"VOZ OK: voz {vdur:.1f}s dentro do vídeo de {total:.1f}s (áudio {adur:.1f}s)")
    os.remove(out_video)
    for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("roteiro")
    ap.add_argument("--timing")
    ap.add_argument("--voice", help="áudio limpo da narração (gerado pelo narracao.py)")
    ap.add_argument("--out")
    ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    spec = json.load(open(a.roteiro))
    base = os.path.dirname(os.path.abspath(a.roteiro))
    for sc in spec["scenes"]:
        if sc.get("image") and not os.path.isabs(sc["image"]):
            sc["image"] = os.path.normpath(os.path.join(base, sc["image"]))
    out = a.out or os.path.join(ROOT, "out", spec["id"] + (".previa.mp4" if not a.voice else ".mp4"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    scenes, total = render(spec, a.timing, out, a.preview)
    mix_audio(spec, scenes, total, a.voice, out + ".video.mp4", out)
    print("ok", out, f"{total:.1f}s")
