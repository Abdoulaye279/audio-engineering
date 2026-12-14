# audio-engineering

Turn a YouTube conversation into a book, with the speaker's name on every line.

## Layout

```
src/
├── asr/words.py              word timestamps (Whisper)
├── diarization/              turns, voice embeddings, clustering, short-turn check
└── render/                   book and transcript PDFs
recipes/building_anthropic/
├── run.sh                    stages 0–7
├── conf/speakers.json        anchors, names, roles
└── local/predictions.py      video-specific guesses
skills/learn-from-video/      transcript fetcher + assistant skill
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

## Results

| Check | Value |
|---|---|
| Turns | 358 |
| Timed to the word | 247 |
| Named by voice | 175 |
| Named in the book | 219 |
| Short-clip accuracy (confident) | 20/20 |
| Book | 41 pages, A5 |

- Very short interjections stay unnamed.
- New video: copy the recipe, redo `conf/` and `local/`.

## Reproducibility

- Pinned versions: `requirements.txt` (Python 3.13, CPU).
- Fixed models: Whisper `base.en`, `spkrec-ecapa-voxceleb`.
- No random seeds.

## Author

Abdoulaye KOITA · [@Abdoulaye279](https://github.com/Abdoulaye279)

## Rights

Code only. Videos, audio and subtitles belong to their authors.
