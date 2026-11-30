# usage: cut.py src.mp4 out.mp4 "a-b,c-d,..."
import sys, subprocess, json
src, out, spec = sys.argv[1], sys.argv[2], sys.argv[3]
up = len(sys.argv) > 4 and sys.argv[4] == "up"
parts = [tuple(map(float, p.split('-'))) for p in spec.split(',')]
args = []; fc = []; ins = ""
for i, (a, b) in enumerate(parts):
    args += ["-ss", f"{a}", "-t", f"{b-a}", "-i", src]
    fc.append(f"[{i}:a]afade=t=in:d=0.03,afade=t=out:st={b-a-0.04:.3f}:d=0.04[a{i}]")
    if up:
        fc.append(f"[{i}:v]scale=1920:1080:flags=lanczos,fps=60[v{i}]"); ins += f"[v{i}][a{i}]"
    else:
        ins += f"[{i}:v][a{i}]"
fc.append(f"{ins}concat=n={len(parts)}:v=1:a=1[v][a]")
subprocess.run(["ffmpeg","-loglevel","error","-y",*args,"-filter_complex",";".join(fc),"-map","[v]","-map","[a]",
    "-c:v","libx264","-preset","veryfast","-crf","16","-c:a","aac","-b:a","256k",out],check=True)
json.dump(parts, open(out.replace(".mp4",".map.json"),"w"))
print(out, round(sum(b-a for a,b in parts),2))
