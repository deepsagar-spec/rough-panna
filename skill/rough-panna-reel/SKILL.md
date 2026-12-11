---
name: rough-panna-reel
description: Turn 3-5 photos of someone's day into a Rough Panna "How was your day?" Instagram Reel - pencil-sketched notebook pages on a wooden desk, page flips, handwritten lines, original music, colour polaroids at the end. Use when asked to make a Rough Panna Reel, a day Reel, or a sketch Reel from photos.
---

# Rough Panna day Reel

Makes a 30-45 s vertical Reel (1080x1920, 30 fps) in the Rough Panna style: a ruled notebook lying on a
wooden desk (chai glass, crayons, pencil, "you're doing fine :)" sticky note), one page per photo, each photo
turned into a pencil sketch that draws itself in, a handwritten line plus a second paragraph with one specific
detail, page flips with paper sounds, black and white until the last page, which shows the real photos as
colour polaroids with the Day note and a question for the comments.

## Inputs
- **3 to 5 photos** of the person's day, in the order they happened. Phone photos are fine; portrait or landscape.
- Optional notes: time and place of each photo, what happened, the mood, the day number.
- If the person gives only photos, look at each one (Read the image) and infer the place, time of day and moment.
  Ask one short question only if the day's story is unclear; otherwise write it and say what you assumed.

## Privacy rules
- Never write other people's names, addresses, workplaces, number plates or anything that identifies them.
- If a photo clearly shows another person's face, ask whether that person is OK being in a public Reel, or crop/skip it.
- Don't use a photo of a child unless the parent/guardian is the one making the Reel and says it's fine.

## Writing the script (the part that matters most)
Audience: working professionals in their late 20s, anywhere in India. Voice: first person, warm, honest,
lightly funny, uplifting - never melodramatic or sad. Each page has:
- **place**: `PLACE · TIME`, upper case, short (e.g. `METRO · 8:40 AM`).
- **line**: the moment, <= 45 characters (e.g. "Same metro, same faces.").
- **detail**: a new paragraph with ONE specific, true-feeling detail, <= 70 characters
  (e.g. "The guy with the yellow bag nodded today. We're basically friends now.").
  Specific beats universal: a small kindness, a tiny win, an honest admission, a funny aside.
- The pages should build a small story that ends on an up note.
Final page:
- **title**: `Day N.` (or `Week 1, done.`), **body**: one short line, **question**: one question people answer in the comments.
No emoji in the pages. No hashtags in the Reel itself.

## Build it
Requirements (present in Claude's cloud workspace): python3 with numpy, scipy, pillow; node with playwright and
its Chromium; ffmpeg.

1. Put the photos in a folder and write `config.json` beside them (paths relative to the config):
```json
{
  "page_name": "ROUGH PANNA", "handle": "@roughpanna",
  "day": "Day 2", "date": "08 · 12", "intro_line": "how was your day?",
  "sticky": ["you're doing", "fine :)"],
  "pages": [
    {"photo": "1.jpg", "place": "METRO · 8:40 AM", "line": "Same metro, same faces.",
     "detail": "The guy with the yellow bag nodded today. We're basically friends now."}
  ],
  "final": {"title": "Day 2.", "body": "Small days count too.",
            "question": "What's one small thing you did for someone today?"},
  "swell_page": 2
}
```
   `swell_page` (optional, 1-based) is the page where the music lifts; default is the middle page.
2. Preview (about 10 s): `python3 <skill>/scripts/make_reel.py config.json OUT.mp4 --check`
   then Read `OUT_check.jpg` (intro, each finished page, final page). Fix anything that is wrong: text running
   into the sketch (shorten the lines), a sketch that is too dark or empty (pick a different photo or crop), etc.
3. Full render (about 6-8 min for 40 s): `python3 <skill>/scripts/make_reel.py config.json OUT.mp4`
   Run it in the background for long Reels. Output: the MP4 plus an `OUT_build/` folder of intermediate files.
4. Deliver the MP4 with: a caption (2-5 short lines, ending with the day's question and 👇) and exactly
   **5 hashtags** (Instagram's limit), e.g. `#howwasyourday #journaling #smallwins #sketchbook #dailyjournal`.
   Suggest posting at 9 PM local time and pinning the creator's own one-line answer as the first comment.

## Notes
- Music and sounds are generated (original, royalty-free): soft piano and bass that swell with claps and a
  glockenspiel tune at `swell_page`, pencil scratches while sketches draw, paper swooshes on page flips, and a
  long resolving chord on the final page. Never add copyrighted songs to the file; the creator can add licensed
  music from Instagram's own library when posting.
- Timing is automatic: about 2.6 s intro, each page lasts until its text has been on screen for ~2.8 s, final
  page ~7 s.
- To change the look (desk props, sticky note text, colours, fonts), edit `assets/template.html`.
- Fonts (Caveat, Inter) are under the SIL Open Font License.
