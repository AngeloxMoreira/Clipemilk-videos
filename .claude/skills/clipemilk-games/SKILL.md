---
name: clipemilk-games
description: Produz e agenda os vídeos narrados e os carrosséis de GAMES do Clipe Milk (@clipemilk no Instagram, TikTok e YouTube Shorts) — pauta de temas, roteiro para o dono narrar, sincronização da narração, animação roxo/rosa por código, carrossel e agendamento no Metricool. Use sempre que o dono pedir pauta, roteiro, vídeo, carrossel ou agendamento de conteúdo de games do Clipe Milk, ou mandar um áudio de narração.
---

# Clipe Milk — vídeos e carrosséis de games

Canal "dark" de games. Formato inspirado em vídeos de "lista em passos" com legenda palavra por palavra:
**gancho → lista numerada (3 a 5 itens) → chamada final com a logo**. Visual por código, nas cores da marca
(branco + roxo + rosa neon, pegada Vice City). A voz é SEMPRE a do dono (gravação real). Voz de IA é proibida.

Tudo fica no repositório `AngeloxMoreira/Clipemilk-videos`, na pasta `games/`:
- `games/engine/render.py`: vídeo 1080x1920 (cenas, legenda sincronizada, card final com logo e botão "Seguir").
- `games/engine/narracao.py`: limpa o áudio do dono, corta pausas e tropeços e alinha com o roteiro.
- `games/engine/carousel.py`: carrossel 1080x1350 a partir do MESMO roteiro.
- `games/engine/steam.py`: material oficial de imprensa (capa, screenshots e trailers) pela API da Steam.
- `games/engine/music.py`: trilha synthwave original gerada por código (sem direitos autorais).
- `games/roteiros/`: um JSON por vídeo (o exemplo aprovado é `2026-12-10_san-andreas-curiosidades.json`).
- `games/midia/<jogo>/`: imagens baixadas. `games/videos/` e `games/carrosseis/`: arquivos finais publicados.
- `games/registro.csv`: tudo o que já foi produzido, agendado e publicado (nunca repita tema).

## 0. Preparar a sessão
```
cd games && ./setup.sh
```
A rede precisa liberar `store.steampowered.com`, `*.akamai.steamstatic.com` (hosts exatos no ambiente
"clipemilk-videos"), `huggingface.co`, `us.aws.cdn.hf.co` e `raw.githubusercontent.com`. Se algo for bloqueado,
diga qual host foi bloqueado. Não tente contornar.

## 1. Pauta (o dono escolhe)
- Mande uma pauta de **10 temas**, numerada, e espere o dono escolher. Misture:
  - **Quentes (notícias das últimas 24 a 48 h):** lançamentos, trailers, anúncios, atualizações, polêmicas.
    Pesquise com WebSearch (modo "extended" para notícias recentes) e confira em 2 fontes.
  - **Atemporais:** curiosidades e segredos, rankings e tops, dicas e truques, nostalgia e retrô, easter eggs e teorias.
  - Todas as plataformas (PC, console, mobile). Prefira jogos conhecidos do público brasileiro.
- Para cada tema: título provisório, por que pode viralizar e se é "quente" (precisa sair no mesmo dia) ou atemporal.
- Confira no `registro.csv` se o tema já saiu.

## 2. Roteiro
Crie `games/roteiros/AAAA-MM-DD_<slug>.json` (formato do exemplo). Regras:
- **30 a 60 s de fala:** de 75 a 130 palavras no total. Tom informal, português do Brasil, "você", frases curtas.
- **Padrão: CONTAGEM REGRESSIVA (decisão do dono, 09/12).** Listas e rankings vão do 5º ao 1º, com o item mais forte
  no 1º (e o 5º ainda interessante, para ninguém sair no começo). Ordem normal só para passo a passo ("como fazer X").
- **Gancho** (cena 1, sem "tag"): desafia ou provoca o público e promete o último item da lista + o tema. NUNCA repita a
  mesma abertura entre vídeos próximos (o dono pediu em 10/12: "queixo caído" ficou repetitivo). Varie a estrutura:
  desafio ("Se você zerou um desses, você é diferenciado"), aposta ("Aposto que você não sabia…"), segredo ("A Rockstar
  escondeu…"), tempo ("Saiu há 20 anos e ainda…"). Confira as aberturas dos últimos roteiros antes de escrever.
- **Capa** (campo `"capa"` do roteiro; o dono pediu em 10/12): `engine/capa.py roteiro.json --out capas/<id>.jpg` gera a
  capa 1080x1920 (tudo importante entre y=240 e 1680, recorte do grid 3:4). Gancho da capa = `linha` (branca, 2–5 palavras)
  + `destaque` (faixa rosa, 1–3 palavras) que abre uma lacuna de curiosidade SEM entregar a resposta (ex.: "O JOGO MAIS
  VENDIDO / NÃO É O GTA", "O CREEPER ERA / UM PORCO?!"). Nada de dado inventado. `image` = a imagem mais forte e legível
  do item que o gancho cita; `sub` = "+4 segredos…". Varie os ganchos entre capas. Ao agendar o vídeo, use
  `videoThumbnailUrl` = raw do GitHub de `games/capas/<id>.jpg` (no lugar de `videoCoverMilliseconds`).
- Nos itens, `"tag": "5º lugar"` (ou "Curiosidade 5"...), `"n": 5` e a fala começa com "Número cinco:", "Número quatro:"...
  e "E o número um:".
- **Itens** (3 a 5): `"tag": "Curiosidade 1"` (ou "Dica 1", "Top 1"...), `"n": 1`, `"title"` + `"key"`
  (a palavra-chave aparece em itálico dentro da caixa de seleção), `"image"`, `"icon"` (1 emoji),
  `"stat"`/`"stat_sub"` quando houver um número forte. (na contagem regressiva, a fala começa com "Número cinco:"...).
- **Final** (`"type": "cta"`): NADA de "comenta PALAVRA". Varie entre "Salva pra não esquecer", "Manda pro amigo que…"
  e "Segue o Clipe Milk pra mais…". O título da cena final é a chamada ("Salva e manda" + key "pro parça").
- Palavras entre `*asteriscos*` na fala ficam rosa na legenda. Use em 1 ou 2 palavras por cena, no máximo.
- `title` + `key` curtos (o título quebra em 2 linhas sozinho se passar da largura).
- **Só fatos conferidos** em pelo menos 2 fontes, anotadas em `post.fontes`. Na dúvida, corte o item.
- Números por extenso na fala ("dezessete milhões"): é assim que o dono vai ler.
- Preencha o bloco `"post"`: `titulo` (palavra-chave do jogo no começo + emoji + hashtag principal), `legenda`
  (lista curta dos itens + chamada para salvar/compartilhar/seguir + crédito das imagens), `hashtags` (5 a 8),
  `primeiro_comentario` (uma pergunta que puxe comentário), `marcar` e `fontes`.
- **Marcação:** só marque (`post.marcar`) streamers ou páginas citados no vídeo ou usados como referência do conteúdo.
  Para o @ de cada rede, use os perfis oficiais (a tabela de criadores do `PIPELINE.md` já tem os streamers de GTA).
  Se o perfil não estiver confirmado, escreva o nome sem @.

## 3. Imagens dos jogos (decisão do dono: usar material oficial)
```
python3 engine/steam.py busca "nome do jogo"
python3 engine/steam.py baixa <appid> midia/<slug-do-jogo> 10
```
Abra as imagens (contact sheet com ffmpeg + Read) e escolha uma por cena, combinando com o assunto.
Regras para reduzir risco de direitos autorais: só material oficial de imprensa (capas, screenshots e trailers
da Steam ou dos sites oficiais), sempre com a narração e a legenda por cima, e crédito na legenda
("📸 Imagens: <publisher> (material oficial)"). Nada de gameplay de outros criadores sem crédito e marcação.
Jogo fora da Steam: use o press kit oficial da publisher. Se não houver, monte a cena só com ícone e número
(cena sem `"image"` vira um cartão roxo).

## 4. Prévia sem voz + roteiro para o dono narrar
```
python3 engine/render.py roteiros/<id>.json --preview      # sai em games/out/<id>.previa.mp4
python3 engine/carousel.py roteiros/<id>.json             # sai em games/out/<id>_carrossel/
```
Confira 8 a 10 quadros (ffmpeg + Read) e todos os slides: nenhum texto cortado ou sobreposto.
Envie ao dono, na conversa:
1. o **texto para narrar**: as falas das cenas em sequência, sem asteriscos, com uma linha em branco entre as cenas;
2. dicas de gravação: lugar silencioso, celular a um palmo da boca, tudo de uma vez. Se errar, é só repetir a frase
   inteira (o sistema fica com a última tentativa);
3. o prazo: para temas quentes, o quanto antes; para atemporais, até 1 dia antes do horário agendado.
Antecipe-se: deixe sempre roteiros prontos para os próximos 2 ou 3 dias, para o dono gravar em lote.

## 5. Narração chegou → monta, confere e agenda (sem perguntar de novo)
```
python3 engine/narracao.py roteiros/<id>.json <audio-do-dono>
python3 engine/render.py roteiros/<id>.json --timing out/<id>.timing.json --voice out/<id>.voz.wav
python3 engine/carousel.py roteiros/<id>.json
```
- Leia a saída do `narracao.py`. Se mostrar "não reconhecidas", confira se o dono pulou ou trocou algo. Se ele mudou
  uma palavra, ajuste a fala no roteiro para bater com o que ele disse e rode de novo. Se pulou um item inteiro,
  peça a regravação daquela frase.
- **Gaguejadas no meio de uma palavra** (ex.: "Young Me… Maylay") o alinhamento não pega sozinho. Quando o dono apontar
  (ou quando uma palavra durar bem mais que o normal na transcrição), ache o trecho no áudio ORIGINAL: transcreva sem
  `initial_prompt` com tempo por palavra, olhe o envelope de volume em janelas de 30 ms e transcreva recortes curtos para
  confirmar o que é a tentativa ruim. Depois rode de novo com `--cortar "ini-fim,ini-fim"` (tempos do original, com o
  corte começando e terminando em pontos de volume baixo) e confira que a palavra voltou à duração normal.
- Se o dono trocar palavras do roteiro de um jeito natural, ajuste a fala do roteiro para bater com o que ele disse
  (a legenda acompanha a voz). Só peça regravação se ele pulou uma informação.
- Confira o vídeo final: duração de 30 a 60 s (`ffprobe`), quadros de cada cena, legenda batendo com a voz e
  volume integrado perto de -14 LUFS (`ffmpeg -af ebur128`).
- Copie para `games/videos/<id>.mp4` e `games/carrosseis/<id>/slide_XX.jpg`, faça commit e `git push origin HEAD:main`,
  e confira que `https://raw.githubusercontent.com/AngeloxMoreira/Clipemilk-videos/main/games/videos/<id>.mp4` responde 200.

## 6. Agendamento no Metricool (marca clipemilk, blogId `8456090`, fuso `America/Sao_Paulo`)
- Antes de agendar: `getScheduledPosts` dos próximos dias. **Pelo menos 2 h entre posts na mesma rede**,
  (os cortes de GTA estão pausados; veja o fim do arquivo).
- Horários: use `getBestTimeToPostByNetwork` (últimos 7 dias, por rede) e escolha o melhor horário livre.
  Temas quentes saem no mesmo dia, no próximo horário bom (no mínimo daqui a 30 min).
- **Vídeo = 3 posts separados**, um por rede, todos com `autoPublish: true` e `draft: false`:
  - Instagram: `providers [{"network":"instagram"}]`, `instagramData {"type":"REEL","showReelOnFeed":true,"isAiGenerated":false}`
    (+ `carouselTags` só para quem estiver em `post.marcar` com @ confirmado), `firstCommentText` = `post.primeiro_comentario`.
  - TikTok: `providers [{"network":"tiktok"}]`, `tiktokData {"title": <título>, "privacyOption":"PUBLIC_TO_EVERYONE","isAigc":false}`.
  - YouTube: `providers [{"network":"youtube"}]`, `youtubeData {"title": <título até 100 caracteres>, "type":"short","privacy":"public","madeForKids":false,"category":"GAMING","tags":[...],"isAiGeneratedContent":false}`.
  - `text` = legenda + hashtags. `media` = [URL raw do vídeo]. `videoCoverMilliseconds` = um momento do item mais forte.
  - IA = false: a voz é real e a arte é feita por código.
- **Carrossel = 2 posts** (o YouTube não aceita carrossel), em horário diferente do vídeo do dia:
  - Instagram: `instagramData {"type":"POST"}`, `media` = URLs raw dos slides em ordem.
  - TikTok (modo foto): `tiktokData {"title": ..., "privacyOption":"PUBLIC_TO_EVERYONE","photoCoverIndex":0}`, mesmas imagens.
- Depois de agendar: anote no `games/registro.csv` (data, id, tema, tipo, rede, horário, id do post no Metricool,
  status), faça commit e push. Termine com um resumo curto: o que saiu, quando e em quais redes.
- Erro do Metricool: confira se a URL abre e tente **uma vez** de novo. Se falhar outra vez, avise o dono. Nunca
  diga que agendou sem ter agendado.

## Ritmo
Meta do dono: **1 vídeo + 1 carrossel por dia**. Não existe execução automática se ninguém abrir a conversa,
então trabalhe adiantado: roteiros de 2 ou 3 dias prontos, prévias enviadas, e um aviso claro do que falta o dono gravar.
Conteúdo quente tem prioridade sobre o atemporal agendado (se precisar, mova o atemporal para outro dia).

## Cortes de GTA (rotina antiga, `PIPELINE.md`): PAUSADOS
**09/12/2026, decisão do dono:** os cortes de streamers estão pausados e o @clipemilk segue só com o conteúdo de games
desta skill. Os posts de cortes que já estavam agendados no Metricool viraram rascunho (`draft: true`, nada foi apagado),
e as tarefas agendadas "Clipe Milk: abastecer fila de cortes GTA VI", "Revisão diária Clipe Milk" e
"Clipe Milk: levantamento de GTA RP à noite" foram desativadas (não apagadas). Não reative nada disso nem publique
rascunhos de cortes sem o dono pedir. Não altere `pipeline/`, `videos/` da raiz, `previas/` da raiz nem `registro_clipes.csv`.
Antes de agendar, ignore os rascunhos de cortes no `getScheduledPosts`: eles não ocupam horário.
