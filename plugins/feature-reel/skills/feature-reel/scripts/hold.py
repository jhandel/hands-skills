"""Hold the frame on screen at raw time AT for EXTRA seconds (more room for narration); later frames and markers shift.
usage: python hold.py <dir> AT EXTRA [AT EXTRA ...]   Always works from frames.json.prehold / markers.json.prehold (made on first run)."""
# Portable on Windows/macOS/Linux: UTF-8 files and console output whatever the system code page.
import functools, sys
open = functools.partial(open, encoding='utf-8')
for _s in (sys.stdout, sys.stderr): _s.reconfigure(encoding='utf-8', errors='replace')
import json, os, shutil, sys
d, pairs = sys.argv[1], sys.argv[2:]
fp, mp = os.path.join(d, 'frames.json'), os.path.join(d, 'markers.json')
for p in (fp, mp):
    if not os.path.exists(p + '.prehold'): shutil.copy(p, p + '.prehold')
f = json.load(open(fp + '.prehold')); m = json.load(open(mp + '.prehold')); t0 = f[0]['t']
holds = sorted((float(pairs[i]), float(pairs[i + 1])) for i in range(0, len(pairs), 2))
def shift(rel): return sum(x for at, x in holds if rel > at)
f = [{**fr, 't': fr['t'] + shift(fr['t'] - t0)} for fr in f]
for x in m: x['at'] = round(x['at'] + shift(x['at']), 2)
json.dump(f, open(fp, 'w')); json.dump(m, open(mp, 'w'), indent=1)
# keep trimgaps from treating the held frames as a fresh recording
if os.path.exists(os.path.join(d, '.trimmed')): os.utime(os.path.join(d, '.trimmed'))
print(d, 'holds', holds)
