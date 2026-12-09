"""Miniaturas de vídeos do YouTube como imagem de jogo (fallback quando não há material oficial).
uso: yt_thumbs.py "busca" pasta [n]
Salva NN.jpg (maxres ou hq) e creditos.json com título e canal de cada um, para crédito na legenda."""
import json, os, re, sys, urllib.parse, urllib.request

def get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read()

def busca(q, n=8):
    html = get("https://www.youtube.com/results?search_query=" + urllib.parse.quote(q)).decode("utf-8", "ignore")
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", html)
    data = json.loads(m.group(1))
    out = []
    def walk(o):
        if isinstance(o, dict):
            if "videoRenderer" in o:
                v = o["videoRenderer"]
                try:
                    out.append({"id": v["videoId"],
                                "titulo": "".join(r["text"] for r in v["title"]["runs"]),
                                "canal": "".join(r["text"] for r in v["ownerText"]["runs"])})
                except KeyError:
                    pass
            for x in o.values(): walk(x)
        elif isinstance(o, list):
            for x in o: walk(x)
    walk(data)
    return out[:n]

if __name__ == "__main__":
    q, pasta = sys.argv[1], sys.argv[2]
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    os.makedirs(pasta, exist_ok=True)
    cred = {}
    for i, v in enumerate(busca(q, n), 1):
        for q2 in ("maxresdefault", "hqdefault"):
            try:
                b = get(f"https://i.ytimg.com/vi/{v['id']}/{q2}.jpg")
                if len(b) > 5000:
                    open(os.path.join(pasta, f"{i:02d}.jpg"), "wb").write(b); break
            except Exception:
                pass
        cred[f"{i:02d}.jpg"] = v
    json.dump(cred, open(os.path.join(pasta, "creditos.json"), "w"), ensure_ascii=False, indent=1)
    for k, v in cred.items(): print(k, v["canal"], "|", v["titulo"])
