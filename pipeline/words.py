import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[1], device="cpu", compute_type="int8", cpu_threads=2)
for src in sys.argv[2:]:
    pcm = subprocess.run(["ffmpeg","-loglevel","error","-i",src,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
    a = np.frombuffer(pcm, dtype=np.int16).astype(np.float32)/32768
    segs,_ = m.transcribe(a, language="pt", beam_size=5, word_timestamps=True, vad_filter=False,
        initial_prompt="Alanzoka jogando GTA 6. Lucia, Jason, Vice City. Mano, véi, cara, chat.")
    out=[]
    for s in segs:
        for w in s.words: out.append([round(w.start,2),round(w.end,2),w.word.strip()])
    json.dump(out, open(src.replace(".mp4",".words.json"),"w"), ensure_ascii=False)
    print("##", src)
    line=[];t0=None
    for w in out:
        if t0 is None: t0=w[0]
        line.append(w[2])
        if w[2][-1:] in ".?!" or len(line)>=12:
            print(f"  {t0:6.1f} {' '.join(line)}"); line=[]; t0=None
    if line: print(f"  {t0:6.1f} {' '.join(line)}")
