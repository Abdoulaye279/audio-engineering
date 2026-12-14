"""Align subtitles with Whisper words, then compute an ECAPA voice embedding per turn.

Inputs: voices.json (diarize.py), words.json (words.py), building.wav. Outputs: E.npy, span.json
"""
import difflib, json, re
import numpy as np, soundfile as sf, torch
from speechbrain.inference.speaker import EncoderClassifier

V = json.load(open("voices.json", encoding="utf-8")); W = json.load(open("words.json"))
wav, SR = sf.read("building.wav", dtype="float32")
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())
sub, owner = [], []
for i, r in enumerate(V):
    for w in r["text"].split():
        if norm(w):
            sub.append(norm(w)); owner.append(i)
span = {}  # turn -> [first word start, last word end]
for a, b, n in difflib.SequenceMatcher(None, sub, [norm(w) for w, _, _ in W], autojunk=False).get_matching_blocks():
    for k in range(n):
        i, (_, d, f) = owner[a + k], W[b + k]
        s = span.setdefault(i, [d, f]); s[0] = min(s[0], d); s[1] = max(s[1], f)
enc = EncoderClassifier.from_hparams("speechbrain/spkrec-ecapa-voxceleb", savedir="ecapa", run_opts={"device": "cpu"})
torch.set_num_threads(2)
idx = sorted(span); E = []
with torch.no_grad():
    for i in idx:
        d, f = span[i]; f = min(f, d + 15)  # 15 s is enough for a voice, and much faster
        s = wav[max(int((d - .05) * SR), 0):int((f + .05) * SR)]
        e = enc.encode_batch(torch.tensor(s)[None]).squeeze().numpy(); E.append(e / np.linalg.norm(e))
np.save("E.npy", np.array(E)); json.dump({"idx": idx, "span": [span[i] for i in idx]}, open("span.json", "w"))
print(len(idx), "embeddings")
