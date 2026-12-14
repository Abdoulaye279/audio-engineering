# audio-engineering

Turn a YouTube conversation into a book, with the speaker's name on every line.

## Layout

```
src/
├── asr/                      word timestamps (Whisper), WER/CER
├── diarization/              turns, voice embeddings, clustering, short-turn check
└── render/                   book and transcript PDFs
recipes/building_anthropic/
├── run.sh                    stages 0–8
├── conf/speakers.json        anchors, names, roles
└── local/predictions.py      video-specific guesses
tools/                        transcript fetcher
demo/app.py                   Gradio demo
```

## Quick start

```
pip install -r requirements.txt     # + ffmpeg
cd recipes/building_anthropic
./run.sh                            # all stages
./run.sh --stage 5 --stop-stage 7   # resume
```

## Stages

| # | Step | Tool |
|---|---|---|
| 0 | Transcript | yt-dlp |
| 1 | Audio + timed subtitles | yt-dlp, ffmpeg |
| 2 | Word timestamps | faster-whisper |
| 3 | Turns + first pass | Resemblyzer |
| 4 | Voice embeddings | SpeechBrain ECAPA |
| 5 | Speaker clustering | scikit-learn |
| 6 | Short-turn check | ECAPA + context |
| 7 | Book | ReportLab |
| 8 | ASR evaluation (WER/CER) | jiwer |

## Demo

```
python demo/app.py
```

- Upload or record audio, pick a Whisper model (downloaded from the Hugging Face Hub).
- Get the transcript with word timestamps.
- Paste a reference to get WER/CER.

## Results

| Check | Value |
|---|---|
| ASR WER / CER (Whisper `base.en`) | 10.3 % / 7.6 % |
| Turns | 358 |
| Timed to the word | 247 |
| Named by voice | 175 |
| Named in the book | 219 |
| Short-clip accuracy (confident) | 20/20 |
| Book | 41 pages, A5 · [book.pdf](recipes/building_anthropic/book.pdf) |

- WER is measured against the author's subtitles, which are not fully verbatim.
- Very short interjections stay unnamed.
- New video: copy the recipe, redo `conf/` and `local/`.

## Reproducibility

- Pinned versions: `requirements.txt` (Python 3.13, CPU).
- Fixed models: Whisper `base.en`, `spkrec-ecapa-voxceleb`.
- No random seeds.

## Author

Abdoulaye KOITA · [@Abdoulaye279](https://github.com/Abdoulaye279)

## Rights

Videos, audio and subtitles belong to their authors. The book is shared with permission.
