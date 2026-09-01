#!/usr/bin/env python3
"""Assemble the four required size-specific finish mockups into one sheet."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


FINISHES = (
    ("effect-standard-hole.png", "Standard holes"),
    ("effect-full-fuse.png", "Full fuse"),
    ("effect-towel.png", "Towel texture"),
    ("effect-textured-mesh.png", "Textured mesh"),
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("output_directory", type=Path)
    parser.add_argument("destination", type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    tile = 900
    label_height = 70
    gap = 24
    margin = 36
    canvas = Image.new("RGB", (margin * 2 + tile * 2 + gap, margin * 2 + (tile + label_height) * 2 + gap), "#f4f1ec")
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("arial.ttf", 26)
    except OSError:
        font = ImageFont.load_default()

    for index, (filename, label) in enumerate(FINISHES):
        source = args.output_directory / filename
        if not source.exists():
            raise FileNotFoundError(source)
        with Image.open(source) as opened:
            fitted = ImageOps.fit(opened.convert("RGB"), (tile, tile), method=Image.Resampling.LANCZOS)
        column = index % 2
        row = index // 2
        x = margin + column * (tile + gap)
        y = margin + row * (tile + label_height + gap)
        canvas.paste(fitted, (x, y))
        draw.text((x + 16, y + tile + 18), label, fill="#211e1a", font=font)

    args.destination.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(args.destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
