"""python flagship/record.py <case dir> [speed]: narration (Kokoro am_michael) + timing.json + shot cut list"""
import sys, json, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pipeline")); import voice, soundfile as sf
c = sys.argv[1]; sp = float(sys.argv[2]) if len(sys.argv) > 2 else 1.06; s = json.load(open(f"{c}/script.json"))
w, t, tot = voice.synth([{"say": a[1], "pause": a[2]} for a in s], f"{c}/voice.wav", speed=sp); a, r = sf.read(f"{c}/voice.wav"); sf.write(f"{c}/voice.flac", a, r); os.remove(f"{c}/voice.wav")
n = round(tot * 30); cuts, last = {}, None
for (sh, *_), (x, y) in zip(s, t):
    if sh != last: cuts[sh] = 0 if last is None else round((x - .06) * 30); last = sh
k = list(cuts); json.dump({"times": t, "total": n / 30, "frames": n, "cuts": {q: [cuts[q], cuts[k[i + 1]] if i + 1 < len(k) else n] for i, q in enumerate(k)}}, open(f"{c}/timing.json", "w"), indent=0)
for a, x in zip(s, t): print(a[0], round(x[0], 2), round(x[1], 2), a[1][:46])
print(tot, n)
