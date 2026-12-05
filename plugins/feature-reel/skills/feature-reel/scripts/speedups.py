"""markers.json + per-scene speed factors → speedups.json, and prints where each scene lands in the faster cut.
   python speedups.py factors.json [--dir REEL_DIR]
   factors.json: {"Scene label": 1.4, ...}  (scenes not listed play at 1.0; 1.2–1.6 reads naturally, >2 looks rushed)"""
# Portable on Windows/macOS/Linux: UTF-8 files and console output whatever the system code page.
import functools, sys
open = functools.partial(open, encoding='utf-8')
for _s in (sys.stdout, sys.stderr): _s.reconfigure(encoding='utf-8', errors='replace')
import argparse, json, os
ap = argparse.ArgumentParser(); ap.add_argument('factors'); ap.add_argument('--dir', default='.'); a = ap.parse_args()
m = json.load(open(os.path.join(a.dir, 'markers.json'))); frames = json.load(open(os.path.join(a.dir, 'frames.json')))
F = json.load(open(a.factors)); T = frames[-1]['t'] - frames[0]['t']
out = [[x['at'], y['at'], F.get(x['label'], 1.0)] for x, y in zip(m, m[1:] + [{'at': T + 1}])]
json.dump(out, open(os.path.join(a.dir, 'speedups.json'), 'w'))
t = 0.0
for (s, e, f), x in zip(out, m):
    print(f"{int(t // 60)}:{t % 60:04.1f}  ×{f:<4} {x['label']}"); t += (min(e, T) - s) / f
print('total ≈', round(t, 1), 's  (recording', round(T, 1), 's)')
