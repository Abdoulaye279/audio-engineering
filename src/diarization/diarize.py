"""Step 4: assign each turn of a conversation to a voice, from the audio and json3 subtitles.

Usage: python diarize.py building.m4a building.en.json3 voices.json
Names come from anchor turns (on-screen name captions), read from $CONF.
"""
import json, os, re, subprocess, sys
import numpy as np
from resemblyzer import VoiceEncoder

CONF = json.load(open(os.environ.get("CONF", "conf/speakers.json"), encoding="utf-8"))
# turn index -> name, from the name captions shown on screen
ANCHORS = {int(k): v for k, v in CONF["anchors"].items()}
SR = 16000


def turns(json3):
    """Same split as the book (a "- " = change of speaker), with start/end in seconds."""
    text, marks = "", []  # marks: (position in the text, start s, end s)
    for ev in json.load(open(json3, encoding="utf-8")).get("events", []):
        t = "".join(s.get("utf8", "") for s in ev.get("segs", [])).replace("\n", " ").strip()
        if not t:
            continue
        if text:
            text += " "
        d = ev.get("tStartMs", 0) / 1000
        marks.append((len(text), d, d + ev.get("dDurationMs", 0) / 1000))
        text += t
    text = re.sub(r"\s+", " ", text)  # like the book; shifts positions only slightly
    pos = np.array([m[0] for m in marks])

    def time_at(i):  # position -> seconds, interpolated inside the subtitle that holds it
        k = max(int(np.searchsorted(pos, i, "right")) - 1, 0)
        a, d, f = marks[k]
        b = marks[k + 1][0] if k + 1 < len(marks) else len(text)
        return d + (f - d) * min(max((i - a) / max(b - a, 1), 0), 1)

    ms = list(re.finditer(r"(?:^|\s)- (?=[A-Z\"'(])", text))
    pieces = zip([0] + [m.end() for m in ms], [m.start() for m in ms] + [len(text)])
    return [{"text": text[a:b].strip(), "start": time_at(a), "end": time_at(b)}
            for a, b in pieces if text[a:b].strip()]


def audio(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def assign(reps, wav):
    enc = VoiceEncoder("cpu", verbose=False)
    E = np.zeros((len(reps), 256))
    ok = np.zeros(len(reps), bool)
    for i, r in enumerate(reps):
        s = wav[int(r["start"] * SR):int(r["end"] * SR)]
        if len(s) >= 1.0 * SR:  # too short for a reliable voice ("Yeah.")
            E[i] = enc.embed_utterance(s / (np.abs(s).max() + 1e-9))
            ok[i] = True
    names = sorted(set(ANCHORS.values()))
    for i in ANCHORS:
        assert ok[i], f"anchor turn {i} too short"
    C = np.array([E[[i for i, n in ANCHORS.items() if n == name]].mean(0) for name in names])
    for _ in range(10):  # k-means seeded with the anchors, anchors fixed
        S = E @ (C / np.linalg.norm(C, axis=1, keepdims=True)).T
        lab = S.argmax(1)
        srt = np.sort(S, 1)
        sure = ok & (srt[:, -1] > 0.75) & (srt[:, -1] - srt[:, -2] > 0.05)
        for i, n in ANCHORS.items():
            lab[i], sure[i] = names.index(n), True
        C = np.array([E[sure & (lab == k)].mean(0) for k in range(len(names))])
    for i, r in enumerate(reps):
        r["speaker"] = names[lab[i]] if sure[i] else None
        r["sim"] = round(float(srt[i, -1]), 3) if ok[i] else None
        r["margin"] = round(float(srt[i, -1] - srt[i, -2]), 3) if ok[i] else None
    return reps


if __name__ == "__main__":
    m4a, j3, out = sys.argv[1:4]
    reps = turns(j3)
    for i, n in ANCHORS.items():  # safeguard: anchors land on the right turns
        print(i, n, "|", reps[i]["text"][:60])
    reps = assign(reps, audio(m4a))
    json.dump(reps, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    from collections import Counter
    print(len(reps), "turns", Counter(r["speaker"] for r in reps))
