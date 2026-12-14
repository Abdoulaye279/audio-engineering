---
name: learn-from-video
description: Turns one or more YouTube videos (links, playlist, channel or search) into a new skill based only on what the videos teach. Use it when the user gives YouTube links and wants to "learn", "remember" or "make a skill from" these videos, or asks to find the best videos on a topic to extract a method.
---

# Learn from a video

This skill fetches the transcript of YouTube videos, extracts what they teach, then writes a new skill to `<skills-dir>/<skill-name>/SKILL.md` once the user agrees (`<skills-dir>` is the folder where your assistant keeps its skills).

The script `scripts/transcript.py` (in this skill's folder) does all the work with YouTube. It needs Python and yt-dlp. If yt-dlp is missing, install it with `python -m pip install -U yt-dlp` and explain in one sentence: "I'm installing yt-dlp, the tool that reads YouTube subtitles without downloading the video."

## Step 1 — Identify what the user gives

- **One or more video links** → go to step 3.
- **A playlist, a channel or a search** ("find the 10 best videos on…") → step 2.

## Step 2 — List and let the user choose

Run:

```
python "<this skill's folder>/scripts/transcript.py" list "<playlist or channel link>" --max 20
python "<this skill's folder>/scripts/transcript.py" list "ytsearch:<keywords>" --max 10
```

- 20 videos at most by default, or the number requested.
- If the user gives a maximum duration ("under 10 minutes"), add `--max-duration <seconds>` (600 for 10 min).
- The script fetches the channel, duration or views itself when they are missing.
- Show the list (title, channel, duration, views) and **wait for the user to choose** before reading anything.

## Step 3 — Fetch the transcripts

```
python "<this skill's folder>/scripts/transcript.py" read <URL1> <URL2> ... --dir "<working folder>/transcripts"
```

The script:
- never downloads the video, only the subtitles;
- takes author-written subtitles first, otherwise automatic ones;
- requests one language at a time: the video's language, then French, then English;
- removes the repetitions of automatic captions;
- places a `[mm:ss]` marker about every 30 s (every 10 s if the video is shorter than 3 min);
- writes the title, channel, date, duration, link and subtitle type at the top.

**If a line starts with `NO_TRANSCRIPT`**: tell the user clearly which video is affected and why (no subtitles, or YouTube is blocking). Ask them to paste the transcript by hand (on YouTube: "…" under the video → "Show transcript"). If YouTube asks to "prove you're not a bot", offer to rerun with `--cookies-from-browser chrome` (or `edge`, `firefox`) placed before `read`. This option uses the user's YouTube session in their browser. Never invent the content of a video that was not read.

## Step 4 — Read and extract

Read the **whole** transcript of each video, not just the beginning. Extract, with the minute where it is said:

- the method and its **steps in order**;
- the **rules** and principles;
- the **numbers** (thresholds, durations, quantities, percentages);
- the **examples** given;
- the **set phrases** to reuse;
- the **mistakes to avoid**.

Strict rules:
- **Invent nothing.** What the videos don't say does not go into the skill, even if it seems obvious or useful.
- If two videos contradict each other, **note it** and keep both views, each with its source.
- Distinguish what the author asserts from what they give as mere opinion.

## Step 5 — Show the summary and propose

Show the user:
- a short summary of what was learned (method, steps, key rules);
- the **proposed name** for the new skill (short, lowercase, with hyphens);
- if the videos cover several distinct topics, **one skill per topic**.

Before proposing, check whether a skill on the same topic already exists in `<skills-dir>/`. If so, **offer to extend it** rather than creating a second one.

Wait for the user's "OK" before writing anything.

## Step 6 — Write the skill

Once approved, write `<skills-dir>/<skill-name>/SKILL.md` with this template:

```markdown
---
name: <short-name>
description: <what the skill does and WHEN to use it, in one or two clear sentences>
---

# <Title>

## Method
<imperative instructions the assistant will follow, in the order of the steps taught>

## Rules
<rules and numbers, each with its source [video, mm:ss]>

## Examples
<examples and set phrases taken from the videos>

## Mistakes to avoid
<…>

## Disagreements between videos
<only if there are any: view A [source], view B [source]>

## Not covered by the videos
<what the videos don't say: the assistant must not invent it and must say so if asked about it>

## Sources
- <Title> — <channel> — <link> — minutes used: 01:30, 04:10, …
```

To extend an existing skill: add the new information to the right sections without erasing what is there, flag contradictions with what it already says, and add the new videos to Sources.

Finally, tell the user where the skill was written and, in one sentence, when it will trigger.
