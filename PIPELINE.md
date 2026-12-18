# Clipe Milk: processo diário de cortes (GTA VI)

> **18/12/2026: o canal virou Morerixz.** Leia primeiro o `MORERIXZ.md`, que vale acima deste manual (quantidades, aprovação, visual e cortes das lives do dono). Este manual continua valendo para os cortes de GTA de outros streamers.

Manual que a tarefa agendada segue. Cada execução começa do zero: clone este repositório, siga os passos e faça push no fim.

## FORMATO HÍBRIDO (decisão do dono em 09/12/2026, 11:19; vale acima de TODAS as seções abaixo sobre formato, narração, aprovação e publicação)
O corte puro de live acabou (o Instagram marca como não original). Todo vídeo novo é **gancho curto da live + arte animada própria + narração com a voz real do dono**. Exemplo aprovado e publicado: `videos/2026-12-09_20h_paulinho_tigre_narrado.mp4` (spec `pipeline/exemplo_hibrido_tigre.json`).
1. **Pesquisa:** as lives/clipes das fontes permitidas continuam sendo a base (mesmas regras de fonte, crédito, nota viral, sem sensual no IG, 1 por criador por dia, nunca 2 seguidos do mesmo streamer).
2. **Gancho:** **4 s** do auge da live (rosto do streamer + jogo), no layout vertical do `render_clip.py` (sem cartão nem faixa; pode ter legenda curta). Sem palavrão no trecho.
3. **Arte:** `pipeline/make_story.py` (texto animado nas cores do Clipe Milk, rodapé "Baseado na live de X · fonte"). Só fatos que aparecem na live; nada inventado. Palavras entre `*asteriscos*` ficam amarelas.
4. **Duração total: 30 s ou mais.** Roteiro de 75 a 85 palavras (~27 s de fala): começa explicando o contexto ("Calma que eu te explico…", varie a abertura), conta o que a live não mostra em 4 s, fecha com pergunta para comentar + "segue o Clipe Milk pra mais histórias das lives de GTA". Sem palavrão, sem patrocínio, sem falar de terceiros.
5. **Prévia:** `pipeline/make_hybrid.py corte.mp4 <início> 4 arte.mp4 previa.mp4` (flash branco entre live e arte; sai em yuv420p, que toca no celular). A prévia + o roteiro vão para o dono **na conversa**. A tarefa diária produz a prévia e o roteiro, sobe em `previas/` e registra; **não agenda nada sem a narração.**
6. **Narração chegou → monta e agenda direto, sem perguntar** (autorização permanente do dono, 09/12): transcreva com `words.py small narr.mp4`, ponha `"start"` de cada cena no tempo da palavra (+0,2 s), áudio com `adelay=200|200,highpass=f=80,loudnorm=I=-14:TP=-1.5:LRA=11`, renderize com `"audio"` no spec, junte com `make_hybrid.py`, suba em `videos/` e crie os posts com **`draft: false`** nos horários da grade. Capa (`videoCoverMilliseconds`) na cena do auge. Marcação de IA `false` (voz real do dono; a arte é feita por código).
7. A seção "Aprovação do dono antes de publicar (07/12)" e as aberturas genéricas ficam **substituídas** por este fluxo.
8. Repositório renomeado para `AngeloxMoreira/Clipemilk-videos`; a URL antiga `.../clipemilk-videos/main/videos/...` continua funcionando (redirecionamento).

## Contas e IDs
- Metricool: marca "clipemilk", blogId `8456090`, fuso `America/Sao_Paulo`. Redes: YouTube (Shorts), Instagram (Reels), TikTok.
- Vídeos ficam em `videos/` e são servidos por `https://raw.githubusercontent.com/AngeloxMoreira/clipemilk-videos/main/videos/<arquivo>.mp4`. O Metricool copia o vídeo no momento do agendamento.
- Registro: `registro_clipes.csv`. Toda live usada e todo trecho já cortado ficam aqui. Nunca repita um trecho.

## Fontes permitidas (GTA VI + GTA RP, sempre com crédito)
| Criador | Onde baixar | Crédito no texto | Hashtag | Grupo |
|---|---|---|---|---|
| Alanzoka | twitch.tv/alanzoka | `🎥 Live do @alanzoka` | #Alanzoka | Fixos |
| Paulinho o Loko | **kick.com/paulinholokobr** (desde 01/12: é onde ficam as lives de GTA VI; a Twitch dele quase não tem GTA VI). Liste com `yt-dlp --flat-playlist` e use a URL que ele devolve (a `video.uuid` da API não funciona) | `🎥 Live do Paulinho o Loko` | #PaulinhoOLoko | Fixos |
| Bistecone | **kick.com/bistecone** (desde 01/12: as lives de GTA VI DIA 01 a FINAL estão lá) e twitch.tv/bisteconee (só 2 lives de GTA VI) | `🎥 Live do Bistecone` | #Bistecone | Fixos |
| Coringa (LOUD Coringa) | kick.com/coringa | `🎥 Live do Coringa` | #Coringa | Fixos |
| Facada (João Noschang, LOUD) | twitch.tv/facada (GTA VI e GTA V RP) | `🎥 Live do Facada` | #Facada | Novos (a partir de 08/12 20h) |
| Super Xandão | kick.com/superxandao | `🎥 Live do Super Xandão` | #SuperXandao | Novos — **pausado em 01/12** (sem GTA desde 18/11; volta se voltar a jogar) |
| gabepeixe | kick.com/gabepeixe | `🎥 Live do Gabepeixe` | #Gabepeixe | Novos (desde 01/12) |
| Piuzinho | kick.com/piuzinho | `🎥 Live do Piuzinho` | #Piuzinho | Novos (desde 01/12) |
| TcK10 | kick.com/tck10 | `🎥 Live do TcK10` | #TcK10 | Novos (desde 01/12) |
| Davy Jones | kick.com/davyjones (confirmado pelo dono em 01/12: é o Davy Jones do GameplayRJ) | `🎥 Live do Davy Jones` | #DavyJones | Novos (desde 01/12) |
| Cellbit | **só clipes públicos da Twitch** (twitch.tv/cellbit/clips): as gravações das lives são só para inscritos | `🎥 Live do Cellbit` | #Cellbit | Novos (a partir de 08/12 20h) |
| Samira Close | **só clipes públicos da Twitch** (twitch.tv/samiraclose/clips): as gravações das lives são só para inscritos | `🎥 Live da Samira Close` | #SamiraClose | Novos (a partir de 08/12 20h) |

**Fora da lista (não tente contornar):**
- GameAssado e Galego Pururuca: retirados pelo dono em 30/11/2026 (audiência irrelevante por enquanto).
- Gravações completas do Cellbit e da Samira Close: só para inscritos. Não use cookies nem login; use só os clipes públicos (veja abaixo).
- Davy Jones, Lipão Gamer, Games EduUu, Skorpion Gamer, GamerCosta, MaxMRM: não foram achadas lives na Twitch ou na Kick (só YouTube, que bloqueia o download daqui).
- JonVlogs: o canal kick.com/jonvlogs só tem IRL, sem GTA.
- Se algum desses aparecer com lives públicas de GTA na Twitch ou na Kick, avise o dono antes de usar.

## Quem ainda joga GTA (levantamento de 05/12/2026)
- Com GTA VI nas últimas 48 h: só **Paulinho** (03/12) e **Davy Jones** (03 e 04/12; sem live no fim de semana).
- Saíram do GTA: Alanzoka (Thief/Arkheron desde 03/12), gabepeixe (viagem ao Japão, IRL), Coringa (Valorant/Just Chatting), Piuzinho (DDTank desde 28/11), TcK10 (Valorant), Bistecone (sem live desde 28/11).
- Facada, Cellbit e Samira Close entram a partir de 08/12 20h (RP e clipes públicos): a partir daí são a principal fonte nova.
- **Levantamento de 06/12:** ninguém dos Fixos nem gabepeixe/Piuzinho/TcK10 fez live de GTA desde 04/12 (Paulinho: última 03/12; Coringa: Valorant/Just Chatting; Bistecone: sem live desde 29/11; gabepeixe no Japão; Piuzinho no DDTank; TcK10 no Valorant; Facada sem GTA). **Cellbit segue jogando GTA VI todo dia** (clipes públicos novos de 29/11 a 06/12, ~40 por semana): é a melhor fonte fresca a partir de 08/12 20h. Samira Close: só 1 clipe de GTA VI no mês. Coringa não tem nenhuma live de **GTA RP** na Kick: a vaga "Coringa RP" da programação não tem fonte.
- A API de clipes da Kick (`kick.com/api/v2/channels/<canal>/clips`) responde 429 "Request blocked by security policy": não use (sem contornar).
- Repositório renomeado no GitHub para `AngeloxMoreira/Clipemilk-videos` (a URL antiga redireciona; o raw.githubusercontent com o nome antigo respondeu 200 em 05/12). **Em 09/12 o raw com o nome antigo deu 404 para arquivos novos: use sempre `https://raw.githubusercontent.com/AngeloxMoreira/Clipemilk-videos/main/videos/<arquivo>`** (respondeu 200). O clone local pode ficar em HEAD solto: faça push com `git push origin HEAD:main`.

## Programação 07 a 10/12/2026 (aprovada pelo dono em 01/12; siga os criadores de cada vaga)
Em cada dia cabe **1 corte sensual** (regra da liberação de 01/12): se a live de um criador do dia tiver um momento sensual forte, ele pode ocupar o V1. O tema é a sugestão. Se a live mais recente do mesmo criador tiver um momento melhor (nota viral maior), troque o tema e mantenha o criador e o horário.
- **07/12 (seg):** V1 Alanzoka (sensual: Mandy no quarto, clipe público "aaaa" de 17 mil views; se preferir algo fresco, a reação ao final sem spoiler) · V2 Davy Jones (patch novo / exploração) · V3 Paulinho (desfecho do save perdido: conseguiu recuperar?).
  - *Execução de 05/12:* Alanzoka ("aaaa" teve nota 15) e Davy Jones sem material com nota 18. Entrou só a sucuri do Paulinho, como V1 (IG 10h · TT 18h · YT 16h). V2 e V3 de 07/12 ficaram abertas para a próxima execução.
  - *Execução de 06/12:* sem live nova de GTA de nenhum criador permitido antes de 08/12 20h. V2/V3 de 07/12 continuam abertas (nada com nota 18 no acervo de Alanzoka e Davy Jones).
- **08/12 (ter):** V1 Gabepeixe ("GTA 6 tem finais diferentes?", live de 29/11 em 6:00, sem spoiler) · V2 Bistecone (bug preso na grade, live "O GRANDE FINALE" em 2:14) · V3 Coringa **RP** (#GTARP #GTAV).
  - *Execução de 06/12:* "finais diferentes" do Gabepeixe e "preso na grade" do Bistecone tiveram nota < 18 (só conversa). Entrou **Bistecone capotou** (DIA 06, nota 20) como V2 (IG 18h · TT 18h · YT 14h). V1 e V3 abertas (Coringa não tem live de RP).
- **09/12 (qua):** V1 Alanzoka (segredo/easter egg pós-final) · V2 Piuzinho (susto "é a loucura", live "RUSHANDO" em 2:40) · V3 Paulinho (polícia/perseguição da live mais recente).
  - *Execução de 06/12:* Alanzoka sem material com nota 18; o V1 foi para o **Cellbit** (próximo Novo da rotação, já liberado depois de 08/12 20h): "monstro pulou no carro", clipe de 06/12, nota 23 (IG 10h · TT 10h · YT 16h). Susto do Piuzinho descartado (cenas de sexo ao fundo). V2 e V3 abertas.
- **10/12 (qui):** V1 Bistecone (pós-final: segredo ou 100%) · V2 Davy Jones (momento da live mais recente) · V3 Coringa **RP**.
  - *Execução de 08/12 (2 por dia, rascunhos):* 10/12 V2 = **Paulinho** NPC que não largava (live de 07/12, nota 20; IG 12h · TT 18h · YT 10h): Davy Jones de 07/12 sem nada com nota 18. 11/12 V1 e V2 ficaram abertas (nenhuma outra live fresca de GTA com nota 18) e 08/12 YT 16h (V1) também.
  - *Execução de 07/12 (grade de 2 por dia, rascunhos):* 09/12 V2 = **Facada** patinete (clipe de 27/11, nota 20; IG 12h · TT 18h · YT 16h; no YouTube o monstro do Cellbit passou para 14h, para não ter Cellbit seguido na virada para 10/12). 10/12 V1 = **Cellbit** orca (clipe de 02/12, nota 20; IG 10h · TT 10h · YT 16h): Bistecone sem live nova. 08/12 V1 e 10/12 V2 continuam abertas (Davy Jones ao vivo em 07/12 só com colecionáveis; Piuzinho sem nada com nota 18; Cellbit/Facada/Samira só depois de 08/12 20h). 07/12 V2 não preenchida (TT 10h já tinha passado e não daria tempo da aprovação do dono).

## Execução de 09/12/2026 (grade de 2 por dia, rascunhos)
- **11/12 (sex):** V1 = **Samira Close** detonou o carro na fuga (clipe de 23/11, nota 22; IG 10h · TT 10h · YT 16h) · V2 = **Gaules** caminhonete decolou (clipe de 08/12, nota 19; IG 12h · TT 12h · YT 10h). Nenhum Fixo com material de nota 18 (Paulinho 08/12 calmo; os outros Fixos fora do GTA), por isso 2 Novos.
- **12/12 (sáb):** V1 e V2 abertas. Reserva: Samira "asdqwdqdwq" (nota ~20), mas Samira em dias seguidos e no YouTube ela fecharia 11/12 16h e abriria 12/12 16h (seguidos) se o V2 das 10h ficar vazio. Prefira a live do Paulinho de 09/12 à noite ou RP da noite.

## Cortes sensuais mais vistos no mês (levantamento de 01/12, clipes públicos da Twitch)
- Alanzoka "que isso mandy?" (65 mil views) → usado em 02/12. Alanzoka "MEU DEUS O BAGOS" (16 mil, nudez masculina) → usado censurado em 03/12.
- Reserva: Alanzoka "aaaa" (Mandy no quarto, 17 mil, https://www.twitch.tv/alanzoka/clip/InnocentEndearingMarrowTwitchRPG-GWOjKVk3ZLMOqDtb), Alanzoka "QUE ISSO ROCKSTAR" (senhora de biquíni, 9 mil), Bistecone "mendy deixou o bisteca doido" (Kick). **Não usar:** Alanzoka "secsu", "wow" e "Rockstar ?" (ato sexual/bordel), Bistecone "bistecone fiel" (mulher nua andando a cena toda).

## Grade de publicação por rede (desde 30/11/2026)
Cada vídeo vira **3 agendamentos separados** (um `createScheduledPost` por rede, com `providers` só daquela rede), cada um no horário de pico daquela rede. Fonte: `getBestTimeToPostByNetwork` (01–07/12), com os 3 melhores horários do dia e **pelo menos 2 h entre um vídeo e outro** na mesma rede. **V1 é o clipe mais forte do dia**, V2 o segundo e V3 o terceiro.

| Dia | Instagram V1/V2/V3 | TikTok V1/V2/V3 | YouTube V1/V2/V3 |
|---|---|---|---|
| Seg | 10h / 12h / 18h | 18h / 10h / 12h | 16h / 14h / 10h |
| Ter | 10h / 18h / 12h | 10h / 18h / 12h | 16h / 14h / 10h |
| Qua | 10h / 12h / 18h | 10h / 18h / 12h | 16h / 14h / 10h |
| Qui | 10h / 12h / 18h | 10h / 18h / 12h | 16h / 10h / 14h |
| Sex | 10h / 12h / 17h | 10h / 12h / 18h | 16h / 10h / 14h |
| Sáb | 10h / 12h / 18h | 10h / 12h / 18h | 16h / 10h / 12h |
| Dom | 10h / 12h / 18h | 10h / 12h / 18h | 16h / 18h / 10h |

Regras da grade:
- **No máximo 1 vídeo por criador por dia** (nunca repita criador no mesmo dia).
- **Nunca 2 vídeos seguidos do mesmo streamer na mesma rede** (regra do dono, 02/12/2026). Em cada rede, olhe os posts em **ordem de horário**, inclusive na **virada do dia**: o último vídeo de um dia e o primeiro do dia seguinte têm que ser de streamers diferentes. Ex.: se o TikTok fecha o dia 03 às 18h com Coringa, o TikTok do dia 04 não pode abrir às 10h com Coringa. Atenção: a ordem V1/V2/V3 muda por rede (no TikTok de segunda o V1 é às 18h; no YouTube o V1 é às 16h), então confira rede por rede.
  - **Como resolver um conflito:** troque o horário de V2 e V3 entre si naquela rede e naquele dia (o V1 continua no horário nobre). Se não resolver, troque o criador da vaga. Nunca quebre as 2 h mínimas entre vídeos.
  - **Antes de encerrar a rotina**, monte a sequência de cada rede desde o último post já publicado até o fim da fila e confirme que não há o mesmo streamer em dois posts consecutivos.
- Se um dia já tiver vídeos, descubra quais posições (V1/V2/V3) estão livres em cada rede e preencha só essas.
- A cada 2 a 4 semanas, rode de novo `getBestTimeToPostByNetwork` (e use o relatório de desempenho) para atualizar a grade.
- Textos: o mesmo texto do post nas 3 redes. No TikTok, `tiktokData.title` é obrigatório; no YouTube, `youtubeData` completo; no Instagram, `instagramData` `REEL`.

## Marcação dos criadores (obrigatória em todo post, desde 01/12/2026)
Cada rede recebe a marcação do perfil do criador **naquela rede** + o link da live. Linha de crédito na legenda, no lugar do antigo "🎥 Live do ...":
`🎥 Créditos: <@ da rede> · live completa em <canal da live>`
No Instagram, marque também a conta do criador no vídeo: `instagramData.carouselTags = {"0":[{"username":"<instagram sem @>","x":0.5,"y":0.5}]}`.

| Criador | Instagram | TikTok | YouTube | Live |
|---|---|---|---|---|
| Alanzoka | @alanzoka | alanzoka (sem @: perfil não confirmado) | @alanzoka | twitch.tv/alanzoka |
| Paulinho o Loko | @paulinhooloko | Paulinho o Loko (sem @) | @PaulinhoLOKOoficial | kick.com/paulinholokobr |
| Bistecone | @bistecone_ | @bistecone1 | @bisteconeee | kick.com/bistecone |
| Coringa | @coringa | @loud_coringa | @LOUDCoringa | kick.com/coringa |
| Gabepeixe | @gabepeixe | @gabepeixes2 | @gabepeixe | kick.com/gabepeixe |
| Piuzinho | @piuzinholl | @piuzinhooll | @piuzinho | kick.com/piuzinho |
| Davy Jones | @odavyjones | Davy Jones (sem @) | @Gameplayrj | kick.com/davyjones |
| TcK10 | @tck10_ | @tck10_ | @TcK10 | kick.com/tck10 |
| Cellbit | @cellbitos | @cellbitlives | @CellbitLives | twitch.tv/cellbit |
| Samira Close | @samiraclose | Samira Close (sem @) | @SamiraClose | twitch.tv/samiraclose |
| Facada | Facada (sem @) | Facada (sem @) | Facada (sem @) | twitch.tv/facada |
| Super Xandão (pausado) | @oficialsuperxandao | Super Xandão (sem @) | @SUPERXANDAO | kick.com/superxandao |

Fonte dos @: perfis que os próprios criadores colocaram na Kick, conferidos em 01/12. "Sem @" = perfil oficial não confirmado: escreva o nome sem @ (para não marcar a pessoa errada) e, se confirmar o perfil, atualize esta tabela. Não use carouselTags para quem está sem @.

## Divisão dos criadores (rotação definida em 01/12/2026)
- **Todo dia: 2 Fixos + 1 Novo** (vale já para as vagas abertas a partir de 05/12), sempre 3 criadores diferentes.
- **Fixos (Alanzoka, Paulinho o Loko, Bistecone, Coringa): cada um tem pelo menos 1 corte a cada 2 dias.** Com 2 vagas por dia, isso fecha certinho.
- **Novos: a 3ª vaga do dia gira entre eles.** Ordem de prioridade (audiência + GTA recente): 1) gabepeixe, 2) Piuzinho, 3) Davy Jones, 4) Cellbit (só clipes públicos), 5) Facada (fonte principal de RP), 6) TcK10, 7) Samira Close (só clipes públicos). Super Xandão está pausado.
  - **Trio ativo:** os 3 primeiros da lista que tiverem GTA nas últimas 48 h. Cada um do trio ganha **1 corte a cada 3 dias**. Os outros ficam de reserva e entram quando alguém do trio ou um Fixo não tiver material bom.
  - Quando um streamer zerar o GTA VI e mudar de jogo, ele sai do trio até voltar ao GTA (VI ou RP).
- Antes de cada execução, confira no `registro_clipes.csv` a data do último corte de cada criador e dê prioridade a quem estiver mais atrasado na frequência.
- **Proporção GTA VI x GTA RP (a partir de 08/12): 1 de RP para cada 3 de GTA VI** (sem esse limite quando faltar GTA VI fresco com nota 18 ou mais; ver "Metas de monetização", item 5) (cerca de 5 por semana). RP pode vir de qualquer criador da lista (Facada é a fonte principal). Confira o jogo nos capítulos da Twitch ("Grand Theft Auto V") ou no título da live na Kick.
- Em post de **GTA RP**, não diga "GTA 6" no título. Use `#GTARP #GTAV` no lugar de `#GTA6 #GTAVI` e cite o servidor se aparecer na live.
- **Como usar os clipes públicos (Cellbit e Samira Close):** liste com `yt-dlp --flat-playlist --print "%(id)s|%(webpage_url)s" "https://www.twitch.tv/<canal>/clips?filter=clips&range=7d"` (ou `range=30d`). Confira com `yt-dlp --skip-download --print "%(title)s|%(duration)s|%(categories)s|%(upload_date)s" <url>` e use só os de "Grand Theft Auto VI" (ou "Grand Theft Auto V", contando como RP). Baixe com `yt-dlp -f b -o arquivo.mp4 <url>` (1080p). Esses clipes têm de 5 a 60 s: aceite a partir de **15 s**, sem cortar o começo da reação. Ignore clipes marcados como #publi e clipes de outros jogos ou de react. Mapeie a facecam num quadro antes de renderizar.

**Rodízio:** alterne os criadores dia a dia (não repita o mesmo criador em dias seguidos se houver material bom de outro).

**Prioridade do dono (30/11/2026):**
- Comece pelas **primeiras lives de GTA VI** do Paulinho o Loko, do Coringa e do Bistecone, principalmente o **primeiro dia**.
- Momentos procurados: **sustos**, quando eles **acham alguém** (NPC, personagem, bicho), **easter eggs** e quando ficam **espantados com o jogo** (gráfico, detalhe, tamanho do mapa).
- Clipes medianos são aceitos se tiverem **potencial de viralização** e respeitarem as regras de conteúdo. Não deixe horário vago por perfeccionismo; só descarte o que for fraco de verdade ou proibido.

- Listar VODs da Twitch: `yt-dlp --flat-playlist --print "%(id)s | %(title)s | %(duration)s" "https://www.twitch.tv/<canal>/videos?filter=archives&sort=time"`
- Confirmar o jogo (Twitch): `yt-dlp --skip-download --print "%(chapters)s" https://www.twitch.tv/videos/<id>` e usar só os trechos de "Grand Theft Auto VI".
- Listar VODs da Kick: `yt-dlp --flat-playlist --print "%(id)s | %(title)s" "https://kick.com/coringa/videos"`. Abra cada um pela URL `https://kick.com/coringa/videos/<id>`. A Kick não tem formato só de áudio. **Não use `yt-dlp -f 160p` para baixar o arquivo inteiro: o áudio vem corrompido.** Use `yt-dlp -g -f 160p` para pegar a playlist e rode `fetch_range.py URL pl160.m3u8 0 99999 v160.mp4` (leva ~2 min para 10 h). Depois extraia o áudio com ffmpeg. Para os trechos, use `yt-dlp -g -f 1080p60` + `fetch_range.py` (o script baixa os segmentos com curl).
- Não use User-Agent falso nem outras formas de burlar bloqueios. Se uma fonte bloquear, pule para outro criador e avise.

## Ferramentas
`pip install --break-system-packages yt-dlp faster-whisper` (ffmpeg já existe). Scripts em `pipeline/`:
- `loudness.py`: volume por segundo (gera `loud.npy`). Os picos são calculados contra a mediana de 5 min. Atenção: na prática o script não ignora os mutes da Twitch (aparecem picos de +80 a +120 dB falsos); descarte picos perto de trechos < -55 dB.
- `scan_transcribe.py WAV OUT tiny INI FIM 80`: transcrição rápida das janelas em volta dos picos.
- `fetch_range.py URL_M3U8 PLAYLIST INI FIM saida.mp4`: baixa só o trecho (segmentos HLS).
- `words.py small|medium arquivos...`: transcrição com tempo por palavra (gera `*.words.json`).
- `cut.py src out "a-b,c-d" [up]`: corta e junta trechos (`up` amplia 720p para 1080p).
- `render_clip.py spec.json`: renderiza em 1080x1920 (facecam em cima, jogo embaixo, legenda, crédito). Exemplos em `pipeline/c1.json` (Alanzoka) e no layout do Paulinho abaixo.

## Layouts de facecam (coordenadas na fonte 1920x1080)
- Alanzoka: `"cam": [1486, 487, 420, 265]` (canto inferior direito). Se o jogo tiver legendas importantes, use `"game_w": 1180, "game_cx": 890, "cap_y": 1230`.
- Paulinho (Kick): `"cam": [18, 18, 492, 274]`, layout largo `game_w 1400, game_cx 1200, cap_y 1560` (ver pipeline/exemplo_paulinho_kick.json).
- Bistecone (Kick): `"cam": [40, 196, 398, 250]` (corta o logo do patrocinador embaixo da cam), `game_cx 960`.
- Gabepeixe (Kick): `"cam": [1452, 162, 454, 248]`, `game_cx 820`; lives à noite são escuras: aplique `eq=gamma=1.25`.
- Piuzinho (Kick): `"cam": [1400, 124, 516, 270]`, `game_cx 930`.
- Legendas: no máximo ~20 caracteres por tela (frases maiores estouram a largura).
- Paulinho (Twitch): `"cam": [52, 95, 320, 200]` (canto superior esquerdo, fonte 720p ampliada com `up`).
- Bistecone: `"cam": [1458, 186, 456, 304]` na live 2935089814; na 2932201544 a cam fica em `[1522, 246, 372, 244]` (use `game_cx` até 1035 para não pegar a cam).
- Coringa (Kick): `"cam": [4, 126, 456, 296]` (canto superior esquerdo, 1080p).
- Cellbit (clipes públicos da Twitch, 1080p30): `"cam": [0, 117, 456, 255]` (canto superior esquerdo; embaixo dela ficam o chat e a caixa de missão, que ficam fora do corte com `game_cx 1000`). Cenas noturnas: `eq=gamma=1.3`. Ver pipeline/exemplo_cellbit_clipe.json.
- Bistecone (Kick DIA 06, 01a20dbe): `"cam": [0, 203, 420, 282]` (canto superior esquerdo, com chat por cima), `game_cx 1000`. Ver pipeline/exemplo_bistecone_kick_dia06.json.
- Facada (clipes públicos da Twitch, 1080p): `"cam": [0, 412, 484, 272]` (lado esquerdo, meio da tela). Ele tem um cronômetro "tempo jogado" à direita (x 1550-1910, y 480-650): borre antes de renderizar e use `game_cx 1056`. Ver pipeline/exemplo_facada_clipe.json.
- Cellbit (clipes de dezembro): a live dele tem **legenda automática** embaixo, no centro (y 955-1040, faixa roxa com "****" nos palavrões). Borre a faixa `crop=1200:125:360:955,boxblur=30:3` antes de renderizar e use `game_cx 1040` (com 1000 aparece uma tira da caixa de missão). Ver pipeline/exemplo_cellbit_orca.json.
- Samira Close (clipes públicos da Twitch, 1080p): `"cam": [0, 60, 456, 278]` (canto superior esquerdo; corta o topo do fundo para a cam não ficar alta demais), `game_cx 1080` (com 1030 aparece uma tira da cam na borda). A live tem **legenda automática** embaixo, no centro (y 960-1050): borre com `crop=1000:90:460:960,boxblur=20:3`. Ver pipeline/exemplo_samira_clipe.json.
- Gaules (clipes públicos da Twitch, 1080p): `"cam": [1505, 365, 375, 210]` (direita, meio da tela; corta em cima e embaixo para a cam não passar de ~600 px), `game_cx 900`. Marca d'água "gaules" no topo (pode ficar). As legendas do jogo ficam em y 842-1017: borre quando tiver palavrão ou quando brigarem com as nossas. Alguns clipes têm o logo do patrocinador **Flexform** em cima da cam: não use esses. Ver pipeline/exemplo_gaules_clipe.json.
- Sempre confira um quadro antes. A facecam pode mudar de lugar.

## Levantamento de fontes (09/12/2026) — quem ainda joga GTA
Checado na Kick (API de canais e categoria GTA VI em português) e na Twitch (VODs e clipes públicos dos últimos 7 dias).
- **Ativos em GTA VI:** Paulinho o Loko (Kick, quase todo dia, ~45 mil pessoas), **Gaules (Twitch, NOVO; só clipes públicos: twitch.tv/gaules/clips?filter=clips&range=7d; ex.: "GAULES BUGANDO O GTA MAIS UMA VEZ"; os VODs atuais são reprises)**, Samira Close (Twitch, GTA VI + react; só clipes públicos), Davy Jones (Kick, diário, mas narração calma: emoção baixa).
- **Pararam ou zeraram o GTA VI:** Alanzoka, Cellbit (última live de GTA 6 em 07/12; ainda há clipes públicos antigos), Bistecone (28/11), Coringa (23/11), gabepeixe (28/11), Piuzinho (26/11), TcK10 (28/11), Facada (outros jogos), Luquet4 (20/11), Brino (18/11), jvnq (27/11).
- **Pequenos ao vivo na Kick (100 a 900 pessoas):** lukisygg, fkknight, larigabii, senhormafioso (platina 100%), xguuhgabrielx. Pouco conhecidos = menos chance de compartilhamento; use só como reserva para momento muito bizarro.
- **Streamers menores liberados (decisão do dono em 09/12):** qualquer streamer brasileiro com **pelo menos 2 mil pessoas ao vivo** jogando GTA VI ou GTA RP pode entrar, mesmo fora da lista (Kick: `viewer_count` em `kick.com/stream/livestreams/pt?...&subcategory=grand-theft-auto-vi` ou `grand-theft-auto-v`, ou nos VODs de `api/v2/channels/<slug>/videos`; Twitch: só clipes públicos ou VOD aberto). Antes do primeiro corte: confira a facecam, anote o layout e o canal no PIPELINE.md, e use os @ de cada rede só se confirmados (senão, o nome sem @). Abaixo de 2 mil, só como reserva para momento muito bizarro.
- **Prioridade dos Novos a partir de 09/12:** Gaules (clipes públicos) → Samira Close (clipes públicos) → Cellbit (clipes públicos antigos ainda não usados) → Davy Jones → demais. Créditos do Gaules: escreva "Gaules" sem @ até o @ de cada rede ser confirmado; live em twitch.tv/gaules.
- **GTA RP:** de manhã quase não há live brasileira de RP; repetir a checagem à noite (categoria grand-theft-auto-v na Kick e clipes de RP na Twitch).

## Ajustes de 07/12/2026 (aprovados pelo dono; valem acima das seções antigas)
1. **2 vídeos por dia, não 3.** Use só as colunas V1 e V2 da grade de cada rede (o V3 da tabela fica vago). Melhor 2 cortes fortes do que 3 médios: post fraco puxa a média da conta para baixo. A regra de "nunca 2 seguidos do mesmo streamer" continua (com 2 por dia, confira a virada de um dia para o outro). O corte longo de TikTok (61-90 s) segue no V2 do TikTok.
2. **Cartão estilo post em todo vídeo (obrigatório):** no spec do `render_clip.py`, `"card": "<frase>"`. O cartão fica fixo no topo (fundo preto, foto do Clipe Milk, "Clipe Milk" e "@clipemilk", e a frase em até 2 linhas) e a câmera + jogo descem para baixo dele. A frase é o gancho do vídeo em linguagem de conversa (60 a 90 caracteres, sem emoji, sem palavrão), ex.: "O Paulinho foi assaltar uma mansão no GTA 6… e não estava sozinho". Com o cartão, **não use `"headline"`** (o cartão substitui a faixa amarela). Foto: `pipeline/assets/avatar_clipemilk.png` (o script procura em `assets/` ao lado dele: copie a pasta junto). Exemplo: `pipeline/exemplo_cartao.json`.
3. **Capa escolhida:** em todo agendamento de Instagram (Reel) e YouTube, coloque `videoCoverMilliseconds` no quadro mais forte do vídeo (o auge da reação, com o rosto do streamer e a legenda visíveis). No TikTok o Metricool ignora a capa em conta pessoal: não envie.
4. **Hashtags: poucas e específicas, nunca mais.** Instagram: no máximo 5 (o próprio Instagram limita a 5 e diz que hashtag genérica atrapalha). TikTok: 3 a 5. YouTube: 3 (as 3 primeiras aparecem acima do título). Use: `#GTA6` + `#GTA6Brasil` + o streamer (`#Alanzoka`) + o tema do vídeo (`#EasterEgg`, `#Bug`, `#Terror`, `#Policia`) + no máximo 1 de comunidade (`#GTAVI` ou `#GTARP` no RP). **Não use** `#Shorts`, `#Gaming`, `#viral`, `#fyp`, `#reels`, nem repita `#GTA6` no título e no fim (no título pode, no fim não repita).

## Aprovação do dono antes de publicar (decisão de 07/12/2026, 09:10; vale acima de tudo sobre publicação)
1. **Todo post novo é criado como rascunho:** em todo `createScheduledPost`, use `"draft": true` (o resto igual: horário da grade, texto, marcação). Rascunho não é publicado. **Nunca crie post com `draft: false`.**
2. **Corte pensado para receber a abertura do dono:** o dono avalia cada corte e grava uma introdução específica (3 a 6 s) depois de ver o contexto. Por isso, os 4 a 6 primeiros segundos do corte mostram a situação (sem o auge logo no segundo 0) e a fala do streamer nesse trecho é pouca ou nenhuma, para a voz do dono entrar por cima com o jogo baixo. Não use flash-forward. Corte sem narração; a abertura entra na revisão.
3. **Revisão (feita na conversa com o dono, não pela tarefa diária):** os vídeos novos são enviados ao dono; ele aprova, pede ajuste ou manda o áudio da introdução. Com o áudio: limpa, mixa (comando da seção "Abertura com a voz do dono"), legenda, renderiza de novo, sobe com nome novo (`_v2`) e atualiza os 3 posts com a mídia nova e `draft: false`. Sem resposta do dono, o post **não** sai.
4. **A tarefa diária não envia nada para aprovação**; ela só produz, cria os rascunhos e registra no resumo e no `registro_clipes.csv` (status "rascunho").

## Abertura com a voz do dono (decisão de 07/12/2026, 08:55)
**A voz gerada por IA foi reprovada pelo dono (robótica). Não use `narrate.py` nem a voz de IA.** No lugar, o dono grava ~10 aberturas genéricas com a voz real dele (ex.: "Olha o que esse streamer falou ao entrar nesse lugar", "Olha o que esse streamer fez…", "Olha o que aconteceu com esse streamer durante a live").
1. **Onde ficam:** `pipeline/voz/aberturas/` (um .m4a por frase, já limpo e normalizado) + `pipeline/voz/aberturas.json` com `arquivo`, `texto`, `dur` e `tipo` (`falou` = momento de fala/reação; `fez` = ação do streamer; `aconteceu` = algo inesperado no jogo).
2. **Como usar:** em cada corte, escolha a abertura cujo `tipo` combina com o momento. **Não repita a mesma abertura na mesma rede em menos de 3 dias** e evite a mesma nos 2 vídeos do dia (anote o arquivo usado no `registro_clipes.csv`).
3. **Montagem:** sem flash-forward; os primeiros segundos embaixo da fala já mostram a situação e o auge vem logo depois. Som do jogo a 25% durante a fala (comando ffmpeg abaixo, com `narr.mp4` = arquivo da abertura e `<dur>` do JSON). Legende a abertura com o `texto` do JSON (1 a 3 palavras por tela) e depois as falas do streamer. O cartão no topo diz quem é o streamer, por isso a abertura pode ser genérica.
   `ffmpeg -i corte.mp4 -i narr.m4a -filter_complex "[0:a]volume='if(lt(t,<dur+0.2>),0.25,1)':eval=frame[g];[1:a]adelay=150|150,volume=1.1[n];[g][n]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k corte_narr.mp4`
4. **Sem marcação de IA:** é a voz real do dono, então `isAiGenerated`/`isAigc`/`isAiGeneratedContent` ficam `false`.
5. **Enquanto a pasta `aberturas/` não existir ou estiver vazia, publique sem abertura narrada** (só cartão + legendas).
6. **Aberturas específicas (07/12):** o dono manda um áudio por vídeo (ogg/opus do WhatsApp). Limpeza: `silenceremove` nas pontas + `highpass=f=80,afftdn=nf=-25,loudnorm=I=-15:TP=-1.5:LRA=7`. Mixagem com o comando acima (`adelay=150`, jogo a 25% até `dur+0.35`). Se o corte começa no auge (formato antigo), refaça com 4 a 6 s de situação antes, para a voz não cobrir a reação. Para achar o trecho na playlist atual, alinhe o áudio do corte antigo com o da live (correlação), porque os tempos antigos do registro podem estar deslocados. Os áudios limpos ficam em `pipeline/voz/especificas/`.

## Metas de monetização (definidas em 06/12/2026; prioridade logo abaixo das regras de segurança)
Objetivo do dono: monetizar o mais rápido possível (meta original: março de 2027). Números da conta em 06/12: YouTube 20 inscritos, TikTok 1 seguidor, Instagram 18 seguidores; ~6,3 mil views na 1ª semana.

### Requisitos que valem (conferidos em 06/12/2026)
| Rede | Requisito | Ritmo necessário |
|---|---|---|
| YouTube (receita de anúncios) | 1.000 inscritos **e** 10 mi de views em Shorts em 90 dias **ou** 4.000 h de exibição de vídeos longos em 12 meses. A partir de 01/02/2027, para quem entrar: 20 mi de Shorts em 90 dias ou 8.000 h. Depois de dentro, Shorts só pagam com 10 mi de views a cada 90 dias. Horas vindas do feed de Shorts não contam para as 4.000/8.000 h. | Shorts: ~110 mil a 220 mil views/dia (fora do nosso alcance hoje). (Vídeo longo descartado pelo dono em 06/12: o canal segue só com Shorts.) |
| YouTube (nível de entrada: apoio dos fãs) | 500 inscritos + 3 mi de views em Shorts em 90 dias, ou 3.000 h | — |
| TikTok (Programa de Recompensas) | 18+, **conta pessoal** (não Business), 10 mil seguidores, 100 mil views em 30 dias; só paga vídeo **original com mais de 1 min** e com pelo menos 1.000 views no "Para você" | ~3.300 views/dia + ~330 seguidores novos/dia por 30 dias |
| Instagram | Não paga por view. Presentes nos Reels: 500 seguidores; Assinaturas: 10 mil. Conta precisa estar "qualificada" em Status da conta (hoje: conteúdo não original + violação da Mandy + presença estabelecida) | 500 seguidores primeiro |

### Parâmetros de produção para bater essas metas
1. **Três formatos, cada um com uma função:**
   - **Corte curto (12-25 s, regras do "Formato novo")**: motor de alcance e seguidores nas 3 redes. **2 por dia** (ajuste de 07/12).
   - **Corte longo de TikTok (61-90 s), 1 por dia**: a "história completa" de um momento (preparação → auge → reação → consequência), com título, legenda na divisa e pelo menos 2 zooms. Só esse formato conta para o Programa de Recompensas. Sai só no TikTok, no horário V2 do dia (o curto do V2 vai para o YouTube e o Instagram normalmente). Precisa ter 61 s ou mais de verdade (confira com ffprobe).
   - ~~Compilação semanal de YouTube~~ **Descartada pelo dono em 06/12/2026: não postar vídeo longo no YouTube.** No YouTube, só Shorts; o caminho é o dos Shorts (1.000 inscritos + 10 mi de views em 90 dias; 20 mi para quem entrar a partir de 01/02/2027).
2. **Conteúdo mais original (exigido pelo TikTok e pelo Instagram e pelo YouTube na revisão do canal):** ranking, contexto escrito, compilação com narrativa e zoom contam como edição; corte cru não. **Abertura com a voz real do dono (gravações dele), ver seção "Abertura com a voz do dono". Voz de IA reprovada.**
3. **Seguidores (o gargalo de TikTok e Instagram):**
   - Toda legenda termina com um chamado curto e variado para seguir ("Segue o @clipemilk pra ver o próximo") e, a cada 2 dias, uma pergunta que puxa comentário.
   - `firstCommentText` com uma pergunta sobre o vídeo (ex.: "Você teria fugido ou enfrentado o tigre?").
   - Séries: quando um momento rende 2 partes, poste a parte 2 no dia seguinte e escreva "Parte 1 no perfil" na tela final.
4. **Compartilhamentos (zero até agora):** priorize momentos que a pessoa manda para um amigo: bug absurdo, susto, fala engraçada citável, "isso aconteceu com você?". Título e legenda pedem o compartilhamento 1 vez por dia ("Manda pro amigo que joga GTA").
5. **Material fresco (o maior risco hoje):** quando não houver GTA VI fresco com nota 18 ou mais, **o GTA RP preenche a vaga sem o limite de 1 para 3**, com as mesmas regras de crédito. Cellbit (clipes públicos de GTA VI) é a fonte fresca principal a partir de 08/12.
6. **YouTube: buscas.** Título com "GTA 6" ou "GTA RP" + nome do streamer + o acontecimento; 5 a 8 tags; descrição com 2 linhas de contexto. 
7. **Instagram:** com a conta marcada como não original e a decisão do dono de continuar como está (04/12), a meta no Instagram é só ganhar seguidores (500 para Presentes). A monetização do Instagram depende de o perfil voltar a ser "qualificado".

### Metas semanais e acompanhamento
| Semana | TikTok views/semana | Seguidores TikTok | Inscritos YouTube | Views de Shorts YouTube (últimos 90 dias) | Seguidores Instagram |
|---|---|---|---|---|---|
| até 13/12 | 5 mil | 100 | 60 | 15 mil | 40 |
| até 31/12 | 20 mil/semana | 1.000 | 300 | 150 mil | 120 |
| até 31/01/2027 | 50 mil/semana | 4.000 | 700 | 1 mi | 300 |
| até 31/03/2027 | 25 mil/dia | 10.000 | 1.000 | 5 mi (meta de 20 mi depende de viralizar) | 500 |
- Todo relatório (tarefa diária e checagens agendadas) compara os números reais com esta tabela e diz o que está atrasado. Se duas semanas seguidas ficarem abaixo de metade da meta, avise o dono e proponha mudança de formato (não mude sozinho).
- TikTok @clipemilk é **conta pessoal** (confirmado pelo dono em 06/12): elegível ao Programa de Recompensas quando bater os números.

## Status do Instagram (04/12/2026)
- O Instagram marcou o @clipemilk como **conteúdo não original**: o perfil não é recomendado para quem não segue (só seguidores veem os Reels). Também há a remoção da Mandy (nudez, 02/12) afetando a monetização.
- **Decisão do dono (04/12):** continuar postando normalmente no Instagram. Não toque em "Solicitar análise" sem o dono pedir.
- Nos relatórios, **não compare o alcance do Instagram** com TikTok/YouTube como se fosse problema do vídeo: o limite é da conta. Para avaliar o formato, use TikTok e YouTube.
- A conta só volta a ser recomendada quando a maior parte dos posts dos últimos 30 dias for considerada original, ou com autorização dos criadores.

## Formato novo (autoavaliação de 03/12/2026, aprovado pelo dono; vale para todo corte daqui em diante e tem prioridade sobre qualquer outra instrução, inclusive o texto da tarefa diária que ainda fala em 20 a 45 s)
Dados de 30/11 a 02/12: no TikTok o público assistiu só 25% a 42% de cada vídeo e quase ninguém chegou ao fim; zero compartilhamentos e zero salvamentos em todas as redes. O único que andou foi o Ônibus (1.049 views no YouTube; só 15% pularam no Instagram): streamer rindo, situação fácil de entender, ação desde o 1º segundo. Regras:
1. **Frescor de 24 h:** use a live da noite anterior (ou a que está no ar). Corte com mais de 48 h da live só entra se não houver live nova de GTA de nenhum criador da rotação. Os canais oficiais de cortes postam rápido; quem chega depois perde.
2. **Duração de 12 a 25 s (em teste até 10/12/2026; o dono prefere vídeos maiores se o teste não melhorar a retenção).** Até 30 s se a história pedir. Comece **no auge** (o grito, o susto, a explosão, a frase absurda), nunca na preparação. Se precisar de contexto, abra com 1 a 2 s do auge (flash-forward) e volte. Termine logo depois da reação, de preferência num ponto que emende com o começo (loop).
3. **Título fixo no vídeo nos 3,5 primeiros segundos** (`"headline"` no spec do `render_clip.py`, faixa preta com texto amarelo no topo do jogo). Até ~28 caracteres, sem emoji, em forma de curiosidade: "O CARRO ME PRENDEU", "ELE NÃO ESPERAVA ISSO".
4. **Escolha pelo pico de reação,** não pela curiosidade. Os picos de volume do `loudness.py` (grito, gargalhada, susto) são o ponto de partida. Detalhe gráfico, garagem, paisagem, "olha que bonito" não entram mais. Nota viral: o critério **emoção** precisa ser 4 ou 5.
5. **Imagem:** nada de cena escura (noite, interior escuro) dominando o corte. Nunca duas legendas brigando.
5b. **Posição da legenda: na divisa entre a câmera do streamer e o jogo** (aprovado pelo dono em 03/12/2026), metade sobre a parte de baixo da câmera e metade sobre o começo do jogo, **sem tarja preta**. É o padrão do `render_clip.py` (não precisa de `cap_y`). O jogo fica limpo e o rosto do streamer livre. Só use `"cap_pos": "jogo"` se o vídeo não tiver facecam.
6. **Edição própria (para o Instagram contar como conteúdo original):** sempre título + legenda palavra a palavra + pelo menos 1 **zoom** no momento do auge (`"zoom": [[ini, fim, 1.25]]` no spec, 1 a 2 s). Isso é a "edição relevante" que o Instagram pede para recomendar o vídeo a quem não segue.
7. **Instagram sem conteúdo sensual (desde 03/12/2026):** o Instagram removeu a Mandy por "nudez ou atividade sexual" e isso virou violação dos Padrões da Comunidade na conta (afeta a monetização). Pela regra do passo 4, o sensual está **parado no Instagram** até o dono decidir. Nesses dias, use no Instagram outro corte do mesmo criador ou um corte reserva. TikTok e YouTube seguem a regra do borrão.
8. ~~Trial Reel no V3 do Instagram~~ **Suspenso em 05/12:** o Trial Reel do guincho (04/12 17h) deu ERROR no Metricool: "The instagram account does not meet the trial reel follower requirement to create trial reels". A conta ainda não tem seguidores suficientes; use `"REEL"` em todos os posts até o dono avisar.
9. **Prazo de avaliação:** recalibre a nota viral com os números reais a cada semana (TikTok: % assistido = tempo médio ÷ duração; meta de 60% ou mais. Instagram: taxa de pulo abaixo de 25%).

## Passos
1. **Fila:** `getScheduledPosts` de hoje até daqui a 4 dias. A meta é **2 vídeos por dia** (ajuste de 07/12; antes eram 3), cada um publicado **separadamente em cada rede**, no horário de pico daquela rede (grade abaixo). A fila fica cheia só para os **próximos 3 dias**, para os cortes saírem frescos. Um dia está completo quando tem 3 vídeos diferentes e cada um deles está agendado nas 3 redes. Liste os horários vagos dentro desses 3 dias; se não houver nenhum, pare.
2. **Escolher a live (frescor primeiro, regra do dono de 30/11/2026):** em toda execução, liste primeiro as **lives mais recentes de cada criador (últimas 24 a 48 h)**, inclusive a de ontem à noite e a que estiver no ar (use a parte já gravada). Conteúdo fresco tem prioridade sobre lives antigas, porque é o que o público está procurando agora. Só volte ao acervo antigo (seção "Já analisado") se as lives recentes não tiverem momentos bons. O corte precisa ser divertido e seguir o padrão deste manual.
3. **Áudio:** `yt-dlp -f Audio_Only`, depois converter para wav 16 kHz mono. Calcular os ~26 maiores picos e transcrever as janelas (-50 s / +30 s) com tiny.
4. **Escolher momentos.** Procure: momentos engraçados, reações inesperadas ou explosivas, bugs, descobertas e easter eggs, sustos, perseguições policiais, tiroteio com a polícia, brigas, missões importantes (inclusive cenas com personagens mortos) e momentos épicos. O clipe precisa fazer sentido sozinho.
   - **Foco do dono (30/11/2026, vale para todos os criadores e horários, desde já):** priorize o **conteúdo do jogo em si**, que gera valor e visualização: missões importantes, tiroteio com a polícia, perseguições, brigas e cenas com personagens mortos, além de reações fortes. Prefira o trecho em que a ação aparece na tela, e não só o streamer falando.
   - **Potencial viral (regra do dono de 01/12/2026: cortes com alto potencial de curtidas, comentários e inscrições).** Dê nota de 1 a 5 a cada candidato em: (1) **gancho** no primeiro segundo (grito, susto, explosão, frase absurda); (2) **emoção** forte (riso, choque, raiva, espanto); (3) **entende sem contexto** quem nunca viu a live; (4) **ação visível** na tela que combina com a fala; (5) **assunto do momento** no GTA VI (final da história, segredos e easter eggs, comparação GTA 5 x 6, bugs, polícia 5 estrelas, detalhes absurdos do mapa). Só publique clipes com **18 pontos ou mais**; se faltar, use o próximo criador da rotação em vez de postar um corte fraco. Termine num ponto que dê vontade de rever (loop) e use título com curiosidade, **sem dar spoiler do final da história** (ex.: "O FINAL DO GTA 6 DEIXOU ELE SEM REAÇÃO").
   - **Permitido:** violência do jogo (tiroteio, briga, morte de personagem) e **missões com drogas** (laboratório, entrega), liberadas pelo dono em 30/11/2026.
   - **Conteúdo sensual LIBERADO (decisão do dono em 01/12/2026, fase de alavancagem; será revisto depois que o canal crescer):** pode cortar cenas insinuantes do jogo e a reação dos streamers a elas: personagens de biquíni ou lingerie (ex.: a cena da **Mandy**, o momento sensual mais visto do GTA 6), flerte, piadas de duplo sentido, strip club e motel, nudez do jogo **desde que censurada**. Regras para o canal não ser derrubado pelas plataformas:
     - **Nudez nunca aparece:** genitais, seios nus e bunda nua ficam pixelados (mosaico forte em toda a área do jogo nesses segundos, com a faixa "CENSURADO") ou fora do corte. Ver `pipeline/exemplo_censura.md`.
     - **Ato sexual explícito não entra** (nem ao fundo, como nos quartos do bordel), mesmo pixelado. Corte antes ou mostre só a reação do streamer.
     - **Título e legenda sem palavras explícitas** ("sexo", "pelado", "nude"). Use curiosidade: "QUE ISSO, MANDY? 😳", "NÃO ESTAVA PREPARADO PRA ESSA CENA 🔞", "TIVEMOS QUE CENSURAR".
     - **No máximo 1 corte sensual por dia**, de preferência no V1. Mais que isso faz as plataformas tratarem a conta como conteúdo adulto e cortarem o alcance.
     - **Cena sensual = borrada (decisão do dono em 02/12, depois que o Instagram barrou a Mandy de biquíni sem borrão):** nos segundos em que aparece corpo de biquíni/lingerie, dança de strip club ou qualquer conteúdo sexual, aplique um borrão forte em toda a área do jogo e mantenha a facecam nítida por cima (o vídeo continua, só a cena fica borrada). Ex.: `[0:v]split=3[a][b][c];[b]boxblur=40:5[bl];[a][bl]overlay=enable='gte(t,3.0)'[x];[c]crop=W:H:X:Y[cam];[x][cam]overlay=X:Y` (em 1920x1080, com o retângulo da cam). Flerte e piada sem corpo exposto não precisam de borrão. Spoiler na tela não se borra; evite só dar spoiler no título.
     - Personagens sempre adultos. Nada que sexualize menores, nunca.
     - YouTube: `madeForKids: false`. Se uma rede remover ou restringir um vídeo, avise o dono no resumo e pare de postar sensual naquela rede até ele decidir.
   - **Continua proibido:** falas sobre patrocínio, sorteios ou doações, informação pessoal e assuntos sensíveis da vida real (política, preconceito, tragédias reais). Super Xandão faz comentários polêmicos fora do jogo: corte só a gameplay.
5. **Baixar os trechos** em 1080p60 (ou 720p60) com `fetch_range.py`, montar folhas de quadros (`fps=1/6,tile`) e conferir visualmente. A imagem precisa mostrar o que ele fala.
6. **Cortar** em 12 a 25 s, começando no auge (regras do "Formato novo"). Pode abrir com o auge (flash-forward) ou fazer corte seco.
7. **Legendas:** `words.py medium` no corte. Monte as legendas à mão: 1 a 3 palavras por vez, palavra-chave em amarelo, gírias e nomes corrigidos. O censor de palavrões é automático (p*rra, c*ralho...).
8. **Render** e conferência de 3 quadros. O spec leva `"headline"` (obrigatório) e `"zoom"` (pelo menos 1 intervalo no auge); ver `pipeline/exemplo_formato_novo.json`.
9. **Proibido:** clipes cuja imagem seja dominada por logo ou arte oficial da Rockstar (ex.: tela de contagem do lançamento).
10. **Publicar:** copiar para `videos/AAAA-MM-DD_HHh_<criador>_<tema>.mp4`, commit e `git -c push.negotiate=true push origin main`. Conferir se a URL raw responde 200.
11. **Agendar** com `createScheduledPost`, **um agendamento por rede**, nos horários da grade acima (V1 = clipe mais forte), começando pelo dia mais próximo, com no máximo 6 clipes por execução. Não poste Stories:
    - providers: youtube, instagram, tiktok
    - text: `TÍTULO EM CAIXA ALTA + emoji #GTA6` + linha em branco + 1 a 2 frases descontraídas + linha em branco + `🎥 Live do @alanzoka` (para o Paulinho: `🎥 Live do Paulinho o Loko`, sem @, porque o perfil não foi confirmado; hashtag #PaulinhoOLoko) + linha em branco + 3 a 5 hashtags específicas (regra de hashtags dos "Ajustes de 07/12/2026")
    - youtubeData: `{"title": TÍTULO, "type": "short", "privacy": "public", "madeForKids": false, "category": "GAMING", "tags": [...]}`
    - instagramData: `{"type": "REEL", "showReelOnFeed": true}`
    - tiktokData: `{"title": TÍTULO, "privacyOption": "PUBLIC_TO_EVERYONE"}` (title é obrigatório)
12. **Registro:** adicionar a linha no `registro_clipes.csv` (id, streamer, live, data da live, trecho, arquivo, título, data agendada, status com o id do Metricool), commit e push.
13. **Limpeza:** apagar de `videos/` os arquivos com mais de 14 dias que já foram publicados.
14. **Posts com erro (regra do dono de 02/12/2026):** no `getScheduledPosts` do passo 1, procure posts de hoje e de ontem com `status: ERROR`. Se o motivo for desconhecido ("Unknown"), confira se o arquivo em `media` ainda abre e, se abrir, reposte **uma vez** com `createScheduledPost` (mesmo `media`, texto, rede e marcação), uns 5 a 10 minutos à frente. Depois confira o status. Só avise o dono se a segunda tentativa também falhar ou se o erro disser que o conteúdo foi barrado; nesse caso, pare o sensual naquela rede (passo 4). Registre o repost no `registro_clipes.csv`. Exemplo: Reel da Mandy, IG 02/12 10h deu "Unknown" e saiu no repost das 10h35.
15. **Avisos:** se algo falhar (download bloqueado, erro do Metricool, limite do plano), avise o dono com clareza. Nunca diga que deu certo sem ter dado.

## Candidatos levantados em 01/12/2026 (ainda fora da rotação; só entram se o dono aprovar)
- gabepeixe (kick.com/gabepeixe): GTA VI em 10 das últimas 15 lives, ~11 mil de média, VODs baixáveis.
- Piuzinho (kick.com/piuzinho): GTA VI em 7 de 15, ~7,8 mil de média, VODs baixáveis.
- Davy Jones (kick.com/davyjones): canal verificado, criado em 12/11/2026, GTA VI em 13 de 15, ~3 mil de média. Confirmar se é o Davy Jones do GameplayRJ.
- TcK10 (kick.com/tck10): GTA VI ("O casal mais rico de Vice City"), ~1,9 mil de média.
- Mount (twitch.tv/mount): GTA em 6 dos últimos 10 VODs, ~100 mil views por VOD.
- Baiano (twitch.tv/baiano): GTA VI em 9 dos últimos 10 VODs, ~19 mil views por VOD.

## Já analisado (não reprocessar)
- Alanzoka 2947219185 (02/12, "o fim", trechos mutados): usado o final (5:22). A partir de 4:30 a busca de picos precisa do `peaks2.py` (ignora silêncio de trecho mutado). Créditos em 5:33. Sobras: avião à noite (2:19), helicóptero (2:08), van hippie (2:50).
- Paulinho 01a2390f (02/12): usado o tigre. Atenção: no 1080p da playlist o tempo é ~29 s maior que no arquivo 160p baixado. Sobras: academia (2:58), delegacia (3:15).
- Davy Jones 01a236e1 (02/12): nada com emoção forte.
- Paulinho Kick 30/11 (GTA 6 QUE EU TANTO AMOOOOO): usado o save perdido (0:14). Resto: Kings League (1:35-2:23), treino na academia, doações (3:41). Fraco.
- Bistecone Kick "O GRANDE FINALE" (29/11): usado o choro no final (6:45). Sobras boas: bug preso na grade (2:14), traição na missão (5:24, spoiler), cofre (4:06).
- Gabepeixe Kick "GTA VI O GRANDE FINAL CHEGOU" (29/11, 11,6 h): usado o ritual (10:55). Sobras: escolha de ajudar o traidor (2:12, spoiler), "o final foi do caralho, tem finais diferentes" (6:00), missão travada (3:15).
- Piuzinho Kick "RUSHANDO NO MODO HISTÓRIA" (27/11): usado o dinheiro perdido (6:19). Sobras: susto "é a loucura" (2:40). 6:20+ tem NPC com fala sexual (agora liberado se render um bom corte).
- Alanzoka 2942407120 (27/11): picos já vistos; usados carro, raio, maquiagem. Sobras fracas: Lucia suando/abdômen (3:16, 4:07).
- Alanzoka 2941507793 (25/11): usado o loop. Sobras fracas: sapo (2:12), chuva (1:06), músculos (5:01), jogo bugado/save (5:20-5:28).
- Paulinho 2932209117 (18/11): usado o piloto automático. O resto é fraco ou foi descartado. Lives seguintes (2941685417, 2944308877) são Marvel Rivals: sem GTA VI novo em 30/11.
- Bistecone 2935089814 (21/11): usado o ônibus (1:52). Muita leitura de doação e publi; fuga (1:42) e 3:06 descartados.
- Bistecone 2932201544 (~18/11, data estimada pelo id; GTA VI a partir de 0:36:50): 56 picos vistos; usado o avião (4:08). Descartados: jacaré (4:21, escuro), água/mapa (1:31). Sobras fracas: 2:37 (batida de carro?), 4:11. Evitar 3:25 (treino de glúteo). Próximas lives de GTA VI do Bistecone: nenhuma além dessas duas na lista da Twitch (as outras são "TAMO VOLTANDO A ATIVA", conferir capítulos).
- Coringa Kick 01a20a49-32b8-796e-bff9-d2ba7718cefd (23/11, dia 5): usada a sinuca (2:43). Sobras: "a Lucia tá forte" (3:37), hype do roubo (6:45), "impossível, irmão" (8:05). Outras lives "GTA VI | DIA X" ainda não processadas.
- Coringa Kick 01a20478-b7f0-73ea-b281-f0b1f5b462e9 (22/11, DIA 5, 10 h): 56 picos vistos; usados garagem (9:14) e roubo ao cofre (4:51; use `game_w 1460`, `game_cx 1190`, `cap_y 1660` para o contador de dinheiro aparecer). Descartado: piso da balada (1:06). Atenção: nessa live o jogo mostra legendas com palavrões e há corpos com sangue logo depois do cofre. Ainda não processadas: DIA 4 (01a1ff2a-7518-7aa4-8938-f05218dd4293), DIA 3, DIA 2 e a estreia (01a1f13a..., verificar publi NG.CASH).
- Alanzoka 2940381916, 2939491300 e 2938467977: 30 picos vistos em cada; nada forte (muita cutscene, música e lojas). Reserva: farol 2938467977 7:18 (Lucia caiu). Evitar: 2940381916 8:05 (tráfico de drogas), 2939491300 1:58 (piadas sexuais).
- Próximas lives do Alanzoka a processar: 2936272189, 2936135145, 2935456380, 2934932597, 2933657204, 2932200023.
- Coringa Kick DIA 4 (01a1ff2a-7518-7aa4-8938-f05218dd4293, 21/11): 60 picos vistos; nada forte. A academia (3:21, 7:06) foca o corpo da Lucia: não usar.
- Coringa Kick DIA 3 (01a1f9ad-4a70-7e92-97dc-b9b84e4cd1b6, 20/11): 30 picos vistos; usado o barco do Michael (10:47). Descartados: cobra Dolores (10:43), briga de galo (6:04).
- Coringa Kick DIA 2 (01a1f4b1-55e8-7f55-b5c0-d46938964856, 14 h): 30 picos vistos; nada forte. Ainda não processada: a estreia (01a1f13a..., verificar publi NG.CASH).
- Primeiro dia (30/11, segunda rodada): Paulinho 2932209117 (28 picos densos até 2:30), Bistecone 2932201544 (28 picos até 2:46) e Coringa estreia 01a1f13a-c4f8-7f47-94e0-c0af58502e98 (32 picos até 4:00). Usados: água/mapa do Bistecone (1:30) e, da DIA 2 do Coringa, o "parece um filme" (10:06). A estreia do Coringa tem muita fala de patrocínio e sorteio (NG.CASH, código): quase nada aproveitável nas primeiras 4 h. A DIA 2 tem uma missão de cocaína debaixo d'água (0:58): evitar.
- Ação (30/11, terceira rodada): usados mina do Alanzoka (2939491300 1:14), fuga do banco do Coringa (01a20478 4:52), guincho do Bistecone (2932201544 2:32) e emboscada do Coringa (DIA 2 12:13).
- Legendas e telas do jogo com palavrão ("se fodeu", "porra", "merda"): borre a área com `crop` + `boxblur` + `overlay` antes de renderizar, como nos clipes 15 e 17.
- Paulinho Kick 01a23e49-ca28-765a-b5e2-b24a2f62a4b4 (03/12, "TÁ ACABANDO"): usada a sucuri com a mulher dentro (160p 1:33:29; no 1080p ~29 s depois). Sobras: caça ao homem misterioso/alavanca (0:47-1:25, noite, risadas em 1:23:09; fraco), treino na academia (0:20).
- Davy Jones Kick 01a23bed (03/12), 01a2412b e 01a242f9 (04/12): nada com emoção forte (colecionáveis, podcast sobre o final). Ele avisou que não faz live no fim de semana; volta segunda (08/12) para os colecionáveis. A cam dele tem o selo "Growth CUPOM DAVA" (patrocínio) logo abaixo: se usar, corte a cam acima do selo.
- Alanzoka 2946293318 (01/12) e 2945432770 (30/11): 22 picos vistos em cada; nada forte (lojas de roupa, cutscenes). Clipes públicos de 7 e 30 dias conferidos em 05/12: nada novo com nota 18 (ver registro). Ele parou o GTA VI (desde 03/12 joga Thief e Arkheron).
- Bistecone Kick DIA FINAL (01a21e6b, 27/11) e DIA 07 (01a212e5, 25/11): 20 a 24 picos vistos; nada com nota 18. DIA FINAL tem sorteio KitKat entre 3:27 e 3:48 (evitar).
- (06/12) Bistecone Kick DIA 06 (01a20dbe, 24/11, 12,5 h): 22 picos vistos; usada a caminhonete capotando (4:15:37; nesta live o 160p e o 1080p têm o mesmo tempo). Evitar 1:09:48 (NPC de rosa no viaduto, fala de "se mata"). Resto calmo.
- (06/12) Paulinho Kick 01a233c6 (01/12, "MISTÉRIOS E MISSÕES"): 20 picos vistos; nada com nota 18 (entrega à noite, boate escura). Às 2:07 ele pede ao chat mistérios e easter eggs de terror para a live seguinte (02/12, já usada).
- (06/12) Alanzoka 2936272189 (21/11): 22 picos vistos (lojas, academia, trechos mutados); nada. Ainda não processadas: 2936135145, 2935456380, 2934932597, 2933657204, 2932200023 (rendimento baixo: lives de compras e cutscenes).
- (06/12) Sobras conferidas e fracas: Gabepeixe 29/11 (5:58 tem fala de sorteio KitKat), Bistecone O GRANDE FINALE (2:14 grade, 4:06 cofre), Piuzinho RUSHANDO 2:40 (festa com sexo ao fundo: não usar), Coringa DIA 5 (6:45, 8:05).
- (06/12) Cellbit: usado o clipe "QUE SUSTO" (06/12). Reserva boa: "irma baleia" (BoringBovinePlumageSaltBae-bPH977X8-IB8Gb2S, 49 s, baleia salva explode e a orca pula). Liste de novo a cada execução: ele posta clipes novos todo dia.
- (07/12) Cellbit: usado "irma baleia" (orca). Clipes de 06-07/12 vistos e fracos (noite escura ou cutscene). Reserva: "O SOCO SOCORRO" (01/12, 60 s).
- (07/12) Facada: clipes públicos de 30 dias vistos (top 10); usado o patinete (27/11). Reserva fraca: morte pelo jacaré (18/11). VODs de GTA VI dele (DIA 4 v2936476518, DIA FINAL v2937724736) ainda não processados; atenção às falas de sorteio (PS5 Pichau).
- (07/12) Piuzinho 01a2152a (26/11) e 01a20474 (22/11, 8 h): ~30 picos vistos; nada com nota 18 e muita fala proibida (insultos, política). Não reprocessar.
- (07/12) Davy Jones 01a25095 (07/12, ao vivo, primeiros 52 min): colecionáveis/caça, calmo.
- (07/12) faster-whisper: com o PyAV novo (19.x) o `decode_audio` quebra (`metadata_errors`). Os scripts que recebem arquivo direto precisam decodificar com ffmpeg (como o words.py já faz).
- (08/12) Levantamento: Paulinho voltou ao GTA VI em 07/12 19h47 (01a252b1, "A SAGA CONTINUA", 4h10): usado o NPC que não largava (1:10:30); 50 picos vistos, resto fraco (ver registro). Cam nesta live: `[18, 18, 492, 274]`, `game_cx 1200`. Davy Jones 01a25095 (07/12) processado até o fim: calmo. **Cellbit zerou o GTA 6 em 07/12** ("O fim chegou. A última live de GTA 6."): sai do trio até voltar ao GTA; clipes da última live são da missão final (spoiler) ou cutscenes. Coringa e gabepeixe no Japão (IRL), Alanzoka no Thief, TcK10 no Valorant, Piuzinho sem live de GTA, Bistecone sem live desde 29/11, Facada sem GTA nas lives recentes (Inter, Marvel), Samira sem clipe de GTA na semana.
- (09/12) Paulinho Kick 01a257e9 (08/12, "O GRANDE GOLPE", 4 h) e 01a258ca (7 min): 32 picos vistos; nada com nota 18 (missões de história com diálogo do jogo, Paulinho calmo; strip club em 1:15 e piscina de biquíni em 2:29 só com borrão). Não reprocessar.
- (09/12) Gaules: clipes públicos de 7 e 30 dias vistos; usado "BATIDA" (caminhonete decolou). O Gaules reage pouco e sem som: só momentos com ação muito visual rendem. Os VODs atuais são reprises.
- (09/12) Samira Close: clipes de 30 dias vistos; usado "DETONOU O CARRO KKK". Reserva: "asdqwdqdwq" (roubo no ferro-velho + polícia, 44 s, tela "se fodeu" no fim: borrar).
- (09/12) A API de livestreams da Kick com `/pt` não filtra idioma: confira o campo de idioma do canal antes de contar como brasileiro. De manhã (10h) não havia brasileiro com 2 mil+ em GTA VI.
- Dica: o disco da sessão é pequeno. Apague `audio.mp4`, `a16k.wav` e `v160.mp4` de cada live assim que terminar a varredura.

## Plano do Metricool
Starter 5 (desde 30/11/2026): publicações ilimitadas, sujeitas à política de uso justo (sem número público). Se aparecer aviso ou bloqueio de uso justo, pare e avise o dono.
