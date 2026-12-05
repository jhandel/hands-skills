"""frames.json (from record.mjs) → 30 fps H.264 MP4, optionally speeding scenes up and stacking a header bar on top.
   python assemble.py OUT.mp4 [--dir REEL_DIR] [--speedups speedups.json] [--header header.png]
   Run from (or point --dir at) the folder holding frames.json and frames/.
   Phone frames are 1080×1764; with header.png (1080×156, from header.mjs) the result is 1080×1920."""
# Portable on Windows/macOS/Linux: UTF-8 files and console output whatever the system code page.
import functools, sys
open = functools.partial(open, encoding='utf-8')
for _s in (sys.stdout, sys.stderr): _s.reconfigure(encoding='utf-8', errors='replace')
import argparse, json, os, subprocess
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--dir', default='.')
ap.add_argument('--speedups'); ap.add_argument('--header'); ap.add_argument('--crf', default='17')
a = ap.parse_args(); d = os.path.abspath(a.dir)
frames = json.load(open(os.path.join(d, 'frames.json')))
speed = json.load(open(a.speedups)) if a.speedups else []
t0 = frames[0]['t']
def factor(t):
    for s, e, f in speed:
        if s <= t < e: return f
    return 1.0
# Each frame lasts until the next one arrived (the screencast only sends frames on repaint), divided by its scene's speed-up.
# ffmpeg's concat list: forward slashes work on every OS; a ' in a path is written as '\''.
def q(p): return "'" + Path(p).as_posix().replace("'", "'\\''") + "'"
lines = []
for i, fr in enumerate(frames):
    dur = (frames[i + 1]['t'] - fr['t']) if i + 1 < len(frames) else 1.0
    lines.append(f"file {q(os.path.join(d, fr['file']))}\nduration {max(dur / factor(fr['t'] - t0), 0.001):.4f}")
lines.append(f"file {q(os.path.join(d, frames[-1]['file']))}")
lst = os.path.join(d, 'list.txt'); open(lst, 'w').write('\n'.join(lines) + '\n')
w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0',
                                os.path.join(d, frames[0]['file'])], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout.strip().split(','))
w -= w % 2; h -= h % 2
cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst]
if a.header:
    hh = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', a.header], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout.strip().split(',')
    hh = round(int(hh[1]) * w / int(hh[0])); hh -= hh % 2
    cmd += ['-loop', '1', '-i', a.header, '-filter_complex',
            f'[0:v]scale={w}:{h}:flags=lanczos,fps=30,setsar=1[p];[1:v]scale={w}:{hh},setsar=1[h];[h][p]vstack=inputs=2:shortest=1,format=yuv420p[v]', '-map', '[v]']
else:
    cmd += ['-vf', f'scale={w}:{h}:flags=lanczos,fps=30,setsar=1,format=yuv420p']
cmd += ['-c:v', 'libx264', '-preset', 'slow', '-crf', a.crf, '-r', '30', '-movflags', '+faststart', a.out]
subprocess.run(cmd, check=True)
dur = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.out], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout.strip()
print(a.out, f'{float(dur):.1f}s')
