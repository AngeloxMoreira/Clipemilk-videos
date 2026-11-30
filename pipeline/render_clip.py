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

# ---------- ASS captions ----------
def ts(t):
    t = max(t, 0)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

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
game_h = H - cam_h
crop_w = int(round(1080 * W / game_h / 2) * 2)
gx = int(min(max(spec.get("game_cx", 960) - crop_w // 2, 0), 1920 - crop_w))
fc = []
if cam and spec.get("game_w"):
    gw = spec["game_w"]; gh = int(round(1080 * W / gw / 2) * 2)
    gx = int(min(max(spec.get("game_cx", 960) - gw // 2, 0), 1920 - gw))
    rest = H - cam_h - gh
    fc.append("[0:v]split=3[s1][s2][s3]")
    fc.append(f"[s1]crop={cw}:{ch}:{cx}:{cy},scale={W}:{cam_h}:flags=lanczos[cam]")
    fc.append(f"[s2]crop={gw}:1080:{gx}:0,scale={W}:{gh}:flags=lanczos[game]")
    fc.append(f"[s3]crop={crop_w}:1080:{(1920-crop_w)//2}:0,scale={W}:{game_h},crop={W}:{rest}:0:{(game_h-rest)//2},boxblur=25:2,eq=brightness=-0.08[fill]")
    fc.append("[cam][game][fill]vstack=inputs=3[st]")
elif cam:
    fc.append("[0:v]split=2[s1][s2]")
    fc.append(f"[s1]crop={cw}:{ch}:{cx}:{cy},scale={W}:{cam_h}:flags=lanczos[cam]")
    fc.append(f"[s2]crop={crop_w}:1080:{gx}:0,scale={W}:{game_h}:flags=lanczos[game]")
    fc.append("[cam][game]vstack=inputs=2[st]")
    # thin separator line
else:
    fc.append(f"[0:v]crop={crop_w}:1080:{gx}:0,scale={W}:{H}:flags=lanczos[st2]")
if cam:
    fc.append(f"[st]drawbox=x=0:y={cam_h-3}:w={W}:h=6:color=black@0.9:t=fill[st2]")
fc.append(f"[st2]fps=30,ass='{assf}'[sub]")
fc.append(f"[sub][1:v]overlay=x=28:y={cam_h + 24 if cam else 70}[v]")
cmd = ["ffmpeg", "-loglevel", "error", "-y", "-i", spec["src"], "-i", cred,
       "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "0:a",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
       "-profile:v", "high", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
       "-movflags", "+faststart", spec["out"]]
subprocess.run(cmd, check=True)
print("rendered", spec["out"], "cam_h", cam_h, "crop_w", crop_w, "gx", gx)
