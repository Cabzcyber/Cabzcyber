#!/usr/bin/env python3
"""Convert Luke's 1:1 cartoon portrait into a crisp 180x96 ASCII portrait SVG (luke-ascii.svg)."""
import os
from html import escape
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
DEFAULT_IMG = os.path.join(ROOT, "luke-cartoon.jpg")
OUT_SVG = os.path.join(ROOT, "luke-ascii.svg")


def generate_ascii_svg(img_path: str = DEFAULT_IMG, preview: bool = False) -> None:
    im = Image.open(img_path).convert("L")
    w, h = im.size  # (1948, 2000)

    # Exact 1:1 square crop centered on Luke's head, hair curls, and polo collar
    side = 1280
    left = int(w * 0.505) - side // 2
    top = 180
    crop = im.crop((left, top, left + side, top + side))

    # Crisp cartoon line enhancement
    crop = ImageOps.autocontrast(crop, cutoff=1)
    crop = crop.filter(ImageFilter.UnsharpMask(radius=2.2, percent=150, threshold=2))
    crop = ImageEnhance.Contrast(crop).enhance(1.28)

    cols, rows = 180, 96
    small = crop.resize((cols, rows), Image.Resampling.LANCZOS)
    arr = np.array(small, dtype=np.float32)

    # Tight silhouette mask around cartoon head + collar (removes background window bars)
    yy, xx = np.mgrid[0:rows, 0:cols]
    nx = xx / float(cols)
    ny = yy / float(rows)

    d_head = np.sqrt(((nx - 0.50) / 0.315) ** 2 + ((ny - 0.425) / 0.36) ** 2)
    d_collar = np.sqrt(((nx - 0.50) / 0.34) ** 2 + ((ny - 0.92) / 0.22) ** 2)
    dist = np.minimum(d_head, d_collar)

    mask = np.clip((dist - 0.88) / 0.12, 0.0, 1.0)
    arr = arr * (1.0 - mask) + 255.0 * mask

    chars = "@%#*+=-:. "
    lines = []
    for r in range(rows):
        row_chars = []
        for c in range(cols):
            v = arr[r, c]
            if v > 224:
                row_chars.append(" ")
            else:
                idx = int((v / 224.0) * (len(chars) - 2))
                row_chars.append(chars[max(0, min(len(chars) - 2, idx))])
        lines.append("".join(row_chars))

    svg_lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="840.0" height="880.0" '
        'viewBox="0 0 840.0 880.0" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">'
    ]
    for i, line in enumerate(lines):
        y = 43.2 + i * 8.333333333333334
        svg_lines.append(
            f'<text xml:space="preserve" x="20" y="{y:.1f}" fill="#3B2D24" '
            f'font-size="7.2" textLength="800.0" lengthAdjust="spacing">{escape(line)}</text>'
        )
    svg_lines.append("</svg>")

    with open(OUT_SVG, "w", encoding="utf-8") as f:
        f.write("\n".join(svg_lines))

    if preview:
        for r in range(0, rows, 3):
            print(lines[r][::2])


if __name__ == "__main__":
    generate_ascii_svg(preview=True)
