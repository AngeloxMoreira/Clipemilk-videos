"""Prepara a narração do dono para o vídeo.
uso: python3 narracao.py roteiro.json audio_do_dono.(m4a|ogg|opus|mp3|wav|mp4) [--modelo small]

O que faz:
 1. limpa o áudio (tira ruído de fundo e graves de vibração);
 2. transcreve com tempo por palavra (faster-whisper);
 3. alinha a transcrição com o roteiro. Quando o dono erra e repete uma frase, fica a ÚLTIMA tentativa;
 3b. com --cortar "ini-fim,...", remove trechos marcados à mão (gaguejadas no meio de uma palavra);
 4. corta pausas longas (no máximo ~0,4 s entre frases e ~0,2 s nas vírgulas);
 5. gera out/<id>.voz.wav (voz pronta) e out/<id>.timing.json (tempo de cada palavra do roteiro),
    que o render.py usa para sincronizar cenas e legendas.
"""
import sys, os, json, re, subprocess, unicodedata, argparse, difflib
import numpy as np
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")  # a rede da sessão não libera o protocolo Xet

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from render import tokens_of  # mesma divisão de palavras do render

SR = 48000
LEAD = 0.30  # silêncio antes da primeira palavra

def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", w)

def load_pcm(path, sr, cortes=()):
    """cortes: trechos (ini, fim) em segundos do áudio ORIGINAL a remover (gaguejadas que o alinhamento não pega)."""
    af = "highpass=f=80,afftdn=nf=-25"
    if cortes:
        cond = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in cortes)
        af = f"aselect='not({cond})',asetpts=N/SR/TB," + af
    pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(sr),
                          "-af", af, "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(pcm, dtype=np.float32).copy()

def transcribe(a16, prompt, modelo):
    from faster_whisper import WhisperModel
    m = WhisperModel(modelo, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 2)
    segs, _ = m.transcribe(a16, language="pt", beam_size=5, word_timestamps=True, vad_filter=False,
                           initial_prompt=prompt[:600])
    out = []
    for s in segs:
        for w in s.words:
            if norm(w.word): out.append({"t": w.word.strip(), "s": float(w.start), "e": float(w.end)})
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("roteiro"); ap.add_argument("audio")
    ap.add_argument("--modelo", default="small")
    ap.add_argument("--cortar", default="", help='trechos do áudio original a remover, ex.: "33.17-33.60,38.01-38.54"')
    a = ap.parse_args()
    spec = json.load(open(a.roteiro))
    script = []
    for sc in spec["scenes"]:
        script += tokens_of(sc.get("say", ""))
    text = " ".join(w["text"] for w in script)

    cortes = [tuple(float(x) for x in r.split("-")) for r in a.cortar.split(",") if r.strip()]
    a16 = load_pcm(a.audio, 16000, cortes)
    trans = transcribe(a16, text, a.modelo)
    if not trans: sys.exit("não consegui ouvir nada no áudio")

    # alinhamento de trás para frente: em frases repetidas, casa com a última tentativa
    S = [norm(w["text"]) for w in script][::-1]
    T = [norm(w["t"]) for w in trans][::-1]
    sm = difflib.SequenceMatcher(None, S, T, autojunk=False)
    match = {}  # índice no roteiro -> índice na transcrição
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            si = len(S) - 1 - (blk.a + k); ti = len(T) - 1 - (blk.b + k)
            match[si] = ti
    # casamento aproximado para palavras parecidas que sobraram entre âncoras (ex.: "17" x "dezessete" fica sem par)
    pairs = sorted(match.items())
    if len(pairs) < max(3, len(script) * 0.4):
        sys.exit(f"a narração não bate com o roteiro (só {len(pairs)} de {len(script)} palavras reconhecidas)")

    # palavras da transcrição que ficam: casadas + as que estão em buracos do roteiro (palavra dita mas mal transcrita)
    keep = set(ti for _, ti in pairs)
    for (s1, t1), (s2, t2) in zip(pairs, pairs[1:]):
        if s2 - s1 > 1 and t2 - t1 > 1:
            # o roteiro tem palavras faltando aqui: mantém o trecho dito entre as âncoras
            # (a não ser que seja grande demais, sinal de que é uma tentativa errada)
            if (t2 - t1 - 1) <= (s2 - s1 - 1) * 2 + 2:
                keep.update(range(t1 + 1, t2))
        # s2 == s1+1 e t2 > t1+1: palavras extras ditas (tropeço/repetição) -> corta
    kept = sorted(keep)

    # pausa máxima depois de cada palavra do roteiro
    def cap_after(ti):
        si = next((s for s, t in pairs if t == ti), None)
        if si is None: return 0.16
        txt = script[si]["text"]
        if txt[-1:] in ".!?…": return 0.42
        if txt[-1:] in ",:;": return 0.22
        return 0.14

    a48 = load_pcm(a.audio, SR, cortes)
    dur_src = len(a48) / SR
    segs = []  # (ini, fim) em segundos no áudio original
    PAD = 0.07
    cur_s = max(0.0, trans[kept[0]]["s"] - PAD)
    for i, ti in enumerate(kept):
        w = trans[ti]
        nxt = trans[kept[i + 1]] if i + 1 < len(kept) else None
        if nxt is None:
            segs.append((cur_s, min(dur_src, w["e"] + 0.25))); break
        gap = nxt["s"] - w["e"]
        contiguous = kept[i + 1] == ti + 1
        cap = cap_after(ti)
        if contiguous and gap <= cap:
            continue
        # fecha o segmento e abre o próximo deixando só a pausa permitida
        half = max(PAD, min(cap / 2, gap / 2)) if contiguous else PAD
        segs.append((cur_s, min(dur_src, w["e"] + half)))
        cur_s = max(0.0, nxt["s"] - (half if contiguous else PAD))
    # mapa tempo original -> tempo final
    offs, t = [], LEAD
    for s, e in segs:
        offs.append((s, e, t)); t += e - s
    total = t
    def mp(x):
        for s, e, o in offs:
            if s - 1e-3 <= x <= e + 1e-3: return o + (x - s)
        # fora dos segmentos: prende no mais próximo
        best = min(offs, key=lambda q: min(abs(x - q[0]), abs(x - q[1])))
        return best[2] if x < best[0] else best[2] + best[1] - best[0]

    # áudio final: concatena com microfades para não estalar
    pieces = [np.zeros(int(LEAD * SR), np.float32)]
    F = int(0.008 * SR)
    for s, e, _ in offs:
        seg = a48[int(s * SR):int(e * SR)].copy()
        if len(seg) > 2 * F:
            seg[:F] *= np.linspace(0, 1, F); seg[-F:] *= np.linspace(1, 0, F)
        pieces.append(seg)
    voz = np.concatenate(pieces)
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    wav = os.path.join(ROOT, "out", spec["id"] + ".voz.wav")
    raw = (np.clip(voz, -1, 1) * 32767).astype(np.int16).tobytes()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-af", "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-ar", str(SR), wav], input=raw, check=True)

    # tempo de cada palavra do roteiro (as sem par são interpoladas entre vizinhas)
    times = [None] * len(script)
    for si, ti in pairs:
        if ti in keep: times[si] = [mp(trans[ti]["s"]), mp(trans[ti]["e"])]
    known = [i for i, v in enumerate(times) if v]
    for i in range(len(script)):
        if times[i]: continue
        prev = max([k for k in known if k < i], default=None)
        nxt = min([k for k in known if k > i], default=None)
        if prev is None: times[i] = [LEAD, LEAD + 0.3]
        elif nxt is None: times[i] = [times[prev][1] + 0.05 * (i - prev), times[prev][1] + 0.05 * (i - prev) + 0.3]
        else:
            a0, b0 = times[prev][1], times[nxt][0]
            n = nxt - prev
            step = (b0 - a0) / n
            times[i] = [a0 + step * (i - prev - 1) + 0.02, a0 + step * (i - prev)]
    timing = os.path.join(ROOT, "out", spec["id"] + ".timing.json")
    json.dump({"words": [[round(s, 3), round(e, 3)] for s, e in times], "dur": round(total, 3)}, open(timing, "w"))
    faltando = [script[i]["text"] for i in range(len(script)) if i not in dict(pairs)]
    print(f"voz: {wav}\ntiming: {timing}\nduração da voz: {total:.1f}s (original {dur_src:.1f}s)")
    print(f"palavras reconhecidas: {len(pairs)}/{len(script)}")
    if faltando: print("não reconhecidas (confira se ele falou):", " ".join(faltando))
    extras = [trans[i]["t"] for i in range(len(trans)) if i not in keep]
    if extras: print("cortadas (tropeços/repetições):", " ".join(extras))

if __name__ == "__main__":
    main()
