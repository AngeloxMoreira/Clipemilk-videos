# Morerixz: o canal novo (decisão do dono em 18/12/2026; vale acima do PIPELINE.md)

O canal que era o Clipe Milk virou **Morerixz**, com a identidade visual do dono. Ele continua com parte do conteúdo antigo e agora tem, principalmente, **cortes das lives do próprio dono**.

## Contas
- Metricool: mesma marca, blogId `8456090` (ainda com o nome "clipemilk"), fuso `America/Sao_Paulo`.
- Instagram **@morerixzz** · YouTube **@Morerixzz** · TikTok **@clipemilk** (o dono só pode trocar o @ depois de 15 dias; quando ele avisar, troque também a etiqueta do TikTok em `morerixz/morerixz_clips.py`, lista `NETWORKS`).
- Lives do dono: twitch.tv/morerixz · kick.com/morerixz · youtube.com/@Morerixzz.

## Lives e material
- Seg, qua e sex das 20h às 23h; às vezes domingo das 15h às 20h (domingo 20/12 sem live). Os horários podem mudar. Primeira live prevista: segunda 21/12.
- O dono grava cada live e deixa o arquivo numa pasta do PC dele. O acesso é pelo app Claude para desktop ("Adicionar pasta"). **Pasta: `C:\Users\Pichau\Videos\Lives Morerixz` no PC PICHAUP-IMLNH74** (conectada em 21/12; o PC não tem ffmpeg). Os cortes são feitos a partir da gravação da Twitch (twitch.tv/morerixz, já liberada na rede); o arquivo na pasta serve de sinal de que a live acabou e de reserva. OBS gravando em MKV.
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
- Embaixo: foto do dono num círculo amarelo, "MORERIXZ", etiqueta animada que passa pelas 5 redes a cada 2 s (Instagram, TikTok, Twitch, Kick, YouTube, cada uma com a sua cor e o seu @, sem logotipos) e "● LIVE SEG · QUA · SEX · 20H" (`LIVE_SCHEDULE` no script; atualize quando a programação mudar).
- Cores do banner: amarelo `#FFCE32`, rosa `#FF2D87`, ciano `#3EE8FF`, fundo `#0C0A17`, roxo `#330C53`.
- Os cortes das lives do dono são conteúdo original dele: não precisam do formato híbrido com narração.

## Crédito de convidados
- Cortes de lives de outras pessoas em que o dono aparece levam o crédito do dono da live. Gordox: Instagram **@gordox** (com carouselTags); no TikTok e no YouTube, só o nome "Gordox" (perfil não confirmado). Tag do topo do vídeo: "LIVE COM O GORDOX".
- Legenda: gancho de 1 linha + "🎥 Créditos: <@ ou nome> · live completa no canal do Gordox" + chamada da live do dono + hashtags (#leagueoflegends #lolbrasil #gordox #morerixz #humor).
