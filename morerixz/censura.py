"""Censura de palavrões para os vídeos Morerixz: PIIII no áudio e a palavra mascarada na legenda.
Usado por morerixz_clips.py (cortes) e morerixz_longo.py (vídeo longo)."""
import re
import unicodedata

# palavrões, ofensas e termos que as plataformas punem (comparados sem acento e em minúsculas)
EXATAS = {
    "porra", "caralho", "merda", "foda", "puta", "puto", "putaria", "pqp", "fdp", "cacete", "buceta", "boceta",
    "piroca", "cu", "bosta", "viado", "baitola", "bicha", "arrombado", "arrombada", "desgracado", "desgracada",
    "cuzao", "vsf", "vtnc", "tnc", "retardado", "retardada", "otario", "otaria", "corno", "vagabundo", "vagabunda",
    "porrissimo",
}
PREFIXOS = ("porr", "caralh", "merd", "fod", "fud", "bucet", "bocet", "arromb", "cuz", "putari", "desgrac")
PONTUACAO = ",.;:…!?"


def _norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", w)


def eh_palavrao(w):
    n = _norm(w)
    return bool(n) and (n in EXATAS or n.startswith(PREFIXOS))


def censurar(words, antes=0.05, depois=0.08):
    """words: [[início, fim, "palavra"], ...]. Devolve (palavras com os palavrões mascarados, ex. "P****",
    intervalos [[a, b], ...] para o PIIII). "filha/filho da puta" é censurado inteiro."""
    flags = [eh_palavrao(w) for _, _, w in words]
    for i in range(2, len(words)):
        if _norm(words[i][2]) in ("puta", "puto") and _norm(words[i - 1][2]) in ("da", "de") \
                and _norm(words[i - 2][2]) in ("filha", "filho", "fio", "fia"):
            flags[i - 1] = flags[i - 2] = True
    out, iv = [], []
    for (s, e, w), f in zip(words, flags):
        if f:
            core = w.strip()
            letras = core.rstrip(PONTUACAO)
            out.append([s, e, letras[:1] + "*" * max(3, len(letras) - 1) + core[len(letras):]])
            iv.append([max(0.0, s - antes), e + depois])
        else:
            out.append([s, e, w])
    iv.sort()
    juntos = []
    for a, b in iv:
        if juntos and a <= juntos[-1][1] + 0.05:
            juntos[-1][1] = max(juntos[-1][1], b)
        else:
            juntos.append([a, b])
    return out, juntos


def filtro_bipe(iv, dur, entrada="0:a"):
    """Trecho de filter_complex que cala a fala nos intervalos e põe um PIIII de 1 kHz por cima.
    Devolve (texto do filtro, rótulo do áudio resultante). Sem intervalos, não mexe no áudio."""
    iv = [(a, min(b, dur)) for a, b in iv if a < dur]
    if not iv:
        return "", entrada
    en = "+".join(f"between(t,{a:.2f},{b:.2f})" for a, b in iv)
    tom = f"0.16*sin(2*PI*1000*t)*({en})"
    fc = (f"[{entrada}]volume=0:enable='{en}'[bmute];"
          f"aevalsrc=exprs='{tom}|{tom}':s=48000:c=stereo:d={dur:.2f}[btom];"
          f"[bmute][btom]amix=inputs=2:duration=first:normalize=0[bipado];")
    return fc, "bipado"
