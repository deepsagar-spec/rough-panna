"""Build a Rough Panna notebook Reel from 3-5 photos of someone's day.

python3 make_reel.py CONFIG.json OUT.mp4            full render (about 6-8 min for 35 s)
python3 make_reel.py CONFIG.json OUT.mp4 --check    stills + contact sheet only (about 30 s)

CONFIG.json (paths are relative to the config file):
{
  "page_name": "ROUGH PANNA", "handle": "@roughpanna",
  "day": "Day 2", "date": "08 · 12", "intro_line": "how was your day?",
  "sticky": ["you're doing", "fine :)"],
  "pages": [ {"photo": "1.jpg", "place": "METRO · 8:40 AM",
              "line": "Same metro, same faces.",
              "detail": "The guy with the yellow bag nodded today."}, ... 3 to 5 pages ],
  "final": {"title": "Day 2.", "body": "Small days count too.",
            "question": "What's one small thing you did for someone today?"},
  "swell_page": 2      (optional: which page (1-based) the music lifts on; default = middle page)
}
"""
import json, os, shutil, subprocess, sys, textwrap
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'assets')
sys.path.insert(0, HERE)
from sketchify import sketchify  # noqa: E402
import music  # noqa: E402

POLAROIDS = {
    3: [(80, 1020, -7), (390, 1120, 4), (690, 990, -3)],
    4: [(70, 980, -7), (400, 1060, 5), (690, 960, -4), (300, 1380, 3)],
    5: [(60, 960, -8), (370, 1030, 4), (690, 950, -3), (160, 1370, 5), (560, 1390, -5)],
}


def text_lines(line, detail, width=26):
    n = 0
    for para in (line, detail):
        n += max(1, len(textwrap.wrap(para, width)))
    return n + 1  # blank line between the paragraphs


def main():
    cfg_path, out = sys.argv[1], os.path.abspath(sys.argv[2])
    check = '--check' in sys.argv
    cfg = json.load(open(cfg_path))
    base = os.path.dirname(os.path.abspath(cfg_path))
    pages = cfg['pages']
    if not 3 <= len(pages) <= 5:
        sys.exit('Use 3 to 5 pages (one photo each).')
    work = os.path.splitext(out)[0] + '_build'
    os.makedirs(os.path.join(work, 'fonts'), exist_ok=True)
    shutil.copy(os.path.join(ASSETS, 'template.html'), work)
    for f in os.listdir(os.path.join(ASSETS, 'fonts')):
        shutil.copy(os.path.join(ASSETS, 'fonts', f), os.path.join(work, 'fonts'))

    # timeline: intro, one page per photo, final colour page
    t = 2.6
    data_pages, reveals, flips = [], [], []
    for i, pg in enumerate(pages):
        n = text_lines(pg['line'], pg['detail'])
        img_top = max(640, 262 + 6 + n * 64 + 50)
        h = min(1050, 1860 - img_top)
        sk, col = f'sketch_{i}.png', f'colour_{i}.jpg'
        sketchify(os.path.join(base, pg['photo']), os.path.join(work, sk), os.path.join(work, col), 900, h)
        full = pg['line'] + '\n\n' + pg['detail']
        rev = (t + 0.7, t + 2.9)
        typ0 = t + 2.3
        typ = (typ0, typ0 + max(1.2, len(full) * 0.032))
        data_pages.append(dict(place=pg['place'], line=pg['line'], detail=pg['detail'], sketch=sk, colour=col,
                               img_top=img_top, t=round(t, 3), reveal=rev, type=typ))
        reveals += [(rev[0], rev[1], 1.0), (typ[0], typ[1], 0.35)]
        flips.append(t)
        t = typ[1] + 2.8
    final_t = t
    flips.append(final_t)
    dur = round(final_t + 6.5 + 0.35 * len(pages), 2)
    swell_idx = cfg.get('swell_page', (len(pages) + 1) // 2 + 1) - 1
    swell = data_pages[min(max(swell_idx, 0), len(pages) - 1)]['t']
    data = dict(page_name=cfg.get('page_name', 'ROUGH PANNA'), handle=cfg.get('handle', ''),
                day=cfg.get('day', 'Day 1'), date=cfg.get('date', ''), intro_line=cfg.get('intro_line', 'how was your day?'),
                sticky=cfg.get('sticky', ["you're doing", 'fine :)']), pages=data_pages,
                final=dict(cfg['final'], t=round(final_t, 3), polaroids=POLAROIDS[len(pages)]), duration=dur)
    open(os.path.join(work, 'data.js'), 'w').write('window.DATA=' + json.dumps(data, ensure_ascii=False) + ';')

    render = os.path.join(HERE, 'render.js')
    if check:
        times = [1.6] + [p['type'][1] + 0.5 for p in data_pages] + [dur - 0.5]
        subprocess.run(['node', render, work, 'test', *map(str, times)], check=True)
        from PIL import Image
        ims = [Image.open(os.path.join(work, f'check_{tt}.jpg')).resize((270, 480)) for tt in times]
        sheet = Image.new('RGB', (270 * len(ims), 480), 'white')
        for k, im in enumerate(ims):
            sheet.paste(im, (k * 270, 0))
        sheet.save(os.path.splitext(out)[0] + '_check.jpg')
        print('check sheet:', os.path.splitext(out)[0] + '_check.jpg', '| duration', dur, 's')
        return

    vtmp = os.path.join(work, 'video.mp4')
    r = subprocess.Popen(['node', render, work, 'full'], stdout=subprocess.PIPE)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-',
                    '-vf', 'format=yuv420p', '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', vtmp],
                   stdin=r.stdout, check=True)
    r.wait()
    track = music.make_track(dur, final_t, swell)
    fx = music.make_fx(dur, reveals, flips)
    mix = np.clip((track + fx[:len(track)]) * 0.95, -1, 1)
    pcm = (mix * 32767).astype(np.int16)
    wav = os.path.join(work, 'audio.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(music.SR), '-ac', '1', '-i', '-', '-ac', '2', wav],
                   input=pcm.tobytes(), check=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', vtmp, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', 'alimiter=limit=0.89', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out],
                   check=True)
    print('done:', out, '| duration', dur, 's')


if __name__ == '__main__':
    main()
