"""Capa (thumbnail) do vídeo do Clipe Milk: 1080x1920 JPG, a partir do campo "capa" do roteiro.

uso: python3 capa.py roteiro.json [--out arquivo.jpg]

"capa": {
  "topo": "RED DEAD 2",            # pílula do tema (curta)
  "linha": "TEM UM VAMPIRO",       # 1ª linha do gancho (branca)
  "destaque": "NO RED DEAD 2",     # 2ª linha, na faixa rosa/roxa (a parte que dá curiosidade)
  "sub": "+4 segredos que você nunca viu",  # opcional, frase pequena
  "image": "../midia/yt/rdvamp_04.jpg"      # opcional: padrão = imagem da cena de gancho
}
Tudo que importa fica entre y=240 e y=1680: é o pedaço que aparece no grid do perfil (3:4).
"""
import json, os, sys, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import render as R

W, H = 1080, 1920
SAFE_T, SAFE_B = 240, 1680
MAXW = 960


def fit_font(path, text, size, maxw, d):
    while size > 40 and d.textlength(text, font=R.font(path, size)) > maxw:
        size -= 4
    return R.font(path, size)


def vgrad(h, stops):
    """stops = [(pos 0..1, alpha 0..255)] -> máscara L de altura h."""
    ys = np.linspace(0, 1, h)
    ps, al = zip(*stops)
    a = np.interp(ys, ps, al)
    return Image.fromarray((a[:, None] * np.ones((1, W))).astype(np.uint8), "L")


def make(spec, base_dir, out):
    cp = spec.get("capa") or {}
    hook = spec["scenes"][0]
    img = cp.get("image") or hook.get("image")
    canvas = Image.new("RGBA", (W, H), R.BG_BOT + (255,))
    if img:
        if not os.path.isabs(img): img = os.path.normpath(os.path.join(base_dir, img))
        ph = Image.open(img).convert("RGB")
        ph = ImageOps.fit(ph, (W, H), Image.LANCZOS, centering=(0.5, 0.42))
        canvas.paste(ph.convert("RGBA"))
    else:
        bg, bok = R.make_background(spec.get("seed", 1))
        canvas = bg; canvas.alpha_composite(bok.crop((150, 150, 150 + W, 150 + H)))
    # tinta roxa + escurecer topo e base (texto legível em qualquer imagem)
    tint = Image.new("RGBA", (W, H), (40, 8, 80, 70)); canvas.alpha_composite(tint)
    dark = Image.new("RGBA", (W, H), (8, 2, 18, 255))
    dark.putalpha(vgrad(H, [(0, 235), (0.22, 120), (0.42, 20), (0.52, 60), (0.68, 215), (1, 250)]))
    canvas.alpha_composite(dark)

    d = ImageDraw.Draw(canvas)
    # pílula do tema + logo (topo, dentro da área segura)
    topo = (cp.get("topo") or hook.get("key", "")).upper()
    logo = Image.open(os.path.join(ROOT, "assets", "logo_clipemilk.png")).convert("RGBA").resize((96, 96), Image.LANCZOS)
    fp = R.font(R.F_BLACK, 44)
    pw = int(d.textlength(topo, font=fp)) + 70
    tot = 96 + 20 + pw
    x0 = (W - tot) // 2; y0 = SAFE_T + 60
    canvas.alpha_composite(logo, (x0, y0))
    px = x0 + 116
    d.rounded_rectangle((px, y0 + 12, px + pw, y0 + 84), 36, fill=(20, 6, 40, 230), outline=R.HOTPINK, width=4)
    d.text((px + pw / 2, y0 + 48), topo, font=fp, fill=R.WHITE, anchor="mm")

    # gancho: linha branca + faixa de destaque inclinada
    linha = cp.get("linha", "").upper()
    dest = cp.get("destaque", "").upper()
    y = 1080
    if linha:
        fl = R.font(R.F_BLACK, 132)
        lines = [linha]
        if d.textlength(linha, font=fl) > MAXW and " " in linha:
            ws = linha.split(); best = None
            for i in range(1, len(ws)):
                a, b = " ".join(ws[:i]), " ".join(ws[i:])
                m = max(d.textlength(a, font=fl), d.textlength(b, font=fl))
                if best is None or m < best[0]: best = (m, [a, b])
            lines = best[1]
        fl = fit_font(R.F_BLACK, max(lines, key=lambda s: d.textlength(s, font=fl)), 132, MAXW, d)
        y -= 140 * (len(lines) - 1)
        for ln in lines:
            glow = Image.new("RGBA", (W, 220), (0, 0, 0, 0))
            ImageDraw.Draw(glow).text((W / 2, 110), ln, font=fl, fill=R.PURPLE + (255,), anchor="mm")
            canvas.alpha_composite(glow.filter(ImageFilter.GaussianBlur(20)), (0, y - 110))
            d.text((W / 2, y), ln, font=fl, fill=R.WHITE, anchor="mm", stroke_width=9, stroke_fill=(12, 2, 24))
            y += 150
    if dest:
        fd = fit_font(R.F_BLACK, dest, 140, MAXW - 80, d)
        tw = int(d.textlength(dest, font=fd)); asc, desc = fd.getmetrics()
        bw, bh = tw + 80, asc + desc + 36
        band = R.gradient_rect(bw, bh, R.PINK, R.PURPLE)
        band.putalpha(R.rounded_mask(bw, bh, 26))
        bd = ImageDraw.Draw(band)
        bd.text((bw / 2, bh / 2 + 4), dest, font=fd, fill=R.WHITE, anchor="mm", stroke_width=3, stroke_fill=(60, 0, 70))
        pad = 40
        lay = Image.new("RGBA", (bw + pad * 2, bh + pad * 2), (0, 0, 0, 0))
        sh = Image.new("RGBA", (bw, bh), R.PINK + (200,)); sh.putalpha(R.rounded_mask(bw, bh, 26))
        lay.alpha_composite(sh, (pad, pad)); lay = lay.filter(ImageFilter.GaussianBlur(22))
        lay.alpha_composite(band, (pad, pad))
        lay = lay.rotate(3, resample=Image.BICUBIC, expand=True)
        canvas.alpha_composite(lay, ((W - lay.width) // 2, y + 40 - lay.height // 2))
        y += lay.height // 2 + 70
    sub = cp.get("sub")
    if sub:
        fs = fit_font(R.F_TITLE, sub, 50, MAXW, d)
        d.text((W / 2, y + 30), sub, font=fs, fill=(235, 220, 255), anchor="mm", stroke_width=5, stroke_fill=(12, 2, 24))
        y += 90
    # chamada "assista até o fim"
    fa = R.font(R.F_BLACK, 40)
    cta = "ASSISTA ATÉ O Nº 1  ▶"
    aw = int(d.textlength(cta, font=fa)) + 64
    ay = max(y + 30, 1500); ay = min(ay, SAFE_B - 100)
    d.rounded_rectangle(((W - aw) / 2, ay, (W + aw) / 2, ay + 76), 38, fill=R.WHITE)
    d.text((W / 2, ay + 38), cta, font=fa, fill=(70, 20, 140), anchor="mm")
    # @ discreto fora da área do grid
    d.text((W / 2, SAFE_B + 70), "@clipemilk", font=R.font(R.F_SEMI, 38), fill=(200, 180, 235), anchor="mm")
    canvas.convert("RGB").save(out, quality=92)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("roteiro"); ap.add_argument("--out")
    a = ap.parse_args()
    spec = json.load(open(a.roteiro))
    out = a.out or os.path.join(ROOT, "out", spec["id"] + "_capa.jpg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    print(make(spec, os.path.dirname(os.path.abspath(a.roteiro)), out))


if __name__ == "__main__":
    main()
