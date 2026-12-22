# Morerixz: o canal novo (decisão do dono em 18/12/2026; vale acima do PIPELINE.md)

O canal que era o Clipe Milk virou **Morerixz**, com a identidade visual do dono. Ele continua com parte do conteúdo antigo e agora tem, principalmente, **cortes das lives do próprio dono**.

## Contas
- Metricool: mesma marca, blogId `8456090` (ainda com o nome "clipemilk"), fuso `America/Sao_Paulo`.
- Instagram **@morerixzz** · YouTube **@Morerixzz** · TikTok **@clipemilk** (o dono só pode trocar o @ depois de 15 dias; quando ele avisar, troque também a etiqueta do TikTok em `morerixz/morerixz_clips.py`, lista `NETWORKS`).
- Lives do dono: twitch.tv/morerixz · kick.com/morerixz · youtube.com/@Morerixzz.

## Lives e material
- Seg, qua e sex das 20h às 23h; às vezes domingo das 15h às 20h (domingo 20/12 sem live). Os horários podem mudar. Primeira live prevista: segunda 21/12.
- O dono grava cada live e deixa o arquivo numa pasta do PC dele. **Pasta: `C:\Users\Pichau\Videos\Lives Morerixz` no PC PICHAUP-IMLNH74**, conectada a sessões na nuvem pelo Remote Control. Os cortes saem **do arquivo original do OBS** (MP4 1080p60), não do VOD da Twitch (pedido do dono em 21/12, por qualidade).
- Fluxo (testado em 21/12): no PC, extrair um áudio leve (ogg mono 16 kHz) e mandar pela branch `trabalho-live` do repositório; transcrever na nuvem e escolher os momentos; renderizar **no PC** com `PYTHONUTF8=1 python _ferramentas/morerixz/morerixz_clips.py <live.mp4> clips.json <saida>` (o PC tem ffmpeg, Python 3.8, pillow e numpy; `_ferramentas` é um clone esparso do repositório, use `git add --sparse`); depois mandar os mp4 pela `trabalho-live` para enviar ao dono. Sem `PYTHONUTF8=1` os acentos dos títulos quebram.
- Ele joga vários jogos (GTA, LoL, CS2, Minecraft e outros).

## O que sai por dia
| Conteúdo | Quantidade | Aprovação |
|---|---|---|
| Cortes das lives do dono | **2 por dia em dia de live**, **3 por dia em dia sem live** | dono aprova antes |
| Cortes de GTA VI/RP de outros streamers (fluxo do PIPELINE.md, formato híbrido) | **3 por semana** enquanto o dono não estiver fazendo lives (decisão de 18/12); depois, de vez em quando | dono aprova antes |
| Curiosidades/tops de games (skill `clipemilk-games`) | **1 por semana** | dono aprova antes |

## Estoque de cortes das lives do dono
- Cada live rende **cerca de 5 cortes**, que entram num estoque (`morerixz/estoque.csv`). Os cortes prontos e ainda não agendados ficam em `morerixz/estoque/`.
- Estoque inicial (18/12): 15 cortes de LoL da live do Gordox em que o dono aparece como "Bolo de Teta". 8 agendados de 19 a 21/12; 7 de reserva para completar dias com poucos cortes, intercalados com outros jogos.
- Todo dia saem 2 ou 3 cortes do estoque, **misturando os jogos**: os cortes de uma live se espalham pela semana, nunca 2 posts seguidos do mesmo jogo na mesma rede (inclusive na virada do dia), e quando o mesmo jogo aparece em mais de uma live na semana, equilibre a quantidade.
- Escolha dos momentos: os mais engraçados e legais, risadas, zoeira com convidados, jogadas boas e reações fortes. Sem dados pessoais e sem falas sobre patrocínio ou doações.

## Aprovação e horários
- **Nada é publicado sem o ok do dono.**
- Prévias todo dia por volta das **23h30**: em dia de live, logo depois da live, já com os cortes novos; nos outros dias, no mesmo horário, com o que estiver na fila (GTA de outros e curiosidade da semana).
- Depois do ok: um agendamento por rede (Instagram REEL, TikTok, YouTube short), nos horários de pico da tabela "Grade de publicação por rede" do PIPELINE.md, com pelo menos 2 h entre posts na mesma rede.

## Visual aprovado (18/12/2026)
Exemplo: `morerixz/exemplo/modelo_aprovado_2026-12-18.mp4`. Gerador: `morerixz/morerixz_clips.py` (fontes e imagens em `morerixz/assets/`; ajuste `BRAND` no topo do script para `morerixz/assets`).
- 1080x1920, 30 fps, H.264 + AAC 48 kHz, até 60 s.
- Fundo: o próprio vídeo desfocado com um tom roxo por cima.
- Topo: painel escuro inclinado com borda amarela (igual ao banner), "CORTES DA LIVE" em amarelo e o título em Bungee branco com sombra rosa (até 3 linhas).
- Meio: vídeo inteiro 1080x608, entre duas faixas amarelas.
- **Padrão para as lives do dono: câmera ampliada** (aprovado em 21/12). Cada corte leva `"cam": [x,y,w,h]`, o recorte da facecam na gravação, e fica: jogo 1080x608 no meio-alto e a câmera 1080x610 embaixo, entre faixas amarelas. Na cena de LoL do OBS: `"cam": [40, 830, 443, 250]`. Se a cena do OBS mudar, confira a prévia (`--still`) e ajuste o recorte. Sem `cam`, o layout é o original (para lives de outras pessoas).
- Embaixo: foto do dono num círculo amarelo, "MORERIXZ", etiqueta animada que passa pelas 5 redes a cada 2 s (Instagram, TikTok, Twitch, Kick, YouTube, cada uma com a sua cor e o seu @, sem logotipos) e "● LIVE SEG · QUA · SEX · 20H" (`LIVE_SCHEDULE` no script; atualize quando a programação mudar).
- Cores do banner: amarelo `#FFCE32`, rosa `#FF2D87`, ciano `#3EE8FF`, fundo `#0C0A17`, roxo `#330C53`.
- **Legenda palavra por palavra em todo corte** (aprovada em 21/12): campo `words` no clips.json, com os tempos de cada palavra relativos ao corte. Transcreva os trechos com faster-whisper **large-v3** (o small erra nomes de campeões), com initial_prompt citando os campeões e termos do jogo, e revise nomes estranhos antes de renderizar. Grupos de até 3 palavras, a palavra falada em amarelo, sobre o peito na área da câmera.
- **Palavrões com PIIII** (pedido do dono em 22/12): xingamentos, ofensas e termos que as plataformas punem ficam no vídeo, mas com um PIIII de 1 kHz no lugar da fala, e aparecem mascarados em rosa na legenda ("P****"). É automático pela lista de `morerixz/censura.py`, usado pelos dois geradores; amplie a lista quando aparecer um termo novo. Não use palavrão no título, na capa nem no nome do capítulo.
- **Título = frase que o dono realmente fala no corte** (aprovado em 21/12), em até 2 linhas, ex.: "NÃO É NEM BRONZE...\nÉ MADEIRA NO PAPELÃO". Nunca um título com uma fala que não aparece no corte.
- Os cortes das lives do dono são conteúdo original dele: não precisam do formato híbrido com narração.

## Vídeo longo no YouTube (teste de 22/12)
- Ideia do dono: cada partida boa (principalmente de LoL) vira um vídeo horizontal de uns 10 a 12 min com os melhores momentos. Nem toda partida: só as que têm história. Sugestão: 1 a 2 por semana.
- Gerador: `morerixz/morerixz_longo.py`. **Entrega em 2560x1440 a 60 fps** (`"resolucao": 1440`, decisão do dono em 22/12): a edição é feita em 1080p, igual à gravação, e ampliada só no fim, porque o YouTube comprime melhor vídeos de 1440p. Abertura com o melhor momento e o título, faixa "VOLTANDO PRO COMEÇO...", trechos em ordem com cortes secos, câmera 2x no canto nas reações (`zoom`), **legenda só nas cenas de emoção** (gritos, reações, frases fortes: chave `legenda`; decisão do dono em 22/12, sem legenda contínua no vídeo longo), tela final "SE INSCREVE!", `capitulos.txt` para a descrição e capa 1280x720 (`--capa T`).
- Fluxo: escolher os trechos pela transcrição e pelos picos de som da live, transcrever os trechos com large-v3 (palavras em tempo da live), renderizar no PC a partir do arquivo original.

- **Entrega do vídeo longo** (pedido de 22/12): só depois do aval do dono, salvar o vídeo final numa pasta do PC que ele vai criar (**caminho: PENDENTE**; no vídeo de 22/12 o dono mandou a capa direto no chat). O arquivo chegando nessa pasta aciona outro chat do dono, que confere o vídeo e cria o banner (capa) para o YouTube. Copie primeiro com um nome temporário (`.part`) e renomeie para `.mp4` só no fim, para o outro chat não pegar um arquivo pela metade.

- **Primeiro vídeo longo publicado:** "JOGUEI COM 4 BOTS... ATÉ ELES LIGAREM O MONITOR | League of Legends", agendado no Metricool para 22/12 às 21h (id 481472725), com a capa feita pelo dono (`morerixz/capas/2026-12-22_joguei_com_4_bots.jpg`).
- **Limite do Metricool para YouTube: 500 MB.** O render em CRF dá uns 900 MB em 11 min de 1440p. Para caber, comprima na placa de vídeo do PC (RTX 5060, `h264_nvenc -preset p7 -tune hq -rc vbr -multipass fullres -b:v 5600k -maxrate 9000k`, áudio copiado): uns 4 min para 11 min de vídeo, cerca de 470 MB, qualidade boa nas lutas. Opção mais lenta: `"kbps": 5600` no roteiro (duas passadas no processador).
- **Link do vídeo para o Metricool:** arquivos acima de 100 MB não passam pelo GitHub normal. Use um Release do GitHub (até 2 GB): `enviar_release.py <arquivo> <tag> <nome>` na pasta de trabalho do PC sobe o arquivo com o login do GitHub já salvo no PC e imprime o link público. O Metricool copia o vídeo na hora do agendamento; depois, o Release pode ser apagado (`apagar_release.py <tag>`). Teste o link com um download parcial (GET), não com HEAD (dá 401).
- **Capítulos:** começam em 0:00 e cada um dura pelo menos 10 s, senão o YouTube não mostra nenhum. O gerador já arredonda e junta capítulos curtos.
- Comandos no PC têm limite de 10 min: renderize em partes com `--max N` (retoma de onde parou).

## Crédito de convidados
- Cortes de lives de outras pessoas em que o dono aparece levam o crédito do dono da live. Gordox: Instagram **@gordox** (com carouselTags); no TikTok e no YouTube, só o nome "Gordox" (perfil não confirmado). Tag do topo do vídeo: "LIVE COM O GORDOX".
- Legenda: gancho de 1 linha + "🎥 Créditos: <@ ou nome> · live completa no canal do Gordox" + chamada da live do dono + hashtags (#leagueoflegends #lolbrasil #gordox #morerixz #humor).
