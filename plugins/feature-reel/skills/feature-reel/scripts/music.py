"""Original, royalty-free music bed for a feature reel (synthesised here, no samples).
   python music.py <seconds> out.wav
Gentle D-major loop (D add9 - A/C# - Bm7 - Gmaj7) at 70 bpm: soft pad, mellow FM keys
arpeggio, quiet sine bass, stereo reverb. No drums or lead melody, so a voice-over sits on top."""
import sys, numpy as np
for _s in (sys.stdout, sys.stderr): _s.reconfigure(encoding='utf-8', errors='replace')
from scipy.signal import fftconvolve, butter, sosfilt

SR = 48000
dur = float(sys.argv[1]); out = sys.argv[2]
BPM = 70; beat = 60 / BPM; bar = 4 * beat
rng = np.random.default_rng(7)
N = int((dur + 1) * SR)
L = np.zeros(N); R = np.zeros(N)

def hz(m): return 440 * 2 ** ((m - 69) / 12)
# MIDI voicings
D2, Cs2, B1, G1 = 38, 37, 35, 31
CHORDS = [  # pad voicing, arpeggio tones, bass
    ([50, 57, 64, 66], [62, 66, 69, 71, 74, 76], D2),       # D add9
    ([49, 57, 64, 69], [61, 64, 69, 71, 73, 76], Cs2),      # A/C#
    ([47, 54, 62, 69], [59, 62, 66, 69, 71, 74], B1),       # Bm7
    ([43, 50, 59, 66], [59, 62, 66, 67, 71, 74], G1),       # Gmaj7
]
FINAL = ([50, 57, 62, 66, 69], [62, 66, 69, 74, 78], D2)

def add(sig, start, pan=0.0):
    i = int(start * SR); j = min(N, i + len(sig))
    if j <= i: return
    s = sig[:j - i]
    L[i:j] += s * np.sqrt((1 - pan) / 2); R[i:j] += s * np.sqrt((1 + pan) / 2)

def pad_note(m, length, amp):
    t = np.arange(int((length + 2.0) * SR)) / SR
    f = hz(m); s = np.zeros_like(t)
    for cents, ph in ((-5, 0.0), (0, 1.3), (5, 2.1)):
        ff = f * 2 ** (cents / 1200)
        for n in range(1, 7):
            if ff * n > 6000: break
            s += np.sin(2 * np.pi * ff * n * t + ph * n) / n ** 1.6
    att, rel = 1.4, 2.0
    env = np.minimum(1, t / att) * np.where(t < length, 1, np.exp(-(t - length) / (rel / 4)))
    env *= 1 + 0.08 * np.sin(2 * np.pi * 0.2 * t + m)
    return s * env * amp / 3

def ep_note(m, amp, length=2.6):
    t = np.arange(int(length * SR)) / SR
    f = hz(m)
    idx = 1.1 * np.exp(-t / 0.35) + 0.15
    s = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    s += 0.18 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.25)
    env = np.minimum(1, t / 0.006) * np.exp(-t / 0.9)
    env *= np.minimum(1, (length - t) / 0.3)
    return s * env * amp

def bass_note(m, length, amp):
    t = np.arange(int((length + 0.8) * SR)) / SR
    f = hz(m)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sin(2 * np.pi * 3 * f * t)
    env = np.minimum(1, t / 0.08) * np.where(t < length, np.exp(-t / 3.0), np.exp(-length / 3.0) * np.exp(-(t - length) / 0.2))
    return s * env * amp

# Layout: progression bars, then a ringing final D chord.
tail = 5.0
nbars = max(4, int((dur - tail) // bar))
start_idx = (3 - (nbars - 1)) % 4           # make the last progression bar the G chord (IV -> I ending)
ARP = [0, 2, 1, 3, 2, 4, 3, 5]              # eighth-note pattern indices into the arpeggio tones
for b in range(nbars):
    t0 = b * bar
    pad, arp, bass = CHORDS[(start_idx + b) % 4]
    for k, m in enumerate(pad):
        add(pad_note(m, bar, 0.055), t0, pan=(-0.6, 0.6, -0.3, 0.3)[k % 4])
    if b >= 2:                                # keys enter after a 2-bar pad intro
        fade = min(1, (b - 1) / 2)
        for e, ai in enumerate(ARP):
            if b % 4 == 3 and e == 7: continue          # breathe before the loop turns
            vel = (0.9 if e % 2 == 0 else 0.62) * (1 + 0.08 * rng.standard_normal())
            jitter = 0.008 * rng.standard_normal()
            add(ep_note(arp[ai], 0.07 * vel * fade), t0 + e * beat / 2 + jitter, pan=(-0.25 if e % 2 else 0.25))
    if b >= 4:                                # bass enters bar 5
        add(bass_note(bass, bar * 0.95, 0.055), t0)
    if b >= 8 and b % 2 == 0:                 # soft high "sparkle" on alternate chord changes
        add(ep_note(arp[-1] + 12, 0.022, 3.0), t0 + 0.02, pan=0.5)

tf = nbars * bar
pad, arp, bass = FINAL
for k, m in enumerate(pad):
    add(pad_note(m, tail - 1.5, 0.05), tf, pan=(-0.6, 0.6, -0.3, 0.3, 0)[k])
for k, m in enumerate(arp):                   # gentle rolled chord
    add(ep_note(m, 0.06, 5.0), tf + k * 0.09, pan=-0.3 + 0.15 * k)
add(bass_note(bass, tail - 1.0, 0.05), tf)

# Stereo reverb: decorrelated exponentially decaying noise, darkened.
def ir(seed):
    r = np.random.default_rng(seed)
    t = np.arange(int(2.8 * SR)) / SR
    h = r.standard_normal(len(t)) * np.exp(-t / 0.55)
    h = sosfilt(butter(2, 4500, 'low', fs=SR, output='sos'), h)
    h[: int(0.02 * SR)] = 0                   # 20 ms pre-delay
    return h / np.sqrt(np.sum(h ** 2))
dry = np.stack([L, R])
wet = np.stack([fftconvolve(L, ir(1))[:N], fftconvolve(R, ir(2))[:N]])
mix = dry + 0.45 * wet
mix = sosfilt(butter(2, 40, 'high', fs=SR, output='sos'), mix)   # clear sub rumble
mix = mix[:, : int(dur * SR)]
# fades
n = mix.shape[1]; fi = int(1.5 * SR); fo = int(3.0 * SR)
mix[:, :fi] *= np.linspace(0, 1, fi) ** 2
mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
mix /= np.max(np.abs(mix)) / 0.7
import wave
pcm = (np.clip(mix.T, -1, 1) * 32767).astype('<i2')
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print(out, f'{n / SR:.2f}s', f'{nbars} bars + final chord at {tf:.1f}s')
