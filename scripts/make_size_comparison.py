#!/usr/bin/env python3
"""Build one side-by-side visual comparison from 52×52 and 78×78 outputs."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Combine two validated size-specific effect previews into one comparison image."
    )
    parser.add_argument("output_52", type=Path, help="Completed 52x52 output directory")
    parser.add_argument("output_78", type=Path, help="Completed 78x78 output directory")
    parser.add_argument("destination", type=Path, help="Destination PNG path")
    parser.add_argument(
        "--source-name",
        default="effect-preview.png",
        help="Image filename within each output directory; defaults to finished-craft effect-preview.png",
    )
    return parser.parse_args()


def load_font(size: int) -> ImageFont.ImageFont:
    candidates = (
        Path("C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
    )
    for candidate in candidates:
        if candidate.is_file():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default()


def read_output(directory: Path, expected_grid: str, source_name: str) -> tuple[Image.Image, dict]:
    summary_path = directory / "summary.json"
    effect_path = directory / source_name
    if not summary_path.is_file() or not effect_path.is_file():
        raise FileNotFoundError(
            f"{directory} must contain summary.json and {source_name}"
        )
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    if summary.get("ok") is not True:
        raise ValueError(f"{directory} did not pass validation")
    if summary.get("grid") != expected_grid:
        raise ValueError(
            f"Expected {expected_grid} in {directory}, got {summary.get('grid')}"
        )
    with Image.open(effect_path) as source:
        effect = source.convert("RGB").copy()
    return effect, summary


def draw_centered(draw: ImageDraw.ImageDraw, center: tuple[int, int], text: str, font, fill) -> None:
    box = draw.textbbox((0, 0), text, font=font)
    draw.text(
        (center[0] - (box[2] - box[0]) / 2, center[1] - (box[3] - box[1]) / 2),
        text,
        font=font,
        fill=fill,
    )


def main() -> int:
    args = parse_args()
    image_52, summary_52 = read_output(args.output_52, "52x52", args.source_name)
    image_78, summary_78 = read_output(args.output_78, "78x78", args.source_name)

    panel_size = 1060
    margin = 70
    header = 125
    footer = 70
    canvas = Image.new(
        "RGB",
        (margin * 3 + panel_size * 2, header + panel_size + footer),
        (242, 240, 236),
    )
    draw = ImageDraw.Draw(canvas)
    title_font = load_font(42)
    meta_font = load_font(24)

    for index, (image, summary, label) in enumerate(
        (
            (image_52, summary_52, "52 x 52"),
            (image_78, summary_78, "78 x 78"),
        )
    ):
        x = margin + index * (panel_size + margin)
        resized = image.resize((panel_size, panel_size), Image.Resampling.LANCZOS)
        canvas.paste(resized, (x, header))
        draw_centered(draw, (x + panel_size // 2, 48), label, title_font, (35, 33, 30))
        metadata = (
            f"{summary['used_color_count']} colors  |  "
            f"{summary['used_bead_count']} beads"
        )
        draw_centered(draw, (x + panel_size // 2, 92), metadata, meta_font, (78, 73, 67))

    args.destination.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(args.destination)
    print(args.destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
