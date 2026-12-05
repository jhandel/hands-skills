"""Shorten frozen stretches (slow server loads) in a recording: any frame gap over MAX s becomes KEEP s; markers shift to match.
   python trimgaps.py REEL_DIR [REEL_DIR ...] [--max 6] [--keep 1.2]
   Works from frames.json.orig / markers.json.orig (made on first run; a fresh recording replaces them).
   keepgaps.json in a reel folder lists intended holds to leave alone, as [[from, to], ...] in raw recording seconds."""
# Portable on Windows/macOS/Linux: UTF-8 files and console output whatever the system code page.
import functools, sys
open = functools.partial(open, encoding='utf-8')
for _s in (sys.stdout, sys.stderr): _s.reconfigure(encoding='utf-8', errors='replace')
import argparse,json,shutil,os
ap=argparse.ArgumentParser();ap.add_argument('dirs',nargs='+');ap.add_argument('--max',type=float,default=6.0);ap.add_argument('--keep',type=float,default=1.2)
A=ap.parse_args();MAX,KEEP=A.max,A.keep
for d in A.dirs:
    fp,mp=os.path.join(d,'frames.json'),os.path.join(d,'markers.json')
    stamp=os.path.join(d,'.trimmed')
    # A new recording rewrites frames.json after the last trim: keep that as the fresh original.
    if not os.path.exists(fp+'.orig') or not os.path.exists(stamp) or os.path.getmtime(fp)>os.path.getmtime(stamp):
        shutil.copy(fp,fp+'.orig'); shutil.copy(mp,mp+'.orig')
    f=json.load(open(fp+'.orig'));m=json.load(open(mp+'.orig'));t0=f[0]['t']
    for x in m: x['at']=max(0,x['at'])
    kp=os.path.join(d,'keepgaps.json');keep=json.load(open(kp)) if os.path.exists(kp) else []  # [[from,to]] raw secs: intended holds
    cuts=[];shift=0;out=[]
    for i,fr in enumerate(f):
        if i and fr['t']-f[i-1]['t']>MAX and not any(a<=f[i-1]['t']-t0<=b for a,b in keep):
            cut=fr['t']-f[i-1]['t']-KEEP;cuts.append((f[i-1]['t']-t0,cut));shift+=cut
        out.append({**fr,'t':fr['t']-shift})
    def moved(at):
        out=at
        for s,c in cuts:
            if at>=s+c+KEEP: out-=c            # scene starts after the stall
            elif at>s+KEEP: out-=at-(s+KEEP)   # scene starts inside the stall
        return round(out,2)
    for x in m: x['at']=moved(x['at'])
    json.dump(out,open(fp,'w'));json.dump(m,open(mp,'w'),indent=1)
    open(stamp,'w').close()
    print(d,'removed',[(round(s,1),round(c,1)) for s,c in cuts])
