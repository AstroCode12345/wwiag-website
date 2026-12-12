"""Make every icon from the traced logo mark (images/logo-mark.svg).

Writes favicon.svg (the mark on a white rounded square), then renders that
and the plain mark with headless Chrome at 1024px and scales them down with
Pillow: favicon.ico (16, 32, 48), apple-touch-icon.png (180, full square,
iOS rounds the corners itself), icon-192.png and icon-512.png.

Run from the project folder after re-tracing the logo:
  uv run --with pillow python -I tools/make_icons.py
"""
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
MARK = ROOT / "images" / "logo-mark.svg"


def favicon_svg():
    """The mark centred on a white rounded square, so it reads on dark tabs too."""
    paths = "".join(re.findall(r"<path[^>]*/>", MARK.read_text()))
    # The mark's box is 396 x 380 starting at (8, 7); centre it in 420 x 420.
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 420">'
        '<rect width="420" height="420" rx="92" fill="#fff"/>'
        f'<g transform="translate(4 13)">{paths}</g></svg>\n'
    )
    (ROOT / "favicon.svg").write_text(svg)
    print("wrote favicon.svg")


def render(svg_path, size, background):
    """Screenshot an SVG at size x size with headless Chrome; returns RGBA."""
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "page.html"
        shot = Path(tmp) / "shot.png"
        page.write_text(
            f'<html><body style="margin:0;background:{background}">'
            f'<img src="file://{svg_path}" style="display:block;width:{size}px;height:{size}px;object-fit:contain"></body></html>'
        )
        subprocess.run(
            [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
             f"--user-data-dir={tmp}/profile", "--allow-file-access-from-files",
             "--default-background-color=00000000", f"--window-size={size},{size}",
             f"--screenshot={shot}", f"file://{page}"],
            check=True, capture_output=True,
        )
        return Image.open(shot).convert("RGBA").copy()


def square_icon(mark, size, inset):
    """White square with the mark centred, inset as a share of the size."""
    out = Image.new("RGBA", (1024, 1024), (255, 255, 255, 255))
    box = round(1024 * (1 - 2 * inset))
    m = mark.resize((box, box), Image.LANCZOS)
    out.alpha_composite(m, ((1024 - box) // 2, (1024 - box) // 2))
    return out.resize((size, size), Image.LANCZOS).convert("RGB")


if __name__ == "__main__":
    favicon_svg()
    fav = render(ROOT / "favicon.svg", 1024, "transparent")
    fav.resize((48, 48), Image.LANCZOS).save(ROOT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    print("wrote favicon.ico")
    mark = render(MARK, 1024, "transparent")
    square_icon(mark, 180, 0.12).save(ROOT / "apple-touch-icon.png")
    square_icon(mark, 192, 0.14).save(ROOT / "icon-192.png")
    square_icon(mark, 512, 0.14).save(ROOT / "icon-512.png")
    print("wrote apple-touch-icon.png, icon-192.png, icon-512.png")
