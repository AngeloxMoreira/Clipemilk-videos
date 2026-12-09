"""Formato híbrido: gancho curto da live (2-3 s) + arte animada própria com a narração do dono.
uso: python3 make_hybrid.py corte_vertical.mp4 inicio dur arte.mp4 saida.mp4
Saída sempre em yuv420p/High (o xfade gera yuv444p, que não toca no celular)."""
import sys, subprocess
src, ss, dur, arte, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5]
fc = (f"[0:v]fps=30,scale=1080:1920,setsar=1,format=yuv420p,settb=AVTB[v0];"
      f"[1:v]fps=30,scale=1080:1920,setsar=1,format=yuv420p,settb=AVTB[v1];"
      f"[v0][v1]xfade=transition=fadewhite:duration=0.25:offset={dur-0.25:.2f},format=yuv420p[v];"
      f"[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];[1:a]aresample=48000,aformat=channel_layouts=stereo[a1];"
      f"[a0][a1]acrossfade=d=0.25[a]")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(ss), "-t", str(dur), "-i", src, "-i", arte,
                "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast",
                "-crf", "19", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
pf = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=pix_fmt", "-of", "csv=p=0", out],
                    capture_output=True, text=True).stdout.strip()
assert pf == "yuv420p", pf
print("ok", out, pf)
