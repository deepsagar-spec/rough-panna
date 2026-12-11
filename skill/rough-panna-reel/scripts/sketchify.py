"""Turn a photo into a pencil sketch for a notebook page.

Usage: python3 sketchify.py IN_PHOTO OUT_SKETCH.png OUT_COLOUR.jpg [W H]
The sketch is grayscale (white = paper) so the page template can multiply it onto ruled paper.
The colour copy is the same crop, used for the polaroids on the final page.
"""
import sys
import numpy as np
from PIL import Image, ImageOps
from scipy.ndimage import gaussian_filter, sobel


def sketchify(src, out_sketch, out_colour, W=900, H=1050):
    im = Image.open(src)
    im = ImageOps.exif_transpose(im).convert('RGB')
    im = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(0.5, 0.45))
    im.save(out_colour, quality=90)
    g = np.asarray(im.convert('L'), dtype=np.float64)
    # lift very dark photos so the sketch keeps detail
    lo, hi = np.percentile(g, 2), np.percentile(g, 98)
    g = np.clip((g - lo) / max(hi - lo, 1) * 255, 0, 255)
    # colour-dodge pencil effect, kept light so dark photos don't turn into black blocks
    inv = 255 - g
    blur = gaussian_filter(inv, sigma=W / 80)
    dodge = np.clip(g * 255 / np.maximum(255 - blur, 1), 0, 255) / 255
    dodge = 0.55 + 0.45 * dodge ** 1.5
    # crisp outlines from edges
    gs = gaussian_filter(g, 1.4)
    mag = np.hypot(sobel(gs, 0), sobel(gs, 1))
    mag = np.clip(mag / (np.percentile(mag, 97) + 1e-6), 0, 1)
    lines = 1 - 0.8 * mag ** 1.2
    # shadows become pencil hatching: diagonal strokes, cross-hatched where darkest
    dark = gaussian_filter(1 - g / 255, 3)
    yy, xx = np.mgrid[0:H, 0:W]
    h1 = ((xx + yy) % 13) < 2
    h2 = ((xx - yy) % 13) < 2
    hatch = 1 - 0.5 * h1 * np.clip((dark - 0.30) / 0.35, 0, 1) - 0.45 * h2 * np.clip((dark - 0.60) / 0.3, 0, 1)
    out = dodge * lines * hatch
    # light paper grain so it looks drawn, not filtered
    rng = np.random.default_rng(7)
    out = out * (1 - 0.04 * rng.random(out.shape))
    out = np.clip(out, 0, 1)
    # fade the edges into the paper
    edge = np.minimum.reduce([xx, yy, W - 1 - xx, H - 1 - yy]) / 40.0
    out = 1 - (1 - out) * np.clip(edge, 0, 1)
    Image.fromarray((out * 255).astype(np.uint8), 'L').save(out_sketch)


if __name__ == '__main__':
    a = sys.argv
    sketchify(a[1], a[2], a[3], *(int(x) for x in a[4:6]))
