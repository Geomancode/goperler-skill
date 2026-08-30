"""Convert a border-connected painted checkerboard into real transparency.

Only bright near-neutral pixels connected to the image border are removed.
Opaque white areas enclosed by the subject outline therefore stay opaque.
"""

from __future__ import annotations

import argparse
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--outline-close",
        type=int,
        default=9,
        help="Odd-pixel closing kernel used to seal tiny outline breaks before filling subject interiors (default: 9)",
    )
    return parser.parse_args()


def flood_border(mask: np.ndarray) -> np.ndarray:
    """Return cells in mask that are four-connected to the image border."""
    height, width = mask.shape
    reached = np.zeros((height, width), dtype=bool)
    queue: deque[tuple[int, int]] = deque()
    for x in range(width):
        if mask[0, x]:
            queue.append((0, x))
        if mask[height - 1, x]:
            queue.append((height - 1, x))
    for y in range(height):
        if mask[y, 0]:
            queue.append((y, 0))
        if mask[y, width - 1]:
            queue.append((y, width - 1))
    while queue:
        y, x = queue.popleft()
        if reached[y, x] or not mask[y, x]:
            continue
        reached[y, x] = True
        if y:
            queue.append((y - 1, x))
        if y + 1 < height:
            queue.append((y + 1, x))
        if x:
            queue.append((y, x - 1))
        if x + 1 < width:
            queue.append((y, x + 1))
    return reached


def main() -> int:
    args = parse_args()
    if args.outline_close < 1 or args.outline_close % 2 == 0:
        raise ValueError("--outline-close must be a positive odd integer")
    rgb = np.asarray(Image.open(args.input).convert("RGB"), dtype=np.uint8)
    height, width = rgb.shape[:2]
    channel_min = rgb.min(axis=2)
    channel_max = rgb.max(axis=2)
    candidate = (channel_min >= 220) & ((channel_max - channel_min) <= 22)

    background = flood_border(candidate)
    subject = ~background

    # A generated line-art cutout can contain a one- to four-pixel break in an
    # otherwise closed white garment contour.  Without this topology repair,
    # the checkerboard flood leaks through the break and removes a large torso
    # panel.  Close only tiny breaks, then fill regions enclosed by the repaired
    # subject.  Negative space that remains connected to the canvas border (for
    # example between raised arms and the head) stays transparent.
    subject_image = Image.fromarray(np.where(subject, 255, 0).astype(np.uint8), mode="L")
    if args.outline_close > 1:
        subject_image = subject_image.filter(ImageFilter.MaxFilter(args.outline_close))
        subject_image = subject_image.filter(ImageFilter.MinFilter(args.outline_close))
    closed_subject = np.asarray(subject_image, dtype=np.uint8) >= 128
    outside = flood_border(~closed_subject)
    repaired_subject = closed_subject | ((~closed_subject) & (~outside))

    rgba = np.dstack((rgb, np.where(repaired_subject, 255, 0).astype(np.uint8)))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgba, mode="RGBA").save(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
