#!/usr/bin/env python3
"""Assemble one four-finish product or scene set into a contact sheet."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


FINISHES = (
    ("standard-hole", "Standard holes"),
    ("full-fuse", "Full fuse"),
    ("towel", "Towel texture"),
    ("textured-mesh", "Textured mesh"),
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("output_directory", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument(
        "--kind",
        choices=("product", "scene", "effect"),
        default="effect",
        help="Filename prefix to assemble; effect is the legacy scene alias.",
    )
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

    for index, (slug, label) in enumerate(FINISHES):
        filename = f"{args.kind}-{slug}.png"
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
