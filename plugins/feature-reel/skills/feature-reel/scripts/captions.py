"""Write YouTube captions (.srt) and a plain transcript (.txt) for a narrated reel.

   python vo_mix.py ... --timing-out timing.json          # records where each line plays in the video
   python captions.py --script script.txt --timing timing.json --vo vo-take1.mp3 --out reel [--title "Video title"]
   → reel.srt and reel.txt

script.txt: the lines as viewers should read them, one per paragraph, same count and order as the TTS text. It can
differ from the spoken spelling ("example.org" on screen, "example dot org" in the TTS text).
Each line is timed to where its narration plays, trimmed to the speech (needs --vo), and split at sentence and clause
breaks into cues of at most two 42-character rows.
YouTube Studio: Subtitles → Add language → Upload file → With timing (the .srt), or Without timing (the .txt)."""
import functools, sys
open = functools.partial(open, encoding='utf-8')
for _s in (sys.stdout, sys.stderr): _s.reconfigure(encoding='utf-8', errors='replace')
import argparse, json, re, subprocess, textwrap

ap = argparse.ArgumentParser()
ap.add_argument('--script', required=True); ap.add_argument('--timing', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--vo', help='the take used in the mix, to trim cues to the speech'); ap.add_argument('--title')
a = ap.parse_args()

texts = [re.sub(r'\s+', ' ', p).strip() for p in re.split(r'\n\s*\n', open(a.script).read()) if p.strip()]
timing = json.load(open(a.timing))
if len(texts) != len(timing): sys.exit(f'{a.script} has {len(texts)} lines but {a.timing} has {len(timing)}')

def speech_span(c0, ln):
    """Seconds of leading and trailing silence inside the take's segment for this line."""
    if not a.vo: return 0.0, 0.0
    r = subprocess.run(['ffmpeg', '-hide_banner', '-ss', str(c0), '-t', str(ln), '-i', a.vo, '-af', 'silencedetect=noise=-36dB:d=0.05',
                        '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
    ss = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', r)]; es = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r)]
    lead = es[0] if ss and ss[0] < 0.02 and es else 0.0
    tail = ln - ss[-1] if ss and len(ss) > len(es) else 0.0
    return lead, max(0.0, tail)

def chunks(text, limit=84):
    out = []
    for sent in re.split(r'(?<=[.;:?!])\s+', text):
        while len(sent) > limit:
            cut = max((m.end() for m in re.finditer(r'[,;:]\s', sent[:limit])), default=0) or sent.rfind(' ', 0, limit)
            out.append(sent[:cut].strip()); sent = sent[cut:].strip()
        if sent: out.append(sent)
    return out

def ts(t):
    ms = int(round(t * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'

cues = []
for entry, text in zip(timing, texts):
    start, ln = entry[0], entry[1]; c0 = entry[2] if len(entry) > 2 else 0.0
    lead, tail = speech_span(c0, ln)
    t0, t1 = start + lead, start + ln - tail
    parts = chunks(text); total = sum(len(p) for p in parts); t = t0
    for p in parts:
        d = (t1 - t0) * len(p) / total
        cues.append((t, t + d, '\n'.join(textwrap.wrap(p, 42, break_on_hyphens=False)))); t += d
srt = '\n'.join(f'{i}\n{ts(s)} --> {ts(min(e, cues[i][0] - 0.02) if i < len(cues) else e + 0.4)}\n{x}\n'
                for i, (s, e, x) in enumerate(cues, 1))
open(a.out + '.srt', 'w').write(srt)
open(a.out + '.txt', 'w').write((f'{a.title}\n\n' if a.title else '') + '\n\n'.join(texts) + '\n')
print(f'{a.out}.srt: {len(cues)} cues, last ends {cues[-1][1]:.1f}s;  {a.out}.txt')
