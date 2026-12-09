"""Baixa material oficial de imprensa da Steam (capa, screenshots e, quando houver, trailer em mp4).
uso:
  python3 steam.py busca "nome do jogo"          -> lista appid e nome
  python3 steam.py baixa <appid> <pasta> [n]     -> capa.jpg, shot_01.jpg ... e info.json
No spec do vídeo, use "image": "<pasta>/shot_03.jpg" (ou a capa)."""
import sys, os, json, urllib.request, urllib.parse

UA = {"User-Agent": "Mozilla/5.0 (clipemilk-render)"}

def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def busca(term):
    q = urllib.parse.urlencode({"term": term, "l": "brazilian", "cc": "BR"})
    d = json.loads(get(f"https://store.steampowered.com/api/storesearch/?{q}"))
    return [(i["id"], i["name"]) for i in d.get("items", [])]

def baixa(appid, pasta, n=8):
    os.makedirs(pasta, exist_ok=True)
    d = json.loads(get(f"https://store.steampowered.com/api/appdetails?appids={appid}&l=brazilian&cc=BR"))
    data = d[str(appid)]["data"]
    info = {"appid": appid, "nome": data["name"], "devs": data.get("developers", []),
            "publishers": data.get("publishers", []), "lancamento": data.get("release_date", {}).get("date"),
            "arquivos": []}
    if data.get("header_image"):
        open(os.path.join(pasta, "capa.jpg"), "wb").write(get(data["header_image"]))
        info["arquivos"].append("capa.jpg")
    for i, s in enumerate(data.get("screenshots", [])[:n], 1):
        fn = f"shot_{i:02d}.jpg"
        open(os.path.join(pasta, fn), "wb").write(get(s["path_full"]))
        info["arquivos"].append(fn)
    movies = []
    for m in data.get("movies", [])[:3]:
        url = (m.get("mp4") or {}).get("max") or (m.get("mp4") or {}).get("480")
        if url: movies.append({"nome": m.get("name"), "url": url})
    info["trailers"] = movies
    json.dump(info, open(os.path.join(pasta, "info.json"), "w"), ensure_ascii=False, indent=1)
    return info

if __name__ == "__main__":
    if sys.argv[1] == "busca":
        for a, nme in busca(" ".join(sys.argv[2:])): print(a, nme)
    else:
        info = baixa(int(sys.argv[2]), sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 8)
        print(json.dumps(info, ensure_ascii=False, indent=1))
