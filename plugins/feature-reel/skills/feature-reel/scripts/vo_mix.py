"""Place each voice-over line at its scene and mix it over a music bed (the music ducks under the voice).

  python vo_mix.py --video reel.mp4 --vo take1.mp3 --music bed.wav --lines lines.json --out reel-vo.mp4
                    [--dir REEL_DIR] [--speedups speedups.json] [--cuts 0,4.2,8.6,...] [--lead 0.2]
  python vo_mix.py --video reel.mp4 --music bed.wav --out reel-music.mp4          # music only

lines.json: the scene label (from markers.json) each script line starts on, in script order, e.g.
  ["Intro", "Open the report", "Filter by date", "Export"]
The take must be ONE generation with the lines in that order, separated by paragraph breaks so the TTS pauses
between them. Cut points are found automatically (the N-1 longest pauses); pass --cuts to override them.
Pass --speedups when the video was assembled with speedups.json, so scene times map into the faster cut.
"""
# Portable on Windows/macOS/Linux: UTF-8 files and console output whatever the system code page.
import functools, sys
open = functools.partial(open, encoding='utf-8')
for _s in (sys.stdout, sys.stderr): _s.reconfigure(encoding='utf-8', errors='replace')
import argparse, json, os, re, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument('--video', required=True); ap.add_argument('--music'); ap.add_argument('--vo'); ap.add_argument('--lines')
ap.add_argument('--out', required=True); ap.add_argument('--dir', default='.'); ap.add_argument('--speedups')
ap.add_argument('--cuts'); ap.add_argument('--lead', type=float, default=0.2, help='seconds after the scene starts before the line begins')
ap.add_argument('--vo-lufs', type=float, default=-15); ap.add_argument('--music-lufs', type=float, default=None,
               help='bed loudness; default -24 under a voice-over (ducked further while speaking), -26 music-only')
ap.add_argument('--timing-out', help='write [[start, length], ...] per line (seconds in the output video)')
ap.add_argument('--silence-db', type=float, default=-35); ap.add_argument('--silence-min', type=float, default=0.3)
a = ap.parse_args()

def probe_dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout)

def loudness(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
    return [l.strip() for l in r.splitlines() if l.strip().startswith(('I:', 'Peak:'))][-2:]

vid_dur = probe_dur(a.video)

if not a.vo:   # music only
    if not a.music: sys.exit('need --music and/or --vo')
    lufs = a.music_lufs if a.music_lufs is not None else -26
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', a.video, '-i', a.music, '-filter_complex',
                    f'[1:a]loudnorm=I={lufs}:TP=-2,afade=t=out:st={max(0, vid_dur - 3)}:d=3,alimiter=limit=0.89[a]',
                    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', a.out], check=True)
    print(a.out, loudness(a.out)); sys.exit()

labels = json.load(open(a.lines)); n = len(labels)
markers = json.load(open(os.path.join(a.dir, 'markers.json'))); at = {m['label']: m['at'] for m in markers}
missing = [l for l in labels if l not in at]
if missing: sys.exit(f'scene labels not in markers.json: {missing}\n  have: {list(at)}')
speed = json.load(open(a.speedups)) if a.speedups else []
def reel_time(t):                 # recording time → time in the sped-up cut
    if not speed: return t
    out = 0.0
    for s, e, f in speed:
        if t <= s: break
        out += (min(t, e) - s) / f
    return out

vo_dur = probe_dur(a.vo)
if a.cuts:
    cuts = [float(x) for x in a.cuts.split(',')]
    if len(cuts) == n: cuts.append(vo_dur)
else:
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', a.vo, '-af', f'silencedetect=noise={a.silence_db}dB:d={a.silence_min}', '-f', 'null', '-'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
    starts = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', r)]; ends = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r)]
    gaps = [(e - s, s, e) for s, e in zip(starts, ends) if s > 0.05 and e < vo_dur - 0.05]   # ignore leading/trailing silence
    if len(gaps) < n - 1: sys.exit(f'found only {len(gaps)} pauses for {n} lines: lower --silence-min / raise --silence-db, or pass --cuts')
    chosen = sorted(sorted(gaps, reverse=True)[:n - 1], key=lambda g: g[1])
    cuts = [0.0] + [round((s + e) / 2, 2) for _, s, e in chosen] + [vo_dur]
if len(cuts) != n + 1: sys.exit(f'need {n + 1} cut points for {n} lines, got {len(cuts)}')

starts, prev_end = [], 0.0
for i, lab in enumerate(labels):
    s = max(reel_time(at[lab]) + a.lead, prev_end + 0.15)          # never overlap the previous line
    starts.append(s); prev_end = s + cuts[i + 1] - cuts[i]
if a.timing_out: json.dump([[round(s, 3), round(cuts[i + 1] - cuts[i], 3), cuts[i]] for i, s in enumerate(starts)], open(a.timing_out, 'w'))
print('line  starts   length  scene')
for i, (lab, s) in enumerate(zip(labels, starts)):
    ln = cuts[i + 1] - cuts[i]; nxt = reel_time(at[labels[i + 1]]) if i + 1 < n else vid_dur
    late = s - (reel_time(at[lab]) + a.lead); over = s + ln - nxt
    note = (f'  ⚠ starts {late:.1f}s late' if late > 0.5 else '') + (f'  ⚠ runs {over:.1f}s past the next scene' if over > 0.5 else '')
    print(f'{i + 1:>3}  {s:6.2f}s  {ln:5.2f}s  {lab}{note}')
if prev_end > vid_dur: print(f'⚠ voice-over ends at {prev_end:.1f}s but the video is {vid_dur:.1f}s: slow some scenes down, or trim the script')

parts, outs = [], []
for i, s in enumerate(starts):
    c0, c1 = cuts[i], cuts[i + 1]
    parts.append(f'[1:a]atrim={c0}:{c1},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={max(0, c1 - c0 - 0.04)}:d=0.04,'
                 f'adelay={int(s * 1000)}|{int(s * 1000)}[v{i}]'); outs.append(f'[v{i}]')
inputs = ['-i', a.video, '-i', a.vo]
fc = ';'.join(parts) + ';' + ''.join(outs) + f'amix=inputs={n}:normalize=0,loudnorm=I={a.vo_lufs}:TP=-1.5:LRA=7'
if a.music:
    lufs = a.music_lufs if a.music_lufs is not None else -24
    inputs += ['-i', a.music]
    fc += ',asplit=2[vo][key];' \
          f'[2:a]loudnorm=I={lufs}:TP=-2,afade=t=out:st={max(0, vid_dur - 3)}:d=3[m];[m][key]sidechaincompress=threshold=0.02:ratio=4:attack=60:release=450[md];' \
          '[vo][md]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.89[a]'
else:
    fc += ',alimiter=limit=0.89[a]'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *inputs, '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy',
                '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', f'{vid_dur:.3f}', '-movflags', '+faststart', a.out], check=True)
print(a.out, loudness(a.out), 'cuts:', ','.join(f'{c:.2f}' for c in cuts))
