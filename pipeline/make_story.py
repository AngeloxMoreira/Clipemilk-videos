"""Reels/vídeo 100% próprio do Clipe Milk: arte animada com texto (sem imagem de live).
uso: python3 make_story.py spec.json
spec: {"out": "...mp4", "streamer": "Paulinho o Loko", "fonte": "kick.com/paulinholokobr",
       "audio": "narracao.m4a" (opcional), "scenes": [
         {"dur": 3.0, "kicker": "LIVE DO PAULINHO", "big": "ASSALTO NA *MANSÃO*", "emoji": "🏠",
          "sub": "frase menor opcional", "anim": "pop|slide|shake"} ...]}
Palavras entre *asteriscos* ficam amarelas. Se "audio" existir, o vídeo dura o tempo do áudio
(a última cena estica) e as cenas podem ter "start" (s) para casar com a fala."""
import json, sys, os, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
F_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
F_EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
PINK, YELLOW, WHITE, PURPLE = (255, 64, 160), (255, 214, 0), (255, 255, 255), (120, 40, 200)

spec = json.load(open(sys.argv[1]))
scenes = spec["scenes"]
audio = spec.get("audio")
if audio:
    adur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", audio],
                                capture_output=True, text=True).stdout)
    total = adur + 0.6
else:
    total = sum(s["dur"] for s in scenes)
t = 0
for s in scenes:
    if "start" not in s: s["start"] = t
    t = s["start"] + s.get("dur", 2.5)
for i, s in enumerate(scenes):
    s["end"] = scenes[i + 1]["start"] if i + 1 < len(scenes) else total

def font(p, n): return ImageFont.truetype(p, n)

# ---------- fundo ----------
def background():
    bg = Image.new("RGB", (W, H), (8, 4, 18))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(18 + 30 * (1 - k)), int(6 + 4 * k), int(38 + 20 * (1 - k))))
    return bg
BG = background()
def glow(r, color):
    pad = r
    g = Image.new("RGBA", (r * 2 + pad * 2, r * 2 + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((pad, pad, pad + r * 2, pad + r * 2), fill=color + (85,))
    return g.filter(ImageFilter.GaussianBlur(r // 2))
G1, G2 = glow(360, PINK), glow(300, PURPLE)

# ---------- marca e rodapé (fixos) ----------
def header():
    im = Image.new("RGBA", (W, 170), (0, 0, 0, 0))
    av_path = os.path.join(HERE, "assets", "avatar_clipemilk.png")
    if os.path.exists(av_path):
        av = Image.open(av_path).convert("RGBA").resize((96, 96), Image.LANCZOS)
        im.alpha_composite(av, (48, 50))
    d = ImageDraw.Draw(im)
    d.text((164, 58), "Clipe Milk", font=font(F_BOLD, 40), fill=WHITE)
    d.text((164, 104), "@clipemilk", font=font(F_SEMI, 32), fill=(170, 160, 200))
    return im
HEADER = header()
def footer():
    im = Image.new("RGBA", (W, 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    txt = f"Baseado na live de {spec['streamer']} · {spec['fonte']}"
    f = font(F_SEMI, 30)
    tw = d.textlength(txt, font=f)
    d.text(((W - tw) / 2, 40), txt, font=f, fill=(190, 180, 215))
    return im
FOOTER = footer()

# ---------- cena (camada de texto pré-renderizada) ----------
def rich_lines(text, f, maxw):
    words, lines, cur = text.split(), [], []
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    for w in words:
        test = " ".join(x.strip("*") for x in cur + [w])
        if d.textlength(test, font=f) <= maxw or not cur: cur.append(w)
        else: lines.append(cur); cur = [w]
    if cur: lines.append(cur)
    return lines

def scene_layer(s):
    im = Image.new("RGBA", (W, 1100), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = 40
    if s.get("emoji"):
        ef = font(F_EMOJI, 109)
        e = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(e).text((10, 10), s["emoji"], font=ef, embedded_color=True)
        e = e.resize((300, 300), Image.LANCZOS)
        im.alpha_composite(e, ((W - 300) // 2, y)); y += 320
    if s.get("kicker"):
        kf = font(F_BOLD, 40); kt = s["kicker"].upper()
        tw = d.textlength(kt, font=kf)
        d.rounded_rectangle(((W - tw) / 2 - 28, y, (W + tw) / 2 + 28, y + 70), 35, fill=PINK)
        d.text(((W - tw) / 2, y + 12), kt, font=kf, fill=WHITE); y += 110
    big = s.get("big", "")
    size = 110 if len(big) <= 22 else 92 if len(big) <= 40 else 78
    bf = font(F_BLACK, size)
    hl = [False]
    for line in rich_lines(big, bf, 960):
        plain = " ".join(w.strip("*") for w in line)
        x = (W - d.textlength(plain, font=bf)) / 2
        for w in line:
            if w.startswith("*"): hl[0] = True
            col = YELLOW if hl[0] else WHITE
            if w.endswith("*"): hl[0] = False
            ww = w.strip("*") + " "
            d.text((x, y), ww, font=bf, fill=col, stroke_width=6, stroke_fill=(10, 0, 25))
            x += d.textlength(ww, font=bf)
        y += int(size * 1.12)
    if s.get("sub"):
        sf = font(F_SEMI, 46)
        for line in rich_lines(s["sub"], sf, 900):
            plain = " ".join(w.strip("*") for w in line)
            d.text(((W - d.textlength(plain, font=sf)) / 2, y + 20), plain, font=sf, fill=(225, 215, 245))
            y += 60
    return im.crop((0, 0, W, min(1100, y + 60)))

for s in scenes: s["_img"] = scene_layer(s)

def ease(x): return 1 - (1 - min(max(x, 0), 1)) ** 3

frames_dir = "/tmp/story_frames"; os.makedirs(frames_dir, exist_ok=True)
for f in os.listdir(frames_dir): os.remove(os.path.join(frames_dir, f))
N = int(total * FPS)
for n in range(N):
    tt = n / FPS
    fr = BG.copy().convert("RGBA")
    fr.alpha_composite(G1, (int(-560 + 120 * math.sin(tt * 0.6)), int(-60 + 80 * math.cos(tt * 0.5))))
    fr.alpha_composite(G2, (int(260 + 100 * math.cos(tt * 0.7)), int(850 + 90 * math.sin(tt * 0.4))))
    fr.alpha_composite(HEADER, (0, 0))
    s = next((x for x in scenes if x["start"] <= tt < x["end"]), scenes[-1])
    local = tt - s["start"]; k = ease(local / 0.35)
    img = s["_img"]; anim = s.get("anim", "pop")
    if anim == "pop": sc = 0.82 + 0.18 * k; dx = dy = 0
    elif anim == "slide": sc = 1; dx = 0; dy = int(120 * (1 - k))
    else:  # shake
        sc = 0.9 + 0.1 * k; amp = 18 * max(0, 1 - local / 0.6)
        dx = int(amp * math.sin(local * 60)); dy = int(amp * math.cos(local * 47))
    im2 = img.resize((int(img.width * sc), int(img.height * sc)), Image.BILINEAR) if sc != 1 else img
    if k < 1: im2 = Image.blend(Image.new("RGBA", im2.size, (0, 0, 0, 0)), im2, k)
    x = (W - im2.width) // 2 + dx; y = (H - im2.height) // 2 - 40 + dy
    fr.alpha_composite(im2, (x, y))
    fr.alpha_composite(FOOTER, (0, H - 190))
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((60, H - 70, 60 + int((W - 120) * tt / total), H - 58), 6, fill=PINK)
    fr.convert("RGB").save(f"{frames_dir}/{n:05d}.jpg", quality=90)

cmd = ["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", f"{frames_dir}/%05d.jpg"]
if audio: cmd += ["-i", audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-shortest"]
else: cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-shortest"]
cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", spec["out"]]
subprocess.run(cmd, check=True)
print("ok", spec["out"], round(total, 1), "s")
