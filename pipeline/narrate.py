"""Narração com a voz do dono (Chatterbox multilíngue, MIT).
uso: python3 narrate.py ref.wav "texto" saida.mp4 [tentativas]
Gera a fala, confere com Whisper (palavras-chave) e salva a melhor versão (aac 48k, normalizada).
Imprime JSON com duração e palavras com tempo."""
import sys, json, subprocess, re, unicodedata
import numpy as np
import torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel

ref, text, out = sys.argv[1], sys.argv[2], sys.argv[3]
tries = int(sys.argv[4]) if len(sys.argv) > 4 else 3
spoken = re.sub(r"\bGTA\b", "gê tê á", text)           # pronúncia
spoken = spoken.replace("Clipe Milk", "Clipe Milk")
def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", s)
want = [w for w in norm(text) if len(w) > 3]
tts = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
asr = WhisperModel("small", device="cpu", compute_type="int8")
best = None
for i in range(tries):
    w = tts.generate(spoken, language_id="pt", audio_prompt_path=ref, exaggeration=0.6, cfg_weight=0.4)
    raw = f"/tmp/narr_{i}.wav"; ta.save(raw, w, tts.sr)
    tmp = f"/tmp/narr_{i}.mp4"
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",raw,"-af",
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-14:TP=-1.5",
        "-ar","48000","-ac","1","-c:a","aac","-b:a","192k",tmp], check=True)
    pcm = subprocess.run(["ffmpeg","-loglevel","error","-i",tmp,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
    arr = np.frombuffer(pcm, dtype=np.int16).astype(np.float32)/32768
    segs,_ = asr.transcribe(arr, language="pt", word_timestamps=True, initial_prompt="GTA 6, Clipe Milk, Paulinho o Loko, Alanzoka")
    words = [[round(x.start,2), round(x.end,2), x.word.strip()] for s in segs for x in s.words]
    got = set(norm(" ".join(x[2] for x in words)))
    score = sum(1 for k in want if k in got) / max(1, len(want))
    if best is None or score > best[0]: best = (score, tmp, words)
    if score >= 0.95: break
score, tmp, words = best
subprocess.run(["cp", tmp, out], check=True)
dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out],capture_output=True,text=True).stdout)
print(json.dumps({"out": out, "score": round(score,2), "dur": round(dur,2), "words": words}, ensure_ascii=False))
