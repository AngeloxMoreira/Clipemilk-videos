# usage: scan_windows.sh DIR
cd "$1"
for w in $(cat wins.txt); do
  python3 /home/claude/scripts/scan_transcribe.py a16k.wav scan.jsonl tiny $((w-50)) $((w+30)) 80 >> scan.log 2>&1
done
echo ALLDONE >> scan.log
