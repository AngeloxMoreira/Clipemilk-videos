"""Cortes verticais no visual Morerixz.
Uso: morerixz_clips.py <src.mp4> <clips.json> <outdir> [--still]
clips.json: [{"name":..., "start":s, "end":s, "title":"LINHA 1\\nLINHA 2", "tag":"CORTES DA LIVE", "cam":[x,y,w,h] (opcional: câmera ampliada),
             "words":[[início,fim,"palavra"],...] (opcional: legenda palavra por palavra, tempos relativos ao corte;
             palavrões levam PIIII no áudio e aparecem como "P****" na legenda, ver censura.py)}]
--still: gera só um quadro de prévia (jpg) de cada clipe."""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from censura import censurar, filtro_bipe

BRAND = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
TITLE_FONT = f"{BRAND}/Bungee-Regular.ttf"
SUB_FONT = f"{BRAND}/ChakraPetch-Bold.ttf"
W, H = 1080, 1920
VID_H = 608
VID_Y = 600
YELLOW, PINK, CYAN, INK = (255, 206, 50), (255, 45, 135), (62, 232, 255), (12, 10, 23)
HANDLE = "@morerixzz"
LIVE_SCHEDULE = "LIVE SEG · QUA · SEX · 20H"
SUBLINE = "TWITCH · KICK · YOUTUBE"


def spaced(draw, xy_center, text, font, fill, spacing):
    widths = [draw.textlength(c, font=font) for c in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = xy_center[0] - total / 2
    for c, w in zip(text, widths):
        draw.text((x, xy_center[1]), c, font=font, fill=fill)
        x += w + spacing


def shadow_text(draw, xy, text, font, off=6, anchor="la"):
    draw.text((xy[0] + off, xy[1] + off), text, font=font, fill=PINK, anchor=anchor)
    draw.text(xy, text, font=font, fill="white", anchor=anchor)


def make_overlay(title, tag, path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # tinta roxa por cima do fundo desfocado (fora da área do vídeo)
    grad = Image.new("RGBA", (W, H))
    gd = ImageDraw.Draw(grad)
    top, bot = (51, 12, 83), INK
    for y in range(H):
        t = y / H
        c = tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3))
        gd.line([(0, y), (W, y)], fill=c + (150,))
    gd.rectangle([0, VID_Y, W, VID_Y + VID_H], fill=(0, 0, 0, 0))
    img = Image.alpha_composite(img, grad)
    d = ImageDraw.Draw(img)

    # painel inclinado do título (igual ao do banner)
    panel = [(85, 185), (1035, 185), (995, 545), (45, 545)]
    d.polygon(panel, fill=INK + (240,))
    d.line(panel + [panel[0]], fill=YELLOW, width=9, joint="curve")
    spaced(d, (W / 2, 217), tag, ImageFont.truetype(SUB_FONT, 34), YELLOW, 7)

    lines = title.split("\n")
    size = 84
    while size > 40:
        f = ImageFont.truetype(TITLE_FONT, size)
        if max(d.textlength(l, font=f) for l in lines) <= 840:
            break
        size -= 2
    f = ImageFont.truetype(TITLE_FONT, size)
    lh = int(size * 1.12)
    block = lh * len(lines)
    y0 = 290 + (230 - block) // 2
    for i, l in enumerate(lines):
        shadow_text(d, (W / 2, y0 + i * lh), l, f, off=max(4, size // 14), anchor="ma")

    # faixas amarelas acima e abaixo do vídeo
    d.rectangle([0, VID_Y - 8, W, VID_Y - 1], fill=YELLOW)
    d.rectangle([0, VID_Y + VID_H, W, VID_Y + VID_H + 7], fill=YELLOW)

    # avatar + @
    av = Image.open(f"{BRAND}/avatar.jpg").convert("RGB")
    s = min(av.size)
    av = av.crop(((av.width - s) // 2, int(av.height * 0.12), (av.width - s) // 2 + s, int(av.height * 0.12) + s))
    av = av.resize((150, 150), Image.LANCZOS)
    mask = Image.new("L", (600, 600), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 599, 599], fill=255)
    mask = mask.resize((150, 150), Image.LANCZOS)
    ax, ay = 120, 1288
    d.ellipse([ax - 8, ay - 8, ax + 158, ay + 158], fill=YELLOW)
    img.paste(av, (ax, ay), mask)
    shadow_text(d, (ax + 190, ay - 4), "MORERIXZ", ImageFont.truetype(TITLE_FONT, 60), off=5)
    # programação da live (edite LIVE_SCHEDULE quando mudar)
    cy = ay + 290
    d.ellipse([ax + 194, cy - 10, ax + 214, cy + 10], fill=(255, 40, 40))
    d.ellipse([ax + 189, cy - 15, ax + 219, cy + 15], outline=(255, 40, 40, 140), width=3)
    d.text((ax + 230, cy), LIVE_SCHEDULE, font=ImageFont.truetype(SUB_FONT, 34), fill=YELLOW, anchor="lm")
    img.save(path)


# ---- layout com câmera ampliada ("cam": [x, y, w, h] na fonte 1920x1080) ----
C_GAME_Y, C_GAME_H = 440, 608
C_CAM_Y = 1070
C_CAM_H = 610
C_ANIM_X, C_ANIM_Y = 215, 1785


def make_overlay_cam(title, tag, path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grad = Image.new("RGBA", (W, H))
    gd = ImageDraw.Draw(grad)
    top, bot = (51, 12, 83), INK
    for y in range(H):
        t = y / H
        c = tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3))
        gd.line([(0, y), (W, y)], fill=c + (150,))
    gd.rectangle([0, C_GAME_Y, W, C_GAME_Y + C_GAME_H], fill=(0, 0, 0, 0))
    gd.rectangle([0, C_CAM_Y, W, C_CAM_Y + C_CAM_H], fill=(0, 0, 0, 0))
    img = Image.alpha_composite(img, grad)
    d = ImageDraw.Draw(img)
    # programação da live no topo
    fs = ImageFont.truetype(SUB_FONT, 30)
    tw = d.textlength(LIVE_SCHEDULE, font=fs)
    x0 = (W - tw - 34) / 2
    d.ellipse([x0, 52 - 9, x0 + 18, 52 + 9], fill=(255, 40, 40))
    d.text((x0 + 34, 52), LIVE_SCHEDULE, font=fs, fill=YELLOW, anchor="lm")
    # painel do título
    panel = [(85, 95), (1035, 95), (1000, 410), (50, 410)]
    d.polygon(panel, fill=INK + (240,))
    d.line(panel + [panel[0]], fill=YELLOW, width=9, joint="curve")
    spaced(d, (W / 2, 125), tag, ImageFont.truetype(SUB_FONT, 32), YELLOW, 7)
    lines = title.split("\n")
    size = 82
    while size > 40:
        f = ImageFont.truetype(TITLE_FONT, size)
        if max(d.textlength(l, font=f) for l in lines) <= 860:
            break
        size -= 2
    f = ImageFont.truetype(TITLE_FONT, size)
    lh = int(size * 1.12)
    y0 = 180 + (215 - lh * len(lines)) // 2
    for i, l in enumerate(lines):
        shadow_text(d, (W / 2, y0 + i * lh), l, f, off=max(4, size // 14), anchor="ma")
    # faixas amarelas do jogo e da câmera
    for y in (C_GAME_Y - 8, C_GAME_Y + C_GAME_H, C_CAM_Y - 8, C_CAM_Y + C_CAM_H):
        d.rectangle([0, y, W, y + 7], fill=YELLOW)
    # rodapé: avatar + nome (a etiqueta das redes entra animada ao lado)
    av = Image.open(f"{BRAND}/avatar.jpg").convert("RGB")
    s = min(av.size)
    av = av.crop(((av.width - s) // 2, int(av.height * 0.12), (av.width - s) // 2 + s, int(av.height * 0.12) + s))
    av = av.resize((130, 130), Image.LANCZOS)
    mask = Image.new("L", (520, 520), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 519, 519], fill=255)
    mask = mask.resize((130, 130), Image.LANCZOS)
    ax, ay = 55, 1725
    d.ellipse([ax - 7, ay - 7, ax + 137, ay + 137], fill=YELLOW)
    img.paste(av, (ax, ay), mask)
    shadow_text(d, (C_ANIM_X, 1712), "MORERIXZ", ImageFont.truetype(TITLE_FONT, 52), off=5)
    img.save(path)


NETWORKS = [  # (nome, cor da etiqueta, cor do texto, @)
    ("INSTAGRAM", (225, 48, 108), "white", "@morerixzz"),
    ("TIKTOK", (16, 16, 20), "white", "@clipemilk"),
    ("TWITCH", (145, 70, 255), "white", "/morerixz"),
    ("KICK", (83, 252, 24), (12, 10, 23), "/morerixz"),
    ("YOUTUBE", (255, 0, 0), "white", "@Morerixzz"),
]
ANIM_X, ANIM_Y, ANIM_W, ANIM_H = 300, 1398, 760, 120
FPS, PER = 30, 2.0


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def make_anim(outdir):
    adir = os.path.join(outdir, ".anim")
    if os.path.isdir(adir) and len(os.listdir(adir)) == int(FPS * PER) * len(NETWORKS):
        return adir
    os.makedirs(adir, exist_ok=True)
    fname = ImageFont.truetype(SUB_FONT, 34)
    fh = ImageFont.truetype(TITLE_FONT, 44)
    n = int(FPS * PER)
    for k, (name, bg, fg, handle) in enumerate(NETWORKS):
        # etiqueta + @ desenhados uma vez
        card = Image.new("RGBA", (ANIM_W, 84), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        pw = int(cd.textlength(name, font=fname)) + 44
        cd.rounded_rectangle([0, 6, pw, 78], radius=36, fill=bg + (255,), outline=YELLOW if name == "TIKTOK" else None, width=3)
        if name == "TIKTOK":
            cd.text((22 - 2, 42 - 2), name, font=fname, fill=CYAN, anchor="lm")
            cd.text((22 + 2, 42 + 2), name, font=fname, fill=PINK, anchor="lm")
        cd.text((22, 42), name, font=fname, fill=fg, anchor="lm")
        cd.text((pw + 22 + 4, 44 + 4), handle, font=fh, fill=PINK, anchor="lm")
        cd.text((pw + 22, 44), handle, font=fh, fill="white", anchor="lm")
        for i in range(n):
            t = i / FPS
            fr = Image.new("RGBA", (ANIM_W, ANIM_H), (0, 0, 0, 0))
            a_in, a_out = ease(t / 0.35), ease((t - (PER - 0.3)) / 0.3)
            alpha = a_in * (1 - a_out)
            dx = int((1 - a_in) * 90 - a_out * 70)
            c = card.copy()
            c.putalpha(c.getchannel("A").point(lambda v: int(v * alpha)))
            fr.alpha_composite(c, (max(0, dx), 0))
            fd = ImageDraw.Draw(fr)
            for j in range(len(NETWORKS)):  # bolinhas de progresso
                cx = 12 + j * 30
                fd.ellipse([cx - 7, 104 - 7, cx + 7, 104 + 7], fill=YELLOW if j == k else (255, 255, 255, 90))
            fr.save(os.path.join(adir, f"{k * n + i:04d}.png"), compress_level=1)
    return adir


def ass_time(t):
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def estilo_palavra(w, atual):
    """Palavra falada em amarelo e maior; palavrão censurado ("P****") em rosa."""
    if "*" in w:
        return r"{\c&H872DFF&" + (r"\fscx112\fscy112}" if atual else "}") + w + r"{\r}"
    return (r"{\c&H32CEFF&\fscx112\fscy112}" + w + r"{\r}") if atual else w


def make_captions(words, path, center_y):
    """Legenda palavra por palavra (ASS): grupos de até 3 palavras, a palavra falada em amarelo e maior.
    words: [[início, fim, "palavra"], ...] em segundos relativos ao começo do corte."""
    meas = ImageFont.truetype(TITLE_FONT, 100)
    clean = []
    for s, e, w in words:
        raw = w.strip()
        w = raw.strip(",.;:…").replace("...", "").upper()
        if w:
            clean.append((s, e, w, raw[-1:] in ",.;:…!?"))
    groups, cur = [], []
    for s, e, w, pausa in clean:
        if cur and (len(cur) == 3 or s - cur[-1][1] > 0.6 or cur[-1][3]
                    or meas.getlength(" ".join(x[2] for x in cur + [(s, e, w)])) > 1250):
            groups.append(cur)
            cur = []
        cur.append((s, e, w, pausa))
    if cur:
        groups.append(cur)
    ev = []
    for gi, g in enumerate(groups):
        nxt = groups[gi + 1][0][0] if gi + 1 < len(groups) else 1e9
        g_end = min(g[-1][1] + 0.35, nxt)
        for wi, (s, e, w, _) in enumerate(g):
            end = g[wi + 1][0] if wi + 1 < len(g) else g_end
            txt = " ".join(estilo_palavra(x[2], k == wi) for k, x in enumerate(g))
            ev.append(f"Dialogue: 0,{ass_time(s)},{ass_time(end)},Cap,,0,0,0,,{txt}")
    margin = H - center_y - 40  # center_y ~ meio da linha
    hdr = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n"
        "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Cap,Bungee,160,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,9,5,2,30,30,{margin},1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    with open(path, "w", encoding="utf-8") as f:
        f.write(hdr + "\n".join(ev) + "\n")


def ff_path(p):
    """Caminho seguro dentro de um filtro do ffmpeg (Windows incluso)."""
    p = os.path.relpath(p).replace("\\", "/")
    return "'" + p.replace(":", "\\:").replace("'", "\\'") + "'"


def main():
    src, spec, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
    still = "--still" in sys.argv
    os.makedirs(outdir, exist_ok=True)
    for c in json.load(open(spec, encoding="utf-8")):
        ov = os.path.join(outdir, f".{c['name']}_overlay.png")
        adir = make_anim(outdir)
        anim = ["-stream_loop", "-1", "-framerate", str(FPS), "-i", os.path.join(adir, "%04d.png")]
        dur = c["end"] - c["start"]
        if c.get("cam"):
            cx, cy, cw, ch = c["cam"]
            make_overlay_cam(c["title"], c.get("tag", "CORTES DA LIVE"), ov)
            fc = (
                f"[0:v]split=3[a][b][k];"
                f"[a]scale=-2:{H},crop={W}:{H},boxblur=30:2,eq=brightness=-0.1[bg];"
                f"[b]scale={W}:{C_GAME_H}[fg];"
                f"[k]crop={cw}:{ch}:{cx}:{cy},scale={W}:{C_CAM_H}:flags=lanczos[cam];"
                f"[bg][fg]overlay=0:{C_GAME_Y}[b1];[b1][cam]overlay=0:{C_CAM_Y}[base];"
                f"[base][1:v]overlay=0:0:shortest=1[o1];[o1][2:v]overlay={C_ANIM_X}:{C_ANIM_Y}:shortest=1,format=yuv420p"
            )
        else:
            make_overlay(c["title"], c.get("tag", "CORTES DA LIVE"), ov)
            fc = (
                f"[0:v]split[a][b];"
                f"[a]scale=-2:{H},crop={W}:{H},boxblur=30:2,eq=brightness=-0.1[bg];"
                f"[b]scale={W}:{VID_H}[fg];"
                f"[bg][fg]overlay=0:{VID_Y}[base];[base][1:v]overlay=0:0:shortest=1[o1];[o1][2:v]overlay={ANIM_X}:{ANIM_Y}:shortest=1,format=yuv420p"
            )
        words, bipes = censurar(c.get("words", []))
        if words:
            ass = os.path.join(outdir, f".{c['name']}.ass")
            ts = dur * c.get("still_at", 0.4) if still else 0
            make_captions([[s - ts, e - ts, w] for s, e, w in words], ass,
                          C_CAM_Y + C_CAM_H - 110 if c.get("cam") else VID_Y + VID_H - 90)
            fc = fc.replace(",format=yuv420p", f",subtitles={ff_path(ass)}:fontsdir={ff_path(BRAND)},format=yuv420p")
        if still:
            t = c["start"] + dur * c.get("still_at", 0.4)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-loop", "1", "-i", ov, *anim,
                            "-filter_complex", fc, "-frames:v", "1", "-q:v", "3",
                            os.path.join(outdir, c["name"] + "_previa.jpg")], check=True)
            print("still", c["name"])
            continue
        fb, alab = filtro_bipe(bipes, dur)
        fc += f",fade=t=in:st=0:d=0.3[v];{fb}[{alab}]afade=t=in:st=0:d=0.2,afade=t=out:st={dur-0.4:.2f}:d=0.4[aout]"
        fc = fc.replace(",format=yuv420p,fade", ",format=yuv420p,fade")
        out = os.path.join(outdir, c["name"] + ".mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(c["start"]), "-to", str(c["end"]), "-i", src,
                        "-loop", "1", "-framerate", "30", "-t", f"{dur:.2f}", "-i", ov, *anim, "-filter_complex", fc, "-map", "[v]", "-map", "[aout]",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", "30",
                        "-profile:v", "high", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
                        "-movflags", "+faststart", out], check=True)
        print("ok", out)


if __name__ == "__main__":
    main()
