# Como censurar nudez (exemplo usado em 03/12/2026)
Pixelar o quadro inteiro nos segundos com nudez, devolver a facecam por cima e escrever CENSURADO no centro da área do jogo:

```
F="/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
ffmpeg -i clip.mp4 -filter_complex "[0:v]split=3[a][b][c];[b]scale=64:-1,scale=2560:1440:flags=neighbor[p];[a][p]overlay=enable='lt(t,24.6)'[x];[c]crop=562:352:1980:648[cam];[x][cam]overlay=1980:648,drawbox=x=663:y=300:w=700:h=150:color=red@0.9:t=fill:enable='lt(t,24.6)',drawtext=fontfile='$F':text='CENSURADO':fontsize=100:fontcolor=white:x=1013-tw/2:y=322:enable='lt(t,24.6)'[v]" -map "[v]" -map 0:a -c:v libx264 -crf 16 -c:a copy clip_cens.mp4
```
Ajuste a resolução (aqui 2560x1440), o retângulo da cam, o intervalo `lt(t,...)` e o centro da faixa (centro do recorte do jogo). Emoji não funciona no drawtext.
Clipes públicos da Twitch do Alanzoka vêm em 2560x1440: use `cut.py ... up` para levar a 1920x1080 e a cam fica em [1485,486,422,264] (ou [1489,272,420,262] em alguns clipes: confira).
