"""For each turn still predicted from context, ECAPA voice score against the 7 centroids.

Window = exact times (Whisper) when known, otherwise subtitle times. Output: fusion.json
"""
import json, os, sys
import numpy as np, soundfile as sf, torch
from speechbrain.inference.speaker import EncoderClassifier
CONF = json.load(open(os.environ.get("CONF", "conf/speakers.json"), encoding="utf-8"))
sys.path.insert(0, os.environ.get("LOCAL", "local"))  # recipe-specific predictions
from predictions import PREDICTED

V = json.load(open("voices.json", encoding="utf-8")); S = json.load(open("span.json"))
E = np.load("E.npy"); SPK = json.load(open("speakers.json"))
span = {i: s for i, s in zip(S["idx"], S["span"])}; pos = {i: k for k, i in enumerate(S["idx"])}
full = sorted(set(CONF["anchors"].values())) + [CONF["unlabelled_voice"]]
names = [n.split()[0] for n in full]  # predictions use first names
sure = {int(k): v[0].split()[0] for k, v in SPK.items() if v[2] >= 2 and v[1] > .1}
C = np.array([E[[pos[i] for i, n in sure.items() if n == nm]].mean(0) for nm in names])
C /= np.linalg.norm(C, axis=1, keepdims=True)
enc = EncoderClassifier.from_hparams("speechbrain/spkrec-ecapa-voxceleb", savedir="ecapa", run_opts={"device": "cpu"})
wav, SR = sf.read("building.wav", dtype="float32"); out = {}
with torch.no_grad():
    for i in PREDICTED:
        d, f = span.get(i, (V[i]["start"], V[i]["end"]))
        if f - d < 0.5:
            c = (d + f) / 2; d, f = c - 0.25, c + 0.25
        s = wav[int(d * SR):int(f * SR)]
        e = enc.encode_batch(torch.tensor(s)[None]).squeeze().numpy(); e /= np.linalg.norm(e)
        out[i] = {"scores": dict(zip(names, (C @ e).round(3).tolist())), "exact": i in span, "duration": round(f - d, 2)}
json.dump(out, open("fusion.json", "w"))
agree = sum(1 for i in PREDICTED if max(out[i]["scores"], key=out[i]["scores"].get) == PREDICTED[i])
print("context prediction = voice's first choice:", agree, "/", len(PREDICTED))
