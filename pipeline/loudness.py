import sys, wave, json
import numpy as np

wav, out = sys.argv[1], sys.argv[2]
w = wave.open(wav)
sr = w.getframerate()
n = w.getnframes() // sr
rms = np.zeros(n)
for i in range(n):
    a = np.frombuffer(w.readframes(sr), dtype=np.int16).astype(np.float32)
    rms[i] = np.sqrt(np.mean(a * a) + 1e-9)
db = 20 * np.log10(rms / 32768 + 1e-9)
np.save(out, db)
# baseline = rolling median over 5 min; spike = db - baseline
k = 300
pad = np.pad(db, (k // 2, k // 2), mode="edge")
from numpy.lib.stride_tricks import sliding_window_view
base = np.median(sliding_window_view(pad, k)[: len(db)], axis=1)
spike = db - base
# smooth with 3s max
sm = np.max(sliding_window_view(np.pad(spike, (1, 1), mode="edge"), 3), axis=1)
order = np.argsort(-sm)
picked = []
for i in order:
    if all(abs(i - p) > 120 for p, _ in picked):
        picked.append((int(i), float(sm[i])))
    if len(picked) >= 60:
        break
json.dump(picked, open(out + ".peaks.json", "w"))
print(f"duration {n}s; median db {np.median(db):.1f}")
for p, v in picked[:30]:
    print(f"{p//3600}:{p%3600//60:02d}:{p%60:02d}  +{v:.1f}dB")
