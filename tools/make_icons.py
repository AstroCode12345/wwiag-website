"""Draw the WWIAG icons as PNG and ICO, matching favicon.svg.

A maroon rounded square with a white eight-point star (two squares, one
turned 45 degrees) and a small circle. Drawn with Pillow at 8x size and
scaled down, so the lines stay smooth.

Run from the project folder:
  uv run --with pillow python -I tools/make_icons.py
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
MAROON = (153, 0, 51, 255)
WHITE = (255, 255, 255, 255)


def draw(size, rounded=True):
    s = size * 8          # supersample
    u = s / 40            # one unit of the 40x40 SVG
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if rounded:
        d.rounded_rectangle([0, 0, s - 1, s - 1], radius=9 * u, fill=MAROON)
    else:
        d.rectangle([0, 0, s - 1, s - 1], fill=MAROON)  # iOS rounds it itself
    w = round(2.2 * u)
    c, h = 20 * u, 8.5 * u
    for angle in (0, 45):
        pts = []
        for k in range(4):
            a = math.radians(angle + 45 + 90 * k)
            pts.append((c + h * math.sqrt(2) * math.cos(a), c + h * math.sqrt(2) * math.sin(a)))
        d.line(pts + [pts[0], pts[1]], fill=WHITE, width=w, joint="curve")
    r = 3.6 * u
    d.ellipse([c - r, c - r, c + r, c + r], outline=WHITE, width=w)
    return img.resize((size, size), Image.LANCZOS)


def main():
    draw(180, rounded=False).save(ROOT / "apple-touch-icon.png")
    draw(192).save(ROOT / "icon-192.png")
    draw(512).save(ROOT / "icon-512.png")
    big = draw(256)
    big.save(ROOT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    print("wrote apple-touch-icon.png, icon-192.png, icon-512.png, favicon.ico")


if __name__ == "__main__":
    main()
