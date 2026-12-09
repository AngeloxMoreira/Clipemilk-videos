#!/usr/bin/env bash
# Prepara a máquina para produzir os vídeos de games do Clipe Milk (rode uma vez por sessão).
set -e
pip install --break-system-packages -q faster-whisper numpy pillow 2>&1 | grep -v -i warning || true
command -v ffmpeg >/dev/null || { echo "ffmpeg não encontrado"; exit 1; }
# baixa o modelo de transcrição (sem o protocolo Xet, que a rede da sessão não libera)
HF_HUB_DISABLE_XET=1 python3 -c "from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8')" 2>&1 | grep -v -i -E "warning|unauthenticated|quota|log in" || true
echo "SETUP OK"
