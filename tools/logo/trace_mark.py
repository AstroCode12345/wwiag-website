"""Trace the five figures of the WWIAG logo into SVG paths, one per colour.

The group supplied the logo only as a soft 735x686 PNG (logo-original.png),
so the mark is redrawn as vectors: every pixel is sorted into the nearest of
the five colours, each colour is traced with potrace at 4x, and the paths are
written to images/logo-mark.svg. Run from the project folder:

  uv run --with pillow --with numpy --with potracer python -I \
    tools/logo/trace_mark.py tools/logo/logo-original.png images/logo-mark.svg
"""
import sys
import numpy as np
from PIL import Image, ImageFilter
import potrace

src = sys.argv[1]
out = sys.argv[2]
im = np.array(Image.open(src).convert("RGB")).astype(float)
X0, X1, Y0, Y1 = 165, 578, 0, 395
m = im[Y0:Y1, X0:X1]

guess = {
    "maroon": (110, 30, 35),
    "teal": (10, 130, 135),
    "green": (60, 110, 40),
    "gold": (190, 135, 35),
    "navy": (15, 40, 90),
    "white": (255, 255, 255),
}
names = list(guess)
cols = np.array([guess[n] for n in names], float)
for _ in range(6):  # refine the centres from the pixels themselves
    d = ((m[:, :, None, :] - cols[None, None]) ** 2).sum(-1)
    lab = d.argmin(-1)
    for i, n in enumerate(names):
        if n == "white":
            continue
        sel = m[lab == i]
        # use only well-inside pixels: those close to the centre
        dd = ((sel - cols[i]) ** 2).sum(-1)
        core = sel[dd < np.percentile(dd, 60)]
        cols[i] = np.median(core, 0)
d = ((m[:, :, None, :] - cols[None, None]) ** 2).sum(-1)
lab = d.argmin(-1)
for i, n in enumerate(names):
    print(n, "#%02x%02x%02x" % tuple(int(v) for v in cols[i]), (lab == i).sum())

S = 4  # trace at 4x for smoother curves
paths = []
for i, n in enumerate(names):
    if n == "white":
        continue
    mask = Image.fromarray(((lab == i) * 255).astype(np.uint8))
    mask = mask.resize((mask.width * S, mask.height * S), Image.BICUBIC).filter(ImageFilter.GaussianBlur(S * 1.6))
    bm = potrace.Bitmap(np.array(mask) <= 127)  # potracer fills the dark (False) pixels
    plist = bm.trace(turdsize=40 * S, alphamax=1.25, opticurve=True, opttolerance=2.5)
    dparts = []
    for curve in plist:
        sp = curve.start_point
        seg = [f"M{sp.x / S:.1f} {sp.y / S:.1f}"]
        for s in curve.segments:
            if s.is_corner:
                seg.append(f"L{s.c.x / S:.1f} {s.c.y / S:.1f}L{s.end_point.x / S:.1f} {s.end_point.y / S:.1f}")
            else:
                seg.append(f"C{s.c1.x / S:.1f} {s.c1.y / S:.1f} {s.c2.x / S:.1f} {s.c2.y / S:.1f} {s.end_point.x / S:.1f} {s.end_point.y / S:.1f}")
        seg.append("Z")
        dparts.append("".join(seg))
    hexc = "#%02x%02x%02x" % tuple(int(v) for v in cols[i])
    paths.append((n, hexc, "".join(dparts), len(plist)))
    print(n, "curves", len(plist))

w, h = X1 - X0, Y1 - Y0
# Tight box around the mark (it spans x 10-402, y 9-384 in the crop).
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="8 7 396 380">']
for n, c, dd, k in paths:
    svg.append(f'<path fill="{c}" fill-rule="evenodd" d="{dd}"/>')
svg.append("</svg>")
open(out, "w").write("\n".join(svg))
print("wrote", out)
