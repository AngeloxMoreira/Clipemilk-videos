"""Carrossel do Clipe Milk (1080x1350, mesmo visual do vídeo), a partir do MESMO roteiro do vídeo.
uso: python3 carousel.py roteiro.json [--outdir pasta]
Slide 1 = capa (cena de gancho), um slide por item da lista, último = chamada final com a logo.
Texto de cada slide: campo "texto" da cena (se houver) ou a fala ("say") sem o "Primeiro:", "Segundo:"...
Gera slide_01.jpg ... e confere que nenhum texto saiu da área útil."""
import json, os, sys, re, argparse
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import render as R

CW_, CH_ = 1080, 1350
ORD = r"^(e\s+)?(em\s+)?(o\s+)?(n[uú]mero\s+(um|dois|tr[eê]s|quatro|cinco|seis|sete|oito|nove|dez)|primeiro|segundo|terceiro|quarto|quinto|sexto|s[eé]timo|oitavo|nono|d[eé]cimo|último|ultimo)\s*[:,]?\s*"

def body_text(sc):
    if sc.get("texto"): return sc["texto"]
    t = sc.get("say", "").replace("*", "")
    if sc.get("n") is not None:
        t = re.sub(ORD, "", t, flags=re.I).strip()
    return t[:1].upper() + t[1:]

def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        test = (cur + " " + w).strip()
        if d.textlength(test, font=f) <= maxw or not cur: cur = test
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def base(bg_full, bok):
    im = bg_full.crop((0, 230, CW_, 230 + CH_)).copy()
    im.alpha_composite(bok.crop((150, 380, 150 + CW_, 380 + CH_)))
    return im

def header(im, i, n, logo_small):
    im.alpha_composite(logo_small, (44, 40))
    d = ImageDraw.Draw(im)
    d.text((136, 50), "Clipe Milk", font=R.font(R.F_TITLE, 34), fill=R.WHITE)
    d.text((136, 90), "@clipemilk", font=R.font(R.F_SEMI, 26), fill=(190, 170, 225))
    f = R.font(R.F_BLACK, 30)
    txt = f"{i}/{n}"
    d.text((CW_ - 48 - f.getlength(txt), 62), txt, font=f, fill=(210, 190, 240))

def swipe(im):
    d = ImageDraw.Draw(im)
    f = R.font(R.F_BLACK, 32)
    txt = "arrasta  →"
    d.text((CW_ - 48 - f.getlength(txt), CH_ - 62), txt, font=f, fill=R.HOTPINK)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("roteiro"); ap.add_argument("--outdir")
    a = ap.parse_args()
    spec = json.load(open(a.roteiro))
    base_dir = os.path.dirname(os.path.abspath(a.roteiro))
    outdir = a.outdir or os.path.join(ROOT, "out", spec["id"] + "_carrossel")
    os.makedirs(outdir, exist_ok=True)
    for f in os.listdir(outdir):
        if f.startswith("slide_"): os.remove(os.path.join(outdir, f))
    bg_full, bok = R.make_background(spec.get("seed", 1))
    logo = Image.open(os.path.join(ROOT, "assets", "logo_clipemilk.png")).convert("RGBA")
    logo_small = logo.resize((78, 78), Image.LANCZOS)
    scenes = spec["scenes"]
    n = len(scenes)
    problemas = []
    for i, sc in enumerate(scenes, 1):
        img = sc.get("image")
        if img and not os.path.isabs(img): img = os.path.normpath(os.path.join(base_dir, img))
        im = base(bg_full, bok)
        header(im, i, n, logo_small)
        d = ImageDraw.Draw(im)
        if sc.get("type") == "cta":
            tl = R.title_layer(sc.get("title", ""), sc.get("key", ""), "")
            im.alpha_composite(tl, (0, 170))
            ring = R.ring_img(560, 300)
            im.alpha_composite(ring, ((CW_ - 560) // 2, 380))
            lg = logo.resize((470, 470), Image.LANCZOS)
            im.alpha_composite(lg, ((CW_ - 470) // 2, 425))
            f = R.font(R.F_SEMI, 44)
            d.text(((CW_ - f.getlength("@clipemilk")) / 2, 960), "@clipemilk", font=f, fill=R.WHITE)
            fb = R.font(R.F_SEMI, 38)
            frase = sc.get("texto") or "Salva esse post e segue pra mais curiosidades de games"
            y = 1030
            for ln in wrap(d, frase, fb, 900):
                d.text(((CW_ - fb.getlength(ln)) / 2, y), ln, font=fb, fill=(225, 210, 250)); y += 50
            btn = R.follow_button(0)
            im.alpha_composite(btn, ((CW_ - btn.width) // 2, y + 20))
        else:
            tl = R.title_layer(sc.get("title", ""), sc.get("key", ""), sc.get("tag", ""))
            im.alpha_composite(tl, (0, 150))
            ty = 150 + tl.height
            card = R.Card(img, sc.get("art_icon"), sc.get("art_label"), sc.get("pin")).render(0.3)
            s = 0.86
            card = card.resize((int(card.width * s), int(card.height * s)), Image.LANCZOS)
            cy = max(ty - 40, 360)
            im.alpha_composite(card, ((CW_ - card.width) // 2, cy))
            card_bottom = cy + card.height - int(R.Card.PAD * s)
            if sc.get("n"):
                pl = R.plaque(f"Nº {sc['n']}")
                px = (CW_ // 2 - 230 if sc.get("stat") else CW_ // 2) - pl.width // 2
                im.alpha_composite(pl, (px, card_bottom - 34))
            if sc.get("stat"):
                st = R.stat_badge(sc["stat"], sc.get("stat_sub", ""))
                im.alpha_composite(st, (CW_ - 20 - st.width, card_bottom - 40 - st.height // 2))
            if sc.get("icon"):
                ic = R.emoji_img(sc["icon"], 130).rotate(-8, resample=Image.BICUBIC, expand=True)
                im.alpha_composite(ic, (70, cy + 10))
            fb = R.font(R.F_SEMI, 42)
            y = card_bottom + (100 if sc.get("stat") else 70)
            for ln in wrap(d, body_text(sc), fb, 940):
                d.text(((CW_ - fb.getlength(ln)) / 2, y), ln, font=fb, fill=(235, 225, 252), stroke_width=2, stroke_fill=(12, 2, 24))
                y += 56
            if y > CH_ - 80: problemas.append(f"slide {i}: texto passou do limite (corte o texto da cena)")
            if i < n: swipe(im)
        im.convert("RGB").save(os.path.join(outdir, f"slide_{i:02d}.jpg"), quality=93)
    print("ok", outdir, n, "slides")
    for p in problemas: print("ATENÇÃO:", p)

if __name__ == "__main__":
    main()
