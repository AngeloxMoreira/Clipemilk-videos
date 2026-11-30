import sys, json, time, wave
import numpy as np
from faster_whisper import WhisperModel

# usage: wav out model start_s end_s [chunk_s]
wav, out, model_name = sys.argv[1], sys.argv[2], sys.argv[3]
start, end = float(sys.argv[4]), float(sys.argv[5])
chunk = float(sys.argv[6]) if len(sys.argv) > 6 else 600
model = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=2)
w = wave.open(wav)
sr = w.getframerate()
end = min(end, w.getnframes() / sr)
t0 = time.time()
with open(out, "a") as f:
    pos = start
    while pos < end:
        n = min(chunk, end - pos)
        w.setpos(int(pos * sr))
        a = np.frombuffer(w.readframes(int(n * sr)), dtype=np.int16).astype(np.float32) / 32768
        segs, _ = model.transcribe(a, language="pt", beam_size=1, vad_filter=True,
                                   condition_on_previous_text=False)
        for s in segs:
            f.write(json.dumps({"s": round(pos + s.start, 2), "e": round(pos + s.end, 2), "t": s.text.strip()}, ensure_ascii=False) + "\n")
        f.flush()
        pos += n
        print(f"{pos:.0f}s done, elapsed {time.time()-t0:.0f}s", flush=True)
