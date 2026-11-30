# usage: build_caps.py words.json out_spec.json src out credit "KEY1,KEY2" [dur]
import sys, json, re, subprocess
words = json.load(open(sys.argv[1]))
src, out, credit = sys.argv[3], sys.argv[4], sys.argv[5]
keys = set(k.strip().upper() for k in sys.argv[6].split(",") if k.strip())
dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src],capture_output=True,text=True).stdout)
groups = []; cur = []
for i, w in enumerate(words):
    cur.append(w)
    nxt = words[i+1] if i+1 < len(words) else None
    txt = " ".join(x[2] for x in cur)
    brk = (len(cur) >= 3 or w[2][-1:] in ".?!," or len(txt) >= 14 or
           nxt is None or nxt[0] - w[1] > 0.35)
    # avoid leaving tiny function words alone at end of group
    if brk and len(cur) < 3 and nxt and w[2].lower() in {"o","a","e","de","do","da","um","uma","que","no","na","me","eu","é"} and nxt[0]-w[1] < 0.35:
        brk = False
    if brk:
        groups.append(cur); cur = []
caps = []
for gi, g in enumerate(groups):
    st = g[0][0]; en = g[-1][1] + 0.25
    if gi + 1 < len(groups): en = min(en, groups[gi+1][0][0])
    en = min(max(en, st + 0.35), dur)
    text = " ".join(x[2] for x in g)
    text = re.sub(r"[.,]", "", text).strip()
    hl = " ".join(t for t in text.split() if re.sub(r"[^\w]", "", t.upper()) in keys)
    caps.append([round(st,2), round(en,2), text, hl])
json.dump({"src": src, "out": out, "cam": [1486,487,420,265], "game_cx": 960, "credit": credit, "caps": caps},
          open(sys.argv[2], "w"), ensure_ascii=False, indent=0)
for c in caps: print(c)
