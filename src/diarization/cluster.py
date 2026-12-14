"""Final speaker classification (ECAPA): the anchors give N voices, clustering finds one more with no anchor.

Inputs: voices.json (diarize.py), span.json + E.npy (embeddings.py), $CONF. Output: speakers.json
"""
import json, os
import numpy as np
from sklearn.cluster import AgglomerativeClustering

CONF = json.load(open(os.environ.get("CONF", "conf/speakers.json"), encoding="utf-8"))
ANCHORS = {int(k): v for k, v in CONF["anchors"].items()}
EXTRA = CONF["unlabelled_voice"]
V = json.load(open("voices.json", encoding="utf-8"))
S = json.load(open("span.json"))
E = np.load("E.npy")
idx = S["idx"]; pos = {i: k for k, i in enumerate(idx)}
dur = np.array([f - d for d, f in S["span"]])

# extra voice: the cluster (over turns >= 2 s) that holds no anchor
L = dur >= 2.0; ii = np.array(idx)[L]
lab = AgglomerativeClustering(n_clusters=len(set(ANCHORS.values())) + 1, metric="cosine", linkage="average").fit_predict(E[L])
with_anchor = {int(lab[list(ii).index(a)]) for a in ANCHORS if a in ii}
g7 = [int(i) for i, l in zip(ii, lab) if l not in with_anchor]

names = sorted(set(ANCHORS.values())) + [EXTRA]
seed = {i: V[i]["speaker"] for i in idx if V[i]["speaker"] and i not in g7 and dur[pos[i]] >= 2}
seed.update(ANCHORS); seed.update({i: EXTRA for i in g7})
C = np.array([E[[pos[i] for i, n in seed.items() if n == nm]].mean(0) for nm in names])
C /= np.linalg.norm(C, axis=1, keepdims=True)

out = {}
for i in idx:
    sc = C @ E[pos[i]]; o = np.sort(sc)
    out[str(i)] = (names[int(sc.argmax())], float(o[-1] - o[-2]), float(dur[pos[i]]))
json.dump(out, open("speakers.json", "w"))
print(len(out), "turns classified")
