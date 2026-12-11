# Rough Panna

**@roughpanna** on Instagram: a daily journal in sketches. Every night at 9 PM, one hand-drawn notebook page from a real day, posted as a Reel that asks one question: **How was your day?**

It starts as Aman's own build-in-public journal (a founder who left his job and is figuring out what to build in AI) and grows into a community of people in their late 20s juggling work, family, friends, gym and ideas. The long-term plan is an app, somewhere between Facebook and Snapchat, where anyone posts a short daily memoir answering the same question.

## What's in this repo

| Folder | What it holds |
| --- | --- |
| `skill/rough-panna-reel/` | The Claude skill that turns 3 to 5 photos of a day into a Rough Panna Reel (sketchify, notebook template, original music, render). `rough-panna-reel.skill` is the same folder zipped for upload. |
| `episodes/` | The source of each posted Reel, drawn from Aman's written notes (no photos): `day-01/`, `day-02/`, `day-03/`, plus `tools/` to render any of them. |
| `carousel/how-to-use/` | The 3-slide "How to use this page" carousel and its Reel version. |
| `docs/` | Brand and profile, the Reel formula and virality notes, episode scripts and captions, the week plan. |

## Rendering an episode

Needs Node with Playwright (Chromium), Python 3 with numpy, scipy and Pillow, and ffmpeg. The hook page also uses the Crimson Text, Anton and Archivo Black fonts if installed (it falls back quietly if not).

```bash
cd episodes/tools
node render.js ../day-03/reel.html test 2 10 20     # stills to check layout
./build.sh ../day-03 "Rough Panna Day 3.mp4"        # full Reel, about 6 to 9 minutes
```

Each `reel.html` is a self-contained page: a wooden desk, a ruled notebook, one drawn scene per page, typed handwritten lines and page flips. The `SC` list near the middle of the file holds each page's scene, place-and-time chip and text; timing is computed from text length.

## The daily loop

1. By about 7 PM, Aman answers the daily check-in (wake time, work, the moment worth remembering, people, a win and a miss, one lesson, mood). See `docs/reel-formula.md`.
2. Claude writes the pages in his voice: hook question, 3 to 5 pages, payoff, end card.
3. Render, check stills, then the full Reel. Caption with exactly 5 hashtags.
4. Post at 9 PM, pin his own answer as the first comment, reply to every comment that night.

Videos and audio are not committed (`.gitignore`); rebuild them from source.
