"""Vídeo longo (YouTube, horizontal) com os melhores momentos de uma partida da live.
Uso: morerixz_longo.py <live.mp4> <roteiro.json> <palavras.json> <saida> [--still] [--capa T1,T2,...]
roteiro.json: {"title": "LINHA 1\\nLINHA 2",
               "resolucao": 1440,                       saída em 2560x1440 (o YouTube comprime melhor); padrão 1080
               "kbps": 5600,                            taxa fixa em duas passadas, para caber num limite de tamanho
                                                         (Metricool aceita até 500 MB no YouTube); sem ela, CRF
               "cam": [x,y,w,h],                       recorte da facecam na gravação (padrão: cena de LoL)
               "hook": {"start":s, "end":s} ou [{...}, ...], abertura (o melhor momento, antes de voltar pro começo)
               "zoom": [[s,e], ...],                    momentos de reação: a câmera cresce (tempo da live)
               "legenda": [[s,e], ...],                 cenas de emoção (gritos, reações, frases fortes): só nelas
                                                         aparece a legenda; sem esta chave, legenda no vídeo todo
               "segments": [{"start":s, "end":s, "cap":"nome do capítulo" (sem cap: continua o capítulo anterior),
                             "banner":"TEXTO" (opcional, faixa nos primeiros 3 s),
                             "end_card": true (opcional, tela final nos últimos 6 s),
                             "congelar": t (opcional, jogo parado no quadro t da live, ex. a tela de VITÓRIA
                                         depois que o jogo fecha; áudio e câmera ampliada seguem ao vivo)}]}
palavras.json: [[início, fim, "palavra"], ...] em tempo da live (legenda palavra por palavra;
               palavrões levam PIIII no áudio e aparecem como "P****" na legenda, ver censura.py).
--still: só um quadro de prévia de cada trecho.  --capa: só as capas (1280x720) nos tempos dados.
--max N: renderiza no máximo N trechos novos e para (rode de novo para continuar; trechos prontos são
         reaproveitados, e o vídeo final é montado quando todos existem).  --refazer: renderiza tudo de novo.
Saída: video_longo.mp4 e capitulos.txt (para a descrição do YouTube)."""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
from censura import censurar, filtro_bipe

BRAND = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
TITLE_FONT = f"{BRAND}/Bungee-Regular.ttf"
SUB_FONT = f"{BRAND}/ChakraPetch-Bold.ttf"
W, H, FPS = 1920, 1080, 60
YELLOW, PINK, INK = (255, 206, 50), (255, 45, 135), (12, 10, 23)
HANDLE = "@Morerixzz"
CAM = [40, 830, 443, 250]
ZW, ZH = 886, 500          # câmera ampliada (2x), canto inferior esquerdo
ZX, ZY = 18, H - ZH - 18
CAP_SIZE = 175             # legenda de impacto; o libass desenha a Bungee a ~41% do tamanho nominal


def ffp(p):
    p = os.path.relpath(p).replace("\\", "/")
    return "'" + p.replace(":", "\\:").replace("'", "\\'") + "'"


def shadow_text(d, xy, text, font, off=5, anchor="mm", fill="white"):
    d.text((xy[0] + off, xy[1] + off), text, font=font, fill=PINK, anchor=anchor)
    d.text(xy, text, font=font, fill=fill, anchor=anchor)


def panel_png(lines, tag, path, width=1100):
    """Faixa inclinada (igual ao banner do canal) no alto da tela, centralizada."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    size = 76
    while size > 36:
        f = ImageFont.truetype(TITLE_FONT, size)
        if max(d.textlength(l, font=f) for l in lines) <= width - 120:
            break
        size -= 2
    lh = int(size * 1.15)
    ph = 70 + lh * len(lines) + (50 if tag else 0)
    x0, x1, y0 = (W - width) // 2, (W + width) // 2, 40
    poly = [(x0 + 30, y0), (x1, y0), (x1 - 30, y0 + ph), (x0, y0 + ph)]
    d.polygon(poly, fill=INK + (235,))
    d.line(poly + [poly[0]], fill=YELLOW, width=8, joint="curve")
    y = y0 + 40
    if tag:
        d.text((W // 2, y + 8), tag, font=ImageFont.truetype(SUB_FONT, 32), fill=YELLOW, anchor="mm")
        y += 50
    for i, l in enumerate(lines):
        shadow_text(d, (W // 2, y + lh // 2 + i * lh), l, f)
    img.save(path)


def end_card_png(path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=(12, 10, 23, 150))
    av = Image.open(f"{BRAND}/avatar.jpg").convert("RGB").resize((300, 300))
    m = Image.new("L", (300, 300), 0)
    ImageDraw.Draw(m).ellipse([0, 0, 299, 299], fill=255)
    d.ellipse([W // 2 - 162, 250 - 12, W // 2 + 162, 250 + 312], fill=YELLOW)
    img.paste(av, (W // 2 - 150, 250), m)
    shadow_text(d, (W // 2, 660), "SE INSCREVE!", ImageFont.truetype(TITLE_FONT, 110), off=7)
    d.text((W // 2, 770), f"{HANDLE}  ·  LIVE SEG · QUA · SEX · 20H", font=ImageFont.truetype(SUB_FONT, 48),
           fill=YELLOW, anchor="mm")
    img.save(path)


def ass_time(t):
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def estilo_palavra(w, atual):
    """Palavra falada em amarelo e maior; palavrão censurado ("P****") em rosa."""
    if "*" in w:
        return r"{\c&H872DFF&" + (r"\fscx112\fscy112}" if atual else "}") + w + r"{\r}"
    return (r"{\c&H32CEFF&\fscx112\fscy112}" + w + r"{\r}") if atual else w


def make_captions(words, zooms, path):
    """words/zooms em tempo do trecho. Grupos de até 3 palavras, palavra falada em amarelo.
    Com a câmera ampliada na esquerda, a legenda vai para a direita."""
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
                    or meas.getlength(" ".join(x[2] for x in cur + [(s, e, w)])) > 1150):
            groups.append(cur)
            cur = []
        cur.append((s, e, w, pausa))
    if cur:
        groups.append(cur)
    ev = []
    for gi, g in enumerate(groups):
        nxt = groups[gi + 1][0][0] if gi + 1 < len(groups) else 1e9
        g_end = min(g[-1][1] + 0.35, nxt)
        side = any(a - 0.3 <= g[0][0] <= b for a, b in zooms)
        pos = r"{\an2\pos(1400,925)}" if side else ""
        for wi, (s, e, w, _) in enumerate(g):
            end = g[wi + 1][0] if wi + 1 < len(g) else g_end
            txt = " ".join(estilo_palavra(x[2], k == wi) for k, x in enumerate(g))
            pop = r"{\fscx75\fscy75\t(0,110,\fscx100\fscy100)}" if wi == 0 else ""
            ev.append(f"Dialogue: 0,{ass_time(s)},{ass_time(end)},Cap,,0,0,0,,{pos}{pop}{txt}")
    hdr = (
        f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 0\n\n"
        "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Cap,Bungee,{CAP_SIZE},&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,8,4,2,40,40,155,1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    with open(path, "w", encoding="utf-8") as f:
        f.write(hdr + "\n".join(ev) + "\n")


def make_thumb(src, t, cam, title, path):
    """Capa 1280x720: jogo escurecido, câmera grande à direita, título enorme à esquerda."""
    tmp = path + ".png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1", tmp], check=True)
    fr = Image.open(tmp).convert("RGB")
    os.remove(tmp)
    bg = fr.resize((1280, 720)).point(lambda v: int(v * 0.45))
    x, y, w, h = cam
    face = fr.crop((x, y, x + w, y + h)).resize((760, int(760 * h / w)), Image.LANCZOS)
    img = bg.copy()
    d = ImageDraw.Draw(img)
    fx, fy = 1280 - face.width - 20, 720 - face.height - 20
    d.rectangle([fx - 8, fy - 8, fx + face.width + 8, fy + face.height + 8], fill=YELLOW)
    img.paste(face, (fx, fy))
    # título curto, em até 3 linhas, sobre a esquerda
    words = title.split("\n")[0].replace("...", "").split()
    rows, cur = [], ""
    for wd in words:
        if len(cur + " " + wd) > 9 and cur:
            rows.append(cur)
            cur = wd
        else:
            cur = (cur + " " + wd).strip()
    rows.append(cur)
    f = ImageFont.truetype(TITLE_FONT, 118)
    y0 = 40
    for i, r in enumerate(rows[:3]):
        col = YELLOW if i == len(rows[:3]) - 1 else (255, 255, 255)
        d.text((48 + 7, y0 + 7 + i * 138), r, font=f, fill=PINK)
        d.text((48, y0 + i * 138), r, font=f, fill=col, stroke_width=4, stroke_fill=(0, 0, 0))
    img.save(path, quality=92)


def main():
    src, spec, words_path, outdir = sys.argv[1:5]
    still = "--still" in sys.argv
    refazer = "--refazer" in sys.argv
    limite = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 10 ** 6
    novos = 0
    os.makedirs(outdir, exist_ok=True)
    r = json.load(open(spec, encoding="utf-8"))
    cam = r.get("cam", CAM)
    words = json.load(open(words_path, encoding="utf-8")) if os.path.exists(words_path) else []
    if "--capa" in sys.argv:
        for i, t in enumerate(sys.argv[sys.argv.index("--capa") + 1].split(",")):
            out = os.path.join(outdir, f"capa_{i + 1}.jpg")
            make_thumb(src, float(t), cam, r["title"], out)
            print("capa", out)
        return
    hooks = r["hook"] if isinstance(r["hook"], list) else [r["hook"]]
    hooks = [dict(h, hook=True, cap="Abertura") if k == 0 else dict(h, hook=True) for k, h in enumerate(hooks)]
    pieces = hooks + r["segments"]
    end_png = os.path.join(outdir, ".end.png")
    end_card_png(end_png)
    lista, caps, t_acc = [], [], 0.0
    for i, p in enumerate(pieces):
        a, b = p["start"], p["end"]
        dur = b - a
        zs = [(max(za, a) - a, min(zb, b) - a) for za, zb in r.get("zoom", []) if za < b and zb > a]
        inputs = ["-ss", str(a), "-to", str(b), "-i", src]
        x, y, w, h = cam
        n_in = 1
        if p.get("congelar") is not None:  # jogo parado nesse quadro (ex.: tela de VITÓRIA), áudio e câmera ao vivo
            png = os.path.join(outdir, f".c{i:02d}.png")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(p["congelar"]), "-i", src, "-frames:v", "1", png],
                           check=True)
            inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.2f}", "-i", png]
            fc = "[1:v]format=yuv420p,setsar=1[m];[0:v]null[k];"
            n_in = 2
        else:
            fc = "[0:v]split[m][k];"
        fc += f"[k]crop={w}:{h}:{x}:{y},scale={ZW - 12}:{ZH - 12}:flags=lanczos,pad={ZW}:{ZH}:6:6:color=0xFFCE32[cz];"
        if zs:
            en = "+".join(f"between(t,{za:.2f},{zb:.2f})" for za, zb in zs)
            fc += f"[m][cz]overlay={ZX}:{ZY}:enable='{en}'[v0];"
        else:
            fc += "[cz]nullsink;[m]null[v0];"
        last = "v0"
        ov = None
        if p.get("hook"):
            ov = os.path.join(outdir, f".p{i:02d}.png")
            panel_png(r["title"].split("\n"), "", ov)
            ov_win = (0, dur)
        elif p.get("banner"):
            ov = os.path.join(outdir, f".p{i:02d}.png")
            panel_png([p["banner"]], "", ov, width=900)
            ov_win = (0, 3)
        if ov:
            inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.2f}", "-i", ov]
            fc += f"[{last}][{n_in}:v]overlay=0:0:enable='between(t,{ov_win[0]},{ov_win[1]})'[v1];"
            last, n_in = "v1", n_in + 1
        if p.get("end_card"):
            inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.2f}", "-i", end_png]
            fc += f"[{n_in}:v]fade=t=in:st={dur - 6:.2f}:d=0.5:alpha=1[ec];[{last}][ec]overlay=0:0:enable='gte(t,{dur - 6:.2f})'[v2];"
            last, n_in = "v2", n_in + 1
        pw, bipes = censurar([[s - a, e - a, wd] for s, e, wd in words if a <= s < b - 0.2])
        if r.get("legenda") is not None:  # legenda só nas cenas de emoção; o PIIII vale para o trecho todo
            pw = [x for x in pw if any(la <= x[0] + a <= lb for la, lb in r["legenda"])]
        if p.get("end_card"):  # a tela final não divide espaço com legenda
            pw = [x for x in pw if x[0] < dur - 6.3]
        if pw:
            ass = os.path.join(outdir, f".p{i:02d}.ass")
            make_captions(pw, zs, ass)
            fc += f"[{last}]subtitles={ffp(ass)}:fontsdir={ffp(BRAND)}[v3];"
            last = "v3"
        vf_end = "format=yuv420p"
        if r.get("resolucao", 1080) == 1440:  # edição em 1080p, ampliada só no fim (uma única compressão)
            vf_end = "scale=2560:1440:flags=lanczos," + vf_end
        if i == len(hooks):  # entrada do primeiro trecho depois da abertura
            vf_end = "fade=t=in:st=0:d=0.25," + vf_end
        if p.get("end_card"):
            vf_end += f",fade=t=out:st={dur - 0.6:.2f}:d=0.6"
        fb, alab = filtro_bipe(bipes, dur)
        fc += f"[{last}]{vf_end}[v]"
        fa = f";{fb}[{alab}]afade=t=in:st=0:d=0.12,afade=t=out:st={dur - 0.2:.2f}:d=0.2[aout]"  # só no vídeo
        if still:
            mid = next(((za + zb) / 2 for za, zb in zs), dur * 0.5)
            subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[v]",
                            "-ss", f"{mid:.2f}", "-frames:v", "1", "-q:v", "3",
                            os.path.join(outdir, f"previa_{i:02d}.jpg")], check=True)
            print("still", i, p.get("cap", "(continuação)"))
            continue
        out = os.path.join(outdir, f".p{i:02d}.mp4")
        if refazer or not os.path.exists(out):
            if novos >= limite:
                print(f"parcial: {novos} trechos renderizados nesta rodada; rode de novo para continuar")
                return
            tmp = out[:-4] + ".tmp.mp4"  # só vira .pNN.mp4 quando termina inteiro
            comum = ["-r", str(FPS), "-g", str(FPS * 2), "-profile:v", "high"]
            if r.get("kbps"):  # duas passadas: a 1ª mede o vídeo, a 2ª distribui a taxa onde precisa
                k = int(r["kbps"])
                log = os.path.join(outdir, f".p{i:02d}_2pass")
                taxa = ["-c:v", "libx264", "-preset", "medium", "-b:v", f"{k}k", "-maxrate", f"{int(k * 1.6)}k",
                        "-bufsize", f"{k * 3}k", "-passlogfile", log]
                subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[v]", *taxa,
                                *comum, "-pass", "1", "-an", "-f", "null", "-"], check=True)
                subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc + fa, "-map", "[v]",
                                "-map", "[aout]", *taxa, *comum, "-pass", "2", "-c:a", "aac", "-b:a", "160k",
                                "-ar", "48000", tmp], check=True)
            else:
                subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc + fa, "-map", "[v]",
                                "-map", "[aout]", "-c:v", "libx264", "-preset", "veryfast",
                                "-crf", "18" if r.get("resolucao", 1080) == 1440 else "19", *comum,
                                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", tmp], check=True)
            os.replace(tmp, out)
            novos += 1
        lista.append(out)
        if p.get("cap"):  # trecho sem "cap" continua o capítulo anterior
            caps.append((t_acc, p["cap"]))
        t_acc += dur
        print("ok", i, p.get("cap", "(continuação)"), flush=True)
    if still:
        return
    lst = os.path.join(outdir, ".lista.txt")
    with open(lst, "w", encoding="utf-8") as f:
        f.writelines(f"file '{os.path.abspath(x)}'\n".replace("\\", "/") for x in lista)
    final = os.path.join(outdir, "video_longo.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    "-movflags", "+faststart", final], check=True)
    # YouTube: capítulos começam em 0:00 e cada um dura pelo menos 10 s; um capítulo curto entra no anterior
    caps = [(round(t), c) for t, c in caps]
    juntos = []
    for k, (t, c) in enumerate(caps):
        fim = caps[k + 1][0] if k + 1 < len(caps) else round(t_acc)
        if juntos and fim - t < 10:
            juntos[-1] = (juntos[-1][0], juntos[-1][1] + " e " + c[0].lower() + c[1:])
        else:
            juntos.append((t, c))
    with open(os.path.join(outdir, "capitulos.txt"), "w", encoding="utf-8") as f:
        for t, c in juntos:
            f.write(f"{t // 60}:{t % 60:02d} {c}\n")
    print("final", final, f"{t_acc / 60:.1f} min")


if __name__ == "__main__":
    main()
