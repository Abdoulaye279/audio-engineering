"""Gradio demo: speech to text with word timestamps, plus WER/CER against an optional reference.

Run: python demo/app.py   (models are downloaded from the Hugging Face Hub on first use)
"""
import subprocess
import sys
from pathlib import Path
from functools import lru_cache

import gradio as gr
import jiwer
import numpy as np
from faster_whisper import WhisperModel

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "asr"))
from evaluate import normalize  # same normalisation as the benchmark

MODELS = ["tiny", "base", "small", "medium", "large-v3"]


@lru_cache(maxsize=2)
def load(name):
    return WhisperModel(name, device="cpu", compute_type="int8")


def decode(path):
    # ffmpeg reads any format the browser records or uploads; avoids PyAV version clashes
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def transcribe(audio, model_name, language, reference):
    if not audio:
        return "", [], ""
    segs, info = load(model_name).transcribe(decode(audio), word_timestamps=True,
                                             language=language or None, beam_size=1)
    words = [(w.word.strip(), round(float(w.start), 2), round(float(w.end), 2)) for s in segs for w in s.words]
    text = " ".join(w for w, _, _ in words)
    score = ""
    if reference and reference.strip():
        ref, hyp = normalize(reference), normalize(text)
        score = f"WER {jiwer.wer(ref, hyp):.1%} · CER {jiwer.cer(ref, hyp):.1%}"
    return f"[{info.language}] {text}", [list(w) for w in words], score


demo = gr.Interface(
    fn=transcribe,
    inputs=[gr.Audio(type="filepath", label="Audio"),
            gr.Dropdown(MODELS, value="base", label="Whisper model"),
            gr.Textbox(label="Language code (empty = auto)", placeholder="en, fr, sw, …"),
            gr.Textbox(label="Reference transcript (optional, for WER/CER)", lines=3)],
    outputs=[gr.Textbox(label="Transcript"),
             gr.Dataframe(headers=["word", "start (s)", "end (s)"], label="Word timestamps"),
             gr.Textbox(label="Score")],
    title="Speech to text with word timestamps",
)

if __name__ == "__main__":
    demo.launch()
