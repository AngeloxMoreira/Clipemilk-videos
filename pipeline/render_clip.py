"""Render a 1080x1920 short from a 1920x1080 source clip.

usage: render_clip.py spec.json
spec = {
  "src": "seg/c1.mp4", "out": "out/c1.mp4",
  "cam": [x, y, w, h] or null,       # facecam rect in source pixels
  "game_cx": 960,                     # horizontal center of game crop
  "credit": "Alanzoka",
  "caps": [[start, end, "TEXTO", "PALAVRA_DESTAQUE" or ""], ...]   # times relative to clip
}
"""
import json, re, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

spec = json.load(open(sys.argv[1]))
W, H = 1080, 1920
work = os.path.splitext(spec["out"])[0]
os.makedirs(os.path.dirname(spec["out"]), exist_ok=True)

CENSOR = {
    "porra": "p*rra", "caralho": "c*ralho", "merda": "m*rda", "puta": "p*ta",
    "foda": "f*da", "fodeu": "f*deu", "fudeu": "f*deu", "foder": "f*der", "fuder": "f*der", "fode": "f*de", "merda": "m*rda", "fdp": "f*p", "cu": "c*",
    "buceta": "b*ceta", "viado": "v*ado", "porr": "p*rr", "krl": "k*l", "pqp": "pq*",
}
def censor(word):
    m = re.match(r"^(\W*)(.*?)(\W*)$", word)
    pre, core, post = m.groups()
    low = core.lower()
    if low in CENSOR:
        rep = CENSOR[low]
        core = rep.upper() if core.isupper() else rep
    return pre + core + post

# ---------- credit badge (PNG, supports color emoji) ----------
def credit_png(name, path):
    txt_font = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf", 34)
    try:
        txt_font.set_variation_by_name("Bold")
    except Exception:
        pass
    emo = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    e_img = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    ImageDraw.Draw(e_img).text((0, 0), "🎥", font=emo, embedded_color=True)
    e_img = e_img.crop(e_img.getbbox()).resize((40, 34), Image.LANCZOS)
    tw = int(ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(name, font=txt_font))
    pad = 14
    img = Image.new("RGBA", (pad + 40 + 10 + tw + pad, 54), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, img.width - 1, img.height - 1], radius=14, fill=(0, 0, 0, 120))
    img.alpha_composite(e_img, (pad, 10))
    d.text((pad + 50, 8), name, font=txt_font, fill=(255, 255, 255, 230))
    img.save(path)

cred = work + "_credit.png"
credit_png(spec["credit"], cred)

# ---------- headline (título fixo no começo, regra de 03/12/2026) ----------
def headline_png(text, path):
    f_path = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
    size = 76
    while size > 40:
        font = ImageFont.truetype(f_path, size)
        tw = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(text, font=font)
        if tw <= 1000:
            break
        size -= 2
    img = Image.new("RGBA", (W, 150), (0, 0, 0, 205))
    d = ImageDraw.Draw(img)
    d.text((W / 2, 75), text, font=font, fill=(255, 229, 0, 255), anchor="mm",
           stroke_width=3, stroke_fill=(0, 0, 0, 255))
    img.save(path)

# ---------- cartão estilo post (aprovado pelo dono em 07/12/2026) ----------
def card_png(text, path):
    fb = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
    fr = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
    fs = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
    import os
    if not os.path.exists(fr): fr = fb
    if not os.path.exists(fs): fs = fb
    av = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "avatar_clipemilk.png")).convert("RGBA").resize((104, 104), Image.LANCZOS)
    f_name = ImageFont.truetype(fb, 40); f_handle = ImageFont.truetype(fr, 34); f_txt = ImageFont.truetype(fs, 50)
    dd = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if dd.textlength(t, font=f_txt) <= 1000: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    lines = lines[:3]
    h = 30 + 104 + 22 + len(lines) * 64 + 34
    h += h % 2
    img = Image.new("RGBA", (W, h), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    img.alpha_composite(av, (40, 30))
    d.text((164, 44), "Clipe Milk", font=f_name, fill=(255, 255, 255, 255))
    d.text((164, 92), "@clipemilk", font=f_handle, fill=(139, 152, 165, 255))
    y = 30 + 104 + 22
    for ln in lines:
        d.text((40, y), ln, font=f_txt, fill=(240, 243, 245, 255)); y += 64
    img.save(path)
    return h

T = 0
cardf = None
if spec.get("card"):
    cardf = work + "_card.png"
    T = card_png(spec["card"], cardf)

head = None if spec.get("card") else spec.get("headline")
headf = None
if head:
    headf = work + "_headline.png"
    headline_png(head, headf)

# ---------- ASS captions ----------
def ts(t):
    t = max(t, 0)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

# Legenda na divisa entre a câmera e o jogo (aprovado pelo dono em 03/12/2026), sem tarja.
# "cap_pos": "jogo" volta ao jeito antigo (usa cap_y, padrão 1380).
_cam = spec.get("cam")
_cam_h = int(round(1080 * _cam[3] / _cam[2] / 2) * 2) if _cam else 0
if _cam and spec.get("cap_pos", "divisa") == "divisa":
    cap_y = _cam_h + T
else:
    cap_y = spec.get("cap_y", 1380)
ass = [
    "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
    "[V4+ Styles]",
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
    "Style: Cap,Montserrat Black,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,1,0,1,9,4,5,40,40,0,1",
    "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
]
YEL = r"{\c&H00E5FF&}"  # BGR -> #FFE500
WHT = r"{\c&HFFFFFF&}"
for st, en, text, key in spec["caps"]:
    words = [censor(w) for w in text.split()]
    keys = set(censor(k).upper() for k in key.split()) if key else set()
    parts = []
    for w in words:
        wu = w.upper()
        core = re.sub(r"[^\w\*]", "", wu)
        if core and core in {re.sub(r"[^\w\*]", "", k) for k in keys}:
            parts.append(YEL + wu + WHT)
        else:
            parts.append(wu)
    line = " ".join(parts)
    anim = rf"{{\an5\pos(540,{cap_y})\fscx118\fscy118\t(0,90,\fscx100\fscy100)}}"
    ass.append(f"Dialogue: 0,{ts(st)},{ts(en)},Cap,,0,0,0,,{anim}{line}")
assf = work + ".ass"
open(assf, "w").write("\n".join(ass) + "\n")

# ---------- ffmpeg ----------
cam = spec.get("cam")
if cam:
    cx, cy, cw, ch = cam
    cam_h = int(round(W * ch / cw / 2) * 2)
else:
    cam_h = 0
HH = H - T
game_h = HH - cam_h
crop_w = int(round(1080 * W / game_h / 2) * 2)
gx = int(min(max(spec.get("game_cx", 960) - crop_w // 2, 0), 1920 - crop_w))
fc = []
# zoom: [[ini, fim, fator], ...] -> punch-in no centro do jogo nesses segundos
zooms = spec.get("zoom", [])
def game_chain(src_label, cw_, cx_, out_w, out_h, label):
    """crop do jogo + versões com zoom sobrepostas nos intervalos."""
    if not zooms:
        fc.append(f"[{src_label}]crop={cw_}:1080:{cx_}:0,scale={out_w}:{out_h}:flags=lanczos[{label}]")
        return
    n = len(zooms) + 1
    fc.append(f"[{src_label}]crop={cw_}:1080:{cx_}:0,scale={out_w}:{out_h}:flags=lanczos,split={n}" +
              "".join(f"[{label}z{i}]" for i in range(n)))
    cur = f"{label}z0"
    for i, (a, b, z) in enumerate(zooms, 1):
        zw = int(out_w / z) // 2 * 2; zh = int(out_h / z) // 2 * 2
        fc.append(f"[{label}z{i}]crop={zw}:{zh}:{(out_w-zw)//2}:{(out_h-zh)//2},scale={out_w}:{out_h}:flags=lanczos[{label}zz{i}]")
        nxt = f"{label}m{i}"
        fc.append(f"[{cur}][{label}zz{i}]overlay=0:0:enable='between(t,{a},{b})'[{nxt}]")
        cur = nxt
    fc.append(f"[{cur}]null[{label}]")

if cam and spec.get("game_w"):
    gw = spec["game_w"]; gh = int(round(1080 * W / gw / 2) * 2)
    gx = int(min(max(spec.get("game_cx", 960) - gw // 2, 0), 1920 - gw))
    rest = HH - cam_h - gh
    fc.append("[0:v]split=3[s1][s2][s3]")
    fc.append(f"[s1]crop={cw}:{ch}:{cx}:{cy},scale={W}:{cam_h}:flags=lanczos[cam]")
    game_chain("s2", gw, gx, W, gh, "game")
    fc.append(f"[s3]crop={crop_w}:1080:{(1920-crop_w)//2}:0,scale={W}:{game_h},crop={W}:{rest}:0:{(game_h-rest)//2},boxblur=25:2,eq=brightness=-0.08[fill]")
    fc.append("[cam][game][fill]vstack=inputs=3[st]")
elif cam:
    fc.append("[0:v]split=2[s1][s2]")
    fc.append(f"[s1]crop={cw}:{ch}:{cx}:{cy},scale={W}:{cam_h}:flags=lanczos[cam]")
    game_chain("s2", crop_w, gx, W, game_h, "game")
    fc.append("[cam][game]vstack=inputs=2[st]")
    # thin separator line
else:
    fc.append(f"[0:v]crop={crop_w}:1080:{gx}:0,scale={W}:{HH}:flags=lanczos[st2]")
if cam:
    fc.append(f"[st]drawbox=x=0:y={cam_h-3}:w={W}:h=6:color=black@0.9:t=fill[st2]")
if cardf:
    fc.append(f"[st2]pad={W}:{H}:0:{T}:black[st3]")
    fc.append(f"[st3][{3 if headf else 2}:v]overlay=0:0[st4]")
    fc.append(f"[st4]fps=30,ass='{assf}'[sub]")
else:
    fc.append(f"[st2]fps=30,ass='{assf}'[sub]")
if headf:
    fc.append(f"[sub][1:v]overlay=x=28:y={T + (cam_h + 24 if cam else 70)}[cr]")
    hy = spec.get("headline_y", cam_h + 90 if cam else 200)
    fc.append(f"[cr][2:v]overlay=x=0:y={hy}:enable='lt(t,{spec.get('headline_until', 3.5)})'[v]")
else:
    fc.append(f"[sub][1:v]overlay=x=28:y={T + (cam_h + 24 if cam else 70)}[v]")
extra = (["-i", headf] if headf else []) + (["-i", cardf] if cardf else [])
cmd = ["ffmpeg", "-loglevel", "error", "-y", "-i", spec["src"], "-i", cred, *extra,
       "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "0:a",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
       "-profile:v", "high", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
       "-movflags", "+faststart", spec["out"]]
subprocess.run(cmd, check=True)
print("rendered", spec["out"], "cam_h", cam_h, "crop_w", crop_w, "gx", gx)
