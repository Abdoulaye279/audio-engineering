"""Word-level speech recognition (faster-whisper) -> exact time of each word (words.json)."""
import json
import soundfile as sf
from faster_whisper import WhisperModel

m = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=2)
a, _ = sf.read("building.wav", dtype="float32")
segs, _ = m.transcribe(a, word_timestamps=True, vad_filter=False, beam_size=1)
words = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
json.dump(words, open("words.json", "w"))
print(len(words), "words")
