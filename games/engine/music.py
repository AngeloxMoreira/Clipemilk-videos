"""Trilha synthwave original gerada por código (sem direitos autorais de terceiros).
uso: python3 music.py saida.wav duracao_s [seed]
Cada seed muda tom, andamento e progressão, então cada vídeo tem uma trilha um pouco diferente.
O filtro passa-baixa e o volume final são aplicados no render (fica quase imperceptível por baixo da voz)."""
import sys, wave, numpy as np

SR = 44100

def note(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)

def env(n, a=0.01, r=0.2):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e

def saw(f, t, detune=0.0):
    out = np.zeros_like(t)
    for d in (-detune, 0, detune):
        ph = (t * f * (1 + d)) % 1.0
        out += 2 * ph - 1
    return out / 3

def make(dur, seed=1):
    rng = np.random.default_rng(seed)
    bpm = int(rng.choice([92, 96, 100, 104]))
    root = int(rng.choice([57, 55, 53, 52]))  # A, G, F, E
    progs = [[0, -4, 3, -2], [0, 3, -4, -2], [0, -2, -4, 3], [0, 5, 3, -4]]
    prog = progs[int(rng.integers(len(progs)))]
    beat = 60 / bpm
    bar = beat * 4
    n = int(dur * SR) + SR
    mix = np.zeros(n)
    t_bar = np.arange(int(bar * SR)) / SR
    bars = int(np.ceil(dur / bar)) + 1
    for b in range(bars):
        off = int(b * bar * SR)
        deg = prog[b % len(prog)]
        r = root + deg
        minor = deg in (0, -2, 5)
        chord = [r, r + (3 if minor else 4), r + 7, r + 12]
        pad = sum(saw(note(m), t_bar, 0.004) for m in chord) / len(chord)
        pad *= env(len(t_bar), 0.25, 0.4) * 0.35
        # baixo em colcheias
        bass = np.zeros_like(t_bar)
        step = int(beat / 2 * SR)
        tb = np.arange(step) / SR
        for k in range(8):
            s = saw(note(r - 12), tb) * env(step, 0.005, 0.08)
            bass[k * step:(k + 1) * step] += s[: len(bass[k * step:(k + 1) * step])]
        seg = pad + bass * 0.45
        if off >= n: break
        end = min(off + len(seg), n)
        mix[off:end] += seg[: end - off]
    # bateria suave: bumbo nos tempos 1 e 3, chimbal nas colcheias
    kick_len = int(0.25 * SR); tk = np.arange(kick_len) / SR
    kick = np.sin(2 * np.pi * (50 + 80 * np.exp(-tk * 30)) * tk) * np.exp(-tk * 12)
    hat_len = int(0.05 * SR)
    hat = rng.standard_normal(hat_len) * np.exp(-np.arange(hat_len) / SR * 90)
    hat = np.diff(hat, prepend=0)  # agudo
    total_beats = int(dur / beat) + 2
    for k in range(total_beats):
        o = int(k * beat * SR)
        if k % 2 == 0 and o + kick_len < n: mix[o:o + kick_len] += kick * 0.7
        for h in (0, 0.5):
            oh = int((k + h) * beat * SR)
            if oh + hat_len < n: mix[oh:oh + hat_len] += hat * 0.08
    mix = mix[: int(dur * SR)]
    # fade in/out
    f = int(1.0 * SR)
    mix[:f] *= np.linspace(0, 1, f); mix[-f:] *= np.linspace(1, 0, f)
    mix /= max(1e-9, np.abs(mix).max())
    return (mix * 0.9)

def save(path, x):
    st = np.stack([x, np.roll(x, 300)], axis=1)  # leve abertura estéreo
    data = (st * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(data.tobytes())

if __name__ == "__main__":
    out, dur = sys.argv[1], float(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    save(out, make(dur, seed))
    print("ok", out)
