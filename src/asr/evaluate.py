"""WER/CER of the ASR output against the author's subtitles.

Usage: python evaluate.py building.en.json3 words.json [metrics.json]
"""
import json, re, sys
import jiwer


def normalize(text):
    text = re.sub(r"\[[^\]]*\]", " ", text.lower())  # drop [music], [laughs]
    text = re.sub(r"[^a-z0-9' ]+", " ", text.replace("\n", " "))
    return re.sub(r"\s+", " ", text).strip()


def subtitles_text(json3):
    events = json.load(open(json3, encoding="utf-8")).get("events", [])
    return " ".join("".join(s.get("utf8", "") for s in ev.get("segs", [])) for ev in events)


if __name__ == "__main__":
    ref = normalize(subtitles_text(sys.argv[1]))
    hyp = normalize(" ".join(w for w, _, _ in json.load(open(sys.argv[2]))))
    m = {"wer": round(jiwer.wer(ref, hyp), 4), "cer": round(jiwer.cer(ref, hyp), 4),
         "ref_words": len(ref.split()), "hyp_words": len(hyp.split())}
    print(json.dumps(m))
    if len(sys.argv) > 3:
        json.dump(m, open(sys.argv[3], "w"), indent=1)
