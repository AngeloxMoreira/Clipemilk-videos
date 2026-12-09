"""Baixa a capa oficial (imagem principal do artigo) de um jogo na Wikipédia em inglês.
Use para jogos que NÃO estão na Steam (Nintendo, Minecraft, exclusivos de console).
uso: python3 wiki.py "Título do artigo" saida.jpg
ex.: python3 wiki.py "Mario Kart 8 Deluxe" midia/mario-kart-8/capa.jpg"""
import sys, os, json, urllib.request, urllib.parse

UA = {"User-Agent": "clipemilk-render/1.0 (uso editorial)"}

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read()

def capa(titulo, out):
    q = urllib.parse.urlencode({"action": "query", "prop": "pageimages", "piprop": "original",
                                "titles": titulo, "format": "json", "redirects": 1})
    d = json.loads(get("https://en.wikipedia.org/w/api.php?" + q))
    page = next(iter(d["query"]["pages"].values()))
    src = page.get("original", {}).get("source")
    if not src: sys.exit(f"sem imagem principal em '{titulo}'")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    data = get(src)
    if src.lower().endswith((".png", ".svg")) or not src.lower().endswith((".jpg", ".jpeg")):
        from PIL import Image
        import io
        im = Image.open(io.BytesIO(data)).convert("RGB")
        im.save(out, quality=93)
    else:
        open(out, "wb").write(data)
    print(out, "<-", src)

if __name__ == "__main__":
    capa(sys.argv[1], sys.argv[2])
