#!/usr/bin/env python3
"""Fetch YouTube transcripts (without downloading the video) or list videos.

Usage:
  python transcript.py read URL [URL ...] [--dir DIR]
  python transcript.py list "playlist or channel URL" [--max 20] [--max-duration 600]
  python transcript.py list "ytsearch:keywords" [--max 10] [--max-duration 600]
  Option to put before read/list: --cookies-from-browser chrome|edge|firefox

"read" output: one .txt file per video (title, channel, date, duration, link,
subtitle type, then the text with a [mm:ss] marker) and the same text on screen.
If no transcript is found, the line starts with NO_TRANSCRIPT.
"""
import argparse
import json
import re
import sys
from pathlib import Path

try:
    import yt_dlp
except ImportError:
    sys.exit("yt-dlp is not installed: run  python -m pip install -U yt-dlp")

if hasattr(sys.stdout, "reconfigure"):  # correct accents in the Windows terminal
    sys.stdout.reconfigure(encoding="utf-8")


class _Silent:
    def debug(self, msg): pass
    def warning(self, msg): pass
    def error(self, msg): pass


OPTS = {"quiet": True, "no_warnings": True, "skip_download": True, "logger": _Silent()}


def hms(sec):
    sec = int(sec or 0)
    h, m, s = sec // 3600, sec % 3600 // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def readable_date(d):
    return f"{d[:4]}-{d[4:6]}-{d[6:8]}" if d and len(d) == 8 else (d or "?")


def pick_tracks(info):
    """Order: the video's language, then French, then English; author-written before automatic."""
    video_lang = (info.get("language") or "").split("-")[0]
    order = list(dict.fromkeys(l for l in (video_lang, "fr", "en") if l))
    for kind, tracks in (("author-written", info.get("subtitles") or {}),
                         ("automatic", info.get("automatic_captions") or {})):
        for lang in order:
            # accept "fr", "fr-FR"... but not machine translations such as "fr-en"
            candidates = [k for k in tracks if k == lang or re.fullmatch(rf"{lang}-[A-Z]{{2}}", k)]
            if kind == "automatic":
                candidates = [k for k in tracks if k == lang or k == f"{lang}-orig"] or candidates
            for key in candidates:
                fmt = next((f for f in tracks[key] if f.get("ext") == "json3"), None)
                if fmt:
                    yield kind, key, fmt["url"]


def json3_segments(data):
    """List of (start_in_s, text) without the repetitions of automatic captions."""
    segs = []
    for ev in data.get("events", []):
        if "segs" not in ev:
            continue
        text = "".join(s.get("utf8", "") for s in ev["segs"]).replace("\n", " ").strip()
        if not text:
            continue
        if segs and (text == segs[-1][1] or segs[-1][1].endswith(text)):
            continue
        segs.append((ev.get("tStartMs", 0) / 1000, text))
    return segs


def group(segs, step):
    """One paragraph per `step` seconds, with a time marker."""
    blocks, start, current = [], None, []
    for t, text in segs:
        if start is None:
            start = t
        if t - start >= step and current:
            blocks.append((start, " ".join(current)))
            start, current = t, []
        current.append(text)
    if current:
        blocks.append((start, " ".join(current)))
    # no backslash inside f-string braces: refused before Python 3.12
    return ["[" + hms(t) + "] " + re.sub(r"\s+", " ", x) for t, x in blocks]


def read(url, folder):
    with yt_dlp.YoutubeDL(OPTS) as ydl:
        try:
            info = ydl.extract_info(url, download=False)
        except Exception as e:
            return f"NO_TRANSCRIPT {url} : YouTube refused access ({str(e)[:200]})"
        header = [
            f"Title : {info.get('title')}",
            f"Channel : {info.get('channel') or info.get('uploader')}",
            f"Date : {readable_date(info.get('upload_date'))}",
            f"Duration : {hms(info.get('duration'))}",
            f"Link : {info.get('webpage_url') or url}",
        ]
        # one language requested at a time: stop at the first one that answers
        for kind, lang, sub_url in pick_tracks(info):
            try:
                data = json.loads(ydl.urlopen(sub_url).read().decode("utf-8"))
            except Exception:
                continue
            segs = json3_segments(data)
            if not segs:
                continue
            step = 10 if (info.get("duration") or 0) < 180 else 30
            header += [f"Subtitles : {kind} ({lang})", ""]
            text = "\n".join(header + group(segs, step))
            name = re.sub(r'[\\/:*?"<>|]', "", info.get("title") or info["id"])[:80].strip()
            path = Path(folder) / f"{name} [{info['id']}].txt"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            return f"FILE {path}\n{text}"
        return ("NO_TRANSCRIPT " + "\n".join(header) +
                "\nNo usable subtitles (video language, French or English).")


def list_videos(source, max_n, max_duration):
    if not source.startswith(("http", "ytsearch")):
        source = f"ytsearch{max_n * 2 if max_duration else max_n}:{source}"
    with yt_dlp.YoutubeDL({**OPTS, "extract_flat": "in_playlist", "playlistend": max_n * 3}) as ydl:
        res = ydl.extract_info(source, download=False)
    entries = [e for e in (res.get("entries") or []) if e]
    lines, n = [], 0
    with yt_dlp.YoutubeDL(OPTS) as ydl:
        for e in entries:
            if n >= max_n:
                break
            url = e.get("url") or e.get("webpage_url") or f"https://www.youtube.com/watch?v={e.get('id')}"
            # if the channel, views or duration are missing, fetch the full record
            if not (e.get("channel") or e.get("uploader")) or e.get("view_count") is None or not e.get("duration"):
                try:
                    e = {**e, **ydl.extract_info(url, download=False)}
                except Exception:
                    pass
            if max_duration and (e.get("duration") or 0) > max_duration:
                continue
            n += 1
            views = e.get("view_count")
            lines.append(f"{n}. {e.get('title')} | {e.get('channel') or e.get('uploader') or '?'} | "
                         f"{hms(e.get('duration'))} | {f'{views:,}' if views is not None else '?'} views | {url}")
    return "\n".join(lines) or "No videos found."


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cookies-from-browser", metavar="BROWSER",
                   help="if YouTube asks to prove you are not a bot: chrome, edge or firefox")
    sp = p.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("read")
    a.add_argument("urls", nargs="+")
    a.add_argument("--dir", default="transcripts")
    b = sp.add_parser("list")
    b.add_argument("source")
    b.add_argument("--max", type=int, default=20)
    b.add_argument("--max-duration", type=int, default=0, help="in seconds")
    args = p.parse_args()
    if args.cookies_from_browser:
        OPTS["cookiesfrombrowser"] = (args.cookies_from_browser,)
    if args.cmd == "read":
        print("\n\n".join(read(u, args.dir) for u in args.urls))
    else:
        print(list_videos(args.source, args.max, args.max_duration))
