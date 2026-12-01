# usage: playlist_url playlist_file start_s end_s out.mp4
import sys, re, subprocess, os, urllib.request, concurrent.futures as cf, tempfile
url, plf, st, en, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
base = url.rsplit('/', 1)[0] + '/'
lines = open(plf).read().splitlines()
maps = [l for l in lines if 'EXT-X-MAP' in l]
init = re.search(r'URI="([^"]+)"', maps[0]).group(1) if maps else None
segs = []; t = 0.0
for i, l in enumerate(lines):
    if l.startswith('#EXTINF'):
        d = float(l.split(':')[1].rstrip(',')); segs.append((t, d, lines[i + 1])); t += d
sel = [s for s in segs if s[0] + s[1] > st and s[0] < en]
tmp = tempfile.mkdtemp()
def get(name):
    p = os.path.join(tmp, str(abs(hash(name))) + '_' + os.path.basename(name.split('?')[0]))
    subprocess.run(['curl', '-sf', '--retry', '3', '-o', p, name if name.startswith('http') else base + name], check=True); return p
with cf.ThreadPoolExecutor(8) as ex:
    paths = list(ex.map(get, ([init] if init else []) + [s[2] for s in sel]))
raw = os.path.join(tmp, 'raw.mp4' if init else 'raw.ts')
with open(raw, 'wb') as f:
    for p in paths: f.write(open(p, 'rb').read())
off = st - sel[0][0]
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{off:.2f}', '-i', raw, '-t', f'{en-st:.2f}', '-c', 'copy', '-bsf:a', 'aac_adtstoasc', out] if not init else ['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{off:.2f}', '-i', raw, '-t', f'{en-st:.2f}', '-c', 'copy', out], check=True)
import shutil; shutil.rmtree(tmp, ignore_errors=True)
print(out, 'ok')
