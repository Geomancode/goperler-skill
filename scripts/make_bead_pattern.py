#!/usr/bin/env python3
"""Create a strict 52x52 or 78x78 MARD fuse-bead pattern with up to 40 colors."""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import re
import sys
from collections import Counter, deque
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


GRID_SIZE = 52
DEFAULT_SKILL_COLORS = 20
MAX_SKILL_COLORS = 40
RESAMPLING = getattr(Image, "Resampling", Image)


def parse_box(value: str) -> tuple[int, int, int, int]:
    try:
        x, y, width, height = (int(part.strip()) for part in value.split(","))
    except Exception as exc:
        raise argparse.ArgumentTypeError("box must be x,y,width,height") from exc
    if width <= 0 or height <= 0:
        raise argparse.ArgumentTypeError("box width and height must be positive")
    return x, y, width, height


def parse_rgb(value: str) -> tuple[int, int, int]:
    normalized = value.strip().lstrip("#")
    if not re.fullmatch(r"[0-9A-Fa-f]{6}", normalized):
        raise argparse.ArgumentTypeError("color must be a six-digit HEX value, for example #E31B23")
    return tuple(int(normalized[index : index + 2], 16) for index in (0, 2, 4))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert an image into an exact 52x52 or 78x78 MARD bead pattern using a requested ceiling up to 40 colors."
    )
    parser.add_argument("input", type=Path, help="Source PNG/JPEG/WebP image")
    parser.add_argument("output", type=Path, help="New or existing output directory")
    parser.add_argument(
        "--palette",
        type=Path,
        required=True,
        help="User-supplied MARD 221 CSV with code,hex columns (optional name); no palette is bundled",
    )
    parser.add_argument("--subject-mode", choices=("cutout", "keep"), default="cutout")
    parser.add_argument(
        "--grid-size",
        type=int,
        choices=(52, 78),
        default=52,
        help="Construction board size; supported values are 52 and 78",
    )
    parser.add_argument("--mask", type=Path, help="White-subject/black-background mask")
    parser.add_argument("--source-crop", type=parse_box, help="Art-direction crop before fitting: x,y,width,height")
    parser.add_argument(
        "--design-mode",
        choices=("flat", "semantic", "portrait-pose", "portrait-q", "portrait-cartoon"),
        default="semantic",
        help="Flat, semantic, pose-preserving portrait, photo-to-chibi composition, or pre-art-directed cartoon portrait",
    )
    parser.add_argument("--face-box", type=parse_box, help="Source-image face box: x,y,width,height")
    parser.add_argument("--head-box", type=parse_box, help="Source-image head/hair box, required only when back-view auto-detection is unsuitable")
    parser.add_argument(
        "--portrait-view",
        choices=("front", "profile-left", "profile-right", "back"),
        default="front",
        help="Portrait direction: front validates two eyes, profiles one visible eye, and back validates no face",
    )
    parser.add_argument(
        "--focus-box",
        type=parse_box,
        action="append",
        default=[],
        help="Source-image signature-object box; repeat for multiple objects",
    )
    parser.add_argument("--head-scale", type=float, default=1.95, help="Head enlargement in portrait-q mode (1.0-2.4)")
    parser.add_argument("--body-scale", type=float, default=0.80, help="Body width scale in portrait-q mode (0.65-1.0)")
    parser.add_argument(
        "--body-height-scale",
        type=float,
        default=0.68,
        help="Additional vertical body compression for a short, blocky chibi torso (0.50-1.0)",
    )
    parser.add_argument("--accent-color", type=parse_rgb, help="HEX color of a signature object to protect")
    parser.add_argument("--accent-weight", type=float, default=4.0, help="Semantic weight for the accent color")
    parser.add_argument("--focus-weight", type=float, default=5.0, help="Semantic weight for signature-object boxes")
    parser.add_argument("--margin", type=int, default=2, help="Empty-cell margin for cutouts (0-12)")
    parser.add_argument(
        "--max-colors",
        type=int,
        default=DEFAULT_SKILL_COLORS,
        help="Hard color limit (1-40); 20 is the default, 30/40 require an explicit request",
    )
    parser.add_argument(
        "--exact-colors",
        action="store_true",
        help="Use exactly --max-colors colors when the user explicitly requests an exact palette size",
    )
    parser.add_argument(
        "--require-white-beads",
        action="store_true",
        help="Reserve a true white MARD color and require at least one opaque white construction cell",
    )
    parser.add_argument("--min-island", type=int, default=2, help="Merge low-contrast components smaller than this")
    parser.add_argument("--smooth", type=int, choices=(0, 1, 2), default=1)
    parser.add_argument(
        "--alpha-threshold",
        type=int,
        default=32,
        help="Cell fill threshold (1-254); 32 preserves thin opaque garment and limb edges in verified cutouts",
    )
    parser.add_argument("--reserve-ratio", type=float, default=0.10)
    parser.add_argument("--title", help="Construction-chart title; defaults to the selected grid size")
    args = parser.parse_args()
    if not 1 <= args.max_colors <= MAX_SKILL_COLORS:
        parser.error("--max-colors must be between 1 and 40")
    if not 0 <= args.margin <= 12:
        parser.error("--margin must be between 0 and 12")
    if not 1 <= args.alpha_threshold <= 254:
        parser.error("--alpha-threshold must be between 1 and 254")
    if not 0 <= args.reserve_ratio <= 1:
        parser.error("--reserve-ratio must be between 0 and 1")
    if args.min_island < 1:
        parser.error("--min-island must be at least 1")
    if not 1.0 <= args.head_scale <= 2.4:
        parser.error("--head-scale must be between 1.0 and 2.4")
    if not 0.65 <= args.body_scale <= 1.0:
        parser.error("--body-scale must be between 0.65 and 1.0")
    if not 0.50 <= args.body_height_scale <= 1.0:
        parser.error("--body-height-scale must be between 0.50 and 1.0")
    if args.accent_weight < 0:
        parser.error("--accent-weight must be non-negative")
    if args.focus_weight < 0:
        parser.error("--focus-weight must be non-negative")
    if args.title is None:
        args.title = f"{args.grid_size}×{args.grid_size} MARD 拼豆图"
    if args.design_mode in ("portrait-pose", "portrait-q", "portrait-cartoon") and args.subject_mode != "cutout":
        parser.error("portrait design modes require --subject-mode cutout")
    return args


def natural_code_key(code: str) -> tuple:
    parts = re.findall(r"[A-Za-z]+|\d+", code)
    return tuple(int(part) if part.isdigit() else part.upper() for part in parts)


def load_palette(path: Path) -> list[dict]:
    if not path.is_file():
        raise FileNotFoundError(f"Palette not found: {path}")
    colors: list[dict] = []
    seen: set[str] = set()
    limits = {"A": 26, "B": 32, "C": 29, "D": 26, "E": 24, "F": 25, "G": 21, "H": 23, "M": 15}
    expected = {f"{series}{number}" for series, limit in limits.items() for number in range(1, limit + 1)}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"code", "hex"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("Palette CSV must contain code and hex columns")
        for line, row in enumerate(reader, 2):
            code = (row.get("code") or "").strip().upper()
            hex_value = (row.get("hex") or "").strip().upper()
            if not code or code in seen:
                raise ValueError(f"Missing or duplicate palette code at line {line}: {code!r}")
            if code not in expected:
                raise ValueError(f"Palette must contain only MARD 221 standard codes; invalid code at line {line}")
            if not re.fullmatch(r"#[0-9A-F]{6}", hex_value):
                raise ValueError(f"Invalid HEX at line {line}: {hex_value!r}")
            seen.add(code)
            rgb = tuple(int(hex_value[index : index + 2], 16) for index in (1, 3, 5))
            colors.append(
                {
                    "code": code,
                    "name": (row.get("name") or code).strip(),
                    "hex": hex_value,
                    "rgb": rgb,
                    "series": (row.get("series") or re.match(r"[A-Z]+", code).group(0)).strip(),
                    "source_class": (row.get("source_class") or "custom").strip(),
                }
            )
    if seen != expected:
        raise ValueError(f"Palette must contain exactly 221 unique standard codes; missing {len(expected - seen)}")
    labs = rgb_to_lab(np.asarray([color["rgb"] for color in colors], dtype=np.float64))
    for color, lab in zip(colors, labs):
        color["lab"] = lab
    return colors


def rgb_to_lab(rgb: np.ndarray) -> np.ndarray:
    values = np.asarray(rgb, dtype=np.float64) / 255.0
    linear = np.where(values <= 0.04045, values / 12.92, ((values + 0.055) / 1.055) ** 2.4)
    matrix = np.asarray(
        [
            [0.4124564, 0.3575761, 0.1804375],
            [0.2126729, 0.7151522, 0.0721750],
            [0.0193339, 0.1191920, 0.9503041],
        ]
    )
    xyz = linear @ matrix.T
    xyz /= np.asarray([0.95047, 1.0, 1.08883])
    delta = 6 / 29
    f = np.where(xyz > delta**3, np.cbrt(xyz), xyz / (3 * delta**2) + 4 / 29)
    return np.stack((116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])), axis=-1)


def ciede2000(lab1: np.ndarray, lab2: np.ndarray) -> np.ndarray:
    """Vectorized CIEDE2000. lab1 is N×1×3 and lab2 is 1×M×3."""
    l1, a1, b1 = np.moveaxis(np.asarray(lab1, dtype=np.float64), -1, 0)
    l2, a2, b2 = np.moveaxis(np.asarray(lab2, dtype=np.float64), -1, 0)
    c1 = np.hypot(a1, b1)
    c2 = np.hypot(a2, b2)
    cbar = (c1 + c2) / 2
    cbar7 = cbar**7
    g = 0.5 * (1 - np.sqrt(cbar7 / (cbar7 + 25**7)))
    a1p = (1 + g) * a1
    a2p = (1 + g) * a2
    c1p = np.hypot(a1p, b1)
    c2p = np.hypot(a2p, b2)
    h1p = np.mod(np.degrees(np.arctan2(b1, a1p)), 360)
    h2p = np.mod(np.degrees(np.arctan2(b2, a2p)), 360)
    h1p = np.where((a1p == 0) & (b1 == 0), 0, h1p)
    h2p = np.where((a2p == 0) & (b2 == 0), 0, h2p)

    dlp = l2 - l1
    dcp = c2p - c1p
    dhp = h2p - h1p
    zero_chroma = c1p * c2p == 0
    dhp = np.where(zero_chroma, 0, dhp)
    dhp = np.where((~zero_chroma) & (dhp > 180), dhp - 360, dhp)
    dhp = np.where((~zero_chroma) & (dhp < -180), dhp + 360, dhp)
    dh_term = 2 * np.sqrt(c1p * c2p) * np.sin(np.radians(dhp / 2))

    lbarp = (l1 + l2) / 2
    cbarp = (c1p + c2p) / 2
    hsum = h1p + h2p
    hdiff = np.abs(h1p - h2p)
    hbarp = np.where(zero_chroma, hsum, hsum / 2)
    hbarp = np.where((~zero_chroma) & (hdiff > 180) & (hsum < 360), (hsum + 360) / 2, hbarp)
    hbarp = np.where((~zero_chroma) & (hdiff > 180) & (hsum >= 360), (hsum - 360) / 2, hbarp)

    t = (
        1
        - 0.17 * np.cos(np.radians(hbarp - 30))
        + 0.24 * np.cos(np.radians(2 * hbarp))
        + 0.32 * np.cos(np.radians(3 * hbarp + 6))
        - 0.20 * np.cos(np.radians(4 * hbarp - 63))
    )
    delta_theta = 30 * np.exp(-((hbarp - 275) / 25) ** 2)
    cbarp7 = cbarp**7
    rc = 2 * np.sqrt(cbarp7 / (cbarp7 + 25**7))
    sl = 1 + 0.015 * (lbarp - 50) ** 2 / np.sqrt(20 + (lbarp - 50) ** 2)
    sc = 1 + 0.045 * cbarp
    sh = 1 + 0.015 * cbarp * t
    rt = -np.sin(np.radians(2 * delta_theta)) * rc
    return np.sqrt((dlp / sl) ** 2 + (dcp / sc) ** 2 + (dh_term / sh) ** 2 + rt * (dcp / sc) * (dh_term / sh))


def apply_mask(image: Image.Image, mask_path: Path) -> Image.Image:
    mask = Image.open(mask_path)
    mask = ImageOps.exif_transpose(mask).convert("L").resize(image.size, RESAMPLING.LANCZOS)
    source_alpha = np.asarray(image.getchannel("A"), dtype=np.uint8)
    mask_alpha = np.asarray(mask, dtype=np.uint8)
    alpha = Image.fromarray(np.minimum(source_alpha, mask_alpha), mode="L")
    result = image.copy()
    result.putalpha(alpha)
    return result


def isolate_subject(image: Image.Image, mask_path: Path | None) -> tuple[Image.Image, str]:
    if mask_path:
        if not mask_path.is_file():
            raise FileNotFoundError(f"Mask not found: {mask_path}")
        return apply_mask(image, mask_path), "provided-mask"
    alpha = np.asarray(image.getchannel("A"), dtype=np.uint8)
    if np.any(alpha < 250):
        return image, "source-alpha"
    try:
        from rembg import remove  # type: ignore
    except Exception as exc:
        raise RuntimeError(
            "Reliable cutout unavailable. Provide --mask, use a source PNG with transparency, "
            "or install rembg. The script will not silently keep a cluttered background."
        ) from exc
    removed = remove(image)
    if isinstance(removed, bytes):
        removed = Image.open(io.BytesIO(removed))
    return removed.convert("RGBA"), "rembg"


def smooth_rgba(image: Image.Image, strength: int) -> Image.Image:
    if strength == 0:
        return image
    rgb = image.convert("RGB")
    rgb = rgb.filter(ImageFilter.MedianFilter(3))
    if strength == 2:
        rgb = rgb.filter(ImageFilter.SMOOTH_MORE)
    result = rgb.convert("RGBA")
    result.putalpha(image.getchannel("A"))
    return result


def clip_box(box: tuple[int, int, int, int], size: tuple[int, int]) -> tuple[int, int, int, int]:
    x, y, width, height = box
    left = max(0, min(size[0] - 1, x))
    top = max(0, min(size[1] - 1, y))
    right = max(left + 1, min(size[0], x + width))
    bottom = max(top + 1, min(size[1], y + height))
    return left, top, right - left, bottom - top


def detect_face_box(image: Image.Image) -> tuple[tuple[int, int, int, int], str]:
    """Detect a face, with a conservative subject-top fallback for illustrations."""
    alpha = np.asarray(image.getchannel("A"), dtype=np.uint8)
    occupied = alpha > 32
    ys, xs = np.where(occupied)
    if not len(xs):
        raise ValueError("Cannot detect a face in an empty cutout")
    subject = (int(xs.min()), int(ys.min()), int(xs.max() + 1), int(ys.max() + 1))
    try:
        import cv2  # type: ignore

        rgb = np.asarray(image.convert("RGB"), dtype=np.uint8)
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        cascade = cv2.CascadeClassifier(str(Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"))
        found = cascade.detectMultiScale(gray, scaleFactor=1.08, minNeighbors=4, minSize=(24, 24))
        candidates = []
        for x, y, width, height in found:
            cx, cy = int(x + width / 2), int(y + height / 2)
            if 0 <= cy < occupied.shape[0] and 0 <= cx < occupied.shape[1] and occupied[cy, cx]:
                candidates.append((int(x), int(y), int(width), int(height)))
        if candidates:
            return max(candidates, key=lambda item: item[2] * item[3]), "opencv-haar"
    except Exception:
        pass

    left, top, right, bottom = subject
    subject_width, subject_height = right - left, bottom - top
    upper_bottom = min(bottom, top + max(2, round(subject_height * 0.30)))
    upper = occupied[top:upper_bottom, left:right]
    uy, ux = np.where(upper)
    center_x = left + (float(np.median(ux)) if len(ux) else subject_width / 2)
    face_width = max(16, min(subject_width * 0.42, subject_height * 0.24))
    face_height = face_width * 1.18
    x = round(center_x - face_width / 2)
    y = round(top + subject_height * 0.035)
    return clip_box((x, y, round(face_width), round(face_height)), image.size), "subject-top-heuristic"


def detect_back_head_box(image: Image.Image) -> tuple[tuple[int, int, int, int], str]:
    """Estimate the crown/head-hair anchor for a pure back-view cutout."""
    alpha = np.asarray(image.getchannel("A"), dtype=np.uint8)
    occupied = alpha > 32
    ys, xs = np.where(occupied)
    if not len(xs):
        raise ValueError("Cannot detect a back-view head in an empty cutout")
    left, top = int(xs.min()), int(ys.min())
    right, bottom = int(xs.max() + 1), int(ys.max() + 1)
    subject_width, subject_height = right - left, bottom - top
    upper_bottom = min(bottom, top + max(2, round(subject_height * 0.28)))
    upper = occupied[top:upper_bottom, left:right]
    _, upper_x = np.where(upper)
    center_x = left + (float(np.median(upper_x)) if len(upper_x) else subject_width / 2)
    head_width = max(16, round(subject_width * 0.58))
    head_height = max(16, round(subject_height * 0.34))
    return (
        clip_box(
            (round(center_x - head_width / 2), top, head_width, head_height),
            image.size,
        ),
        "subject-top-back-heuristic",
    )


def map_box_to_grid(
    box: tuple[int, int, int, int],
    source_crop: tuple[int, int, int, int],
    scale: float | tuple[float, float],
    offset: tuple[float, float],
) -> tuple[int, int, int, int]:
    x, y, width, height = box
    crop_x, crop_y, _, _ = source_crop
    scale_x, scale_y = scale if isinstance(scale, tuple) else (scale, scale)
    return (
        round(offset[0] + (x - crop_x) * scale_x),
        round(offset[1] + (y - crop_y) * scale_y),
        max(1, round(width * scale_x)),
        max(1, round(height * scale_y)),
    )


def fit_to_grid(
    image: Image.Image,
    subject_mode: str,
    margin: int,
    face_box: tuple[int, int, int, int] | None,
) -> tuple[Image.Image, dict]:
    if subject_mode == "keep":
        scale = max(GRID_SIZE / image.width, GRID_SIZE / image.height)
        offset = ((GRID_SIZE - image.width * scale) / 2, (GRID_SIZE - image.height * scale) / 2)
        fitted = ImageOps.fit(image, (GRID_SIZE, GRID_SIZE), method=RESAMPLING.LANCZOS, centering=(0.5, 0.5))
        fitted.putalpha(Image.new("L", fitted.size, 255))
        target_face = map_box_to_grid(face_box, (0, 0, image.width, image.height), scale, offset) if face_box else None
        return fitted, {
            "source_crop": (0, 0, image.width, image.height),
            "scale": scale,
            "offset": offset,
            "target_face_box": target_face,
        }
    alpha = image.getchannel("A")
    bbox = alpha.point(lambda value: 255 if value > 8 else 0).getbbox()
    if not bbox:
        raise ValueError("The cutout mask is empty")
    cropped = image.crop(bbox)
    inner = GRID_SIZE - 2 * margin
    scale = min(inner / cropped.width, inner / cropped.height)
    size = (max(1, round(cropped.width * scale)), max(1, round(cropped.height * scale)))
    resized = cropped.convert("RGBa").resize(size, RESAMPLING.LANCZOS).convert("RGBA")
    canvas = Image.new("RGBA", (GRID_SIZE, GRID_SIZE), (0, 0, 0, 0))
    offset = ((GRID_SIZE - size[0]) // 2, (GRID_SIZE - size[1]) // 2)
    canvas.alpha_composite(resized, offset)
    target_face = map_box_to_grid(face_box, bbox, scale, offset) if face_box else None
    return canvas, {"source_crop": bbox, "scale": scale, "offset": offset, "target_face_box": target_face}


def fit_portrait_q(
    image: Image.Image,
    margin: int,
    face_box: tuple[int, int, int, int],
    head_scale: float,
    body_scale: float,
    body_height_scale: float,
) -> tuple[Image.Image, dict]:
    """Build a large-head, short-block-body composition while retaining signature objects."""
    alpha = image.getchannel("A")
    bbox = alpha.point(lambda value: 255 if value > 8 else 0).getbbox()
    if not bbox:
        raise ValueError("The cutout mask is empty")
    crop = image.crop(bbox)
    inner = GRID_SIZE - 2 * margin
    base_scale = min(inner / crop.width, inner / crop.height)
    body_fit_scale = base_scale * body_scale
    body_fit_scale_y = body_fit_scale * body_height_scale
    body_size = (
        max(1, round(crop.width * body_fit_scale)),
        max(1, round(crop.height * body_fit_scale_y)),
    )
    offset = (
        (GRID_SIZE - body_size[0]) // 2,
        max(margin, GRID_SIZE - margin - body_size[1]),
    )

    fx, fy, fw, fh = clip_box(face_box, image.size)
    head_left = round(fx - 0.42 * fw)
    head_top = round(fy - 0.48 * fh)
    head_right = round(fx + 1.42 * fw)
    head_bottom = round(fy + 1.22 * fh)
    head_left = max(bbox[0], head_left)
    head_top = max(bbox[1], head_top)
    head_right = min(bbox[2], head_right)
    head_bottom = min(bbox[3], head_bottom)
    head_box = (head_left, head_top, head_right - head_left, head_bottom - head_top)

    body = crop.copy()
    body_alpha = body.getchannel("A")
    erase = ImageDraw.Draw(body_alpha)
    erase.rectangle(
        (
            head_left - bbox[0],
            head_top - bbox[1],
            head_right - bbox[0],
            head_bottom - bbox[1],
        ),
        fill=0,
    )
    body.putalpha(body_alpha)
    body_resized = body.convert("RGBa").resize(body_size, RESAMPLING.LANCZOS).convert("RGBA")
    canvas = Image.new("RGBA", (GRID_SIZE, GRID_SIZE), (0, 0, 0, 0))
    canvas.alpha_composite(body_resized, offset)

    head = image.crop((head_left, head_top, head_right, head_bottom))
    head_width = max(1, round(head.width * base_scale * head_scale))
    head_height = max(1, round(head.height * base_scale * head_scale))
    head_resized = head.convert("RGBa").resize((head_width, head_height), RESAMPLING.LANCZOS).convert("RGBA")
    original_head = map_box_to_grid(head_box, bbox, (body_fit_scale, body_fit_scale_y), offset)
    anchor_x = original_head[0] + original_head[2] / 2
    anchor_bottom = original_head[1] + original_head[3]
    head_offset_x = round(anchor_x - head_width / 2)
    head_offset_y = round(anchor_bottom - head_height)
    face_scale = base_scale * head_scale
    provisional_face_x = round(head_offset_x + (fx - head_left) * face_scale)
    provisional_face_y = round(head_offset_y + (fy - head_top) * face_scale)
    provisional_face_w = max(1, round(fw * face_scale))
    provisional_face_h = max(1, round(fh * face_scale))
    if provisional_face_x < 1:
        head_offset_x += 1 - provisional_face_x
    if provisional_face_x + provisional_face_w > GRID_SIZE - 1:
        head_offset_x -= provisional_face_x + provisional_face_w - (GRID_SIZE - 1)
    if provisional_face_y < 1:
        head_offset_y += 1 - provisional_face_y
    head_offset = (head_offset_x, head_offset_y)
    canvas.alpha_composite(head_resized, head_offset)

    target_face = (
        round(head_offset[0] + (fx - head_left) * face_scale),
        round(head_offset[1] + (fy - head_top) * face_scale),
        max(1, round(fw * face_scale)),
        max(1, round(fh * face_scale)),
    )
    return canvas, {
        "source_crop": bbox,
        "scale": body_fit_scale,
        "scale_xy": (body_fit_scale, body_fit_scale_y),
        "offset": offset,
        "target_face_box": target_face,
        "source_head_box": head_box,
        "target_head_box": (head_offset[0], head_offset[1], head_width, head_height),
        "target_body_box": (offset[0], offset[1], body_size[0], body_size[1]),
        "head_scale": head_scale,
        "body_scale": body_scale,
        "body_height_scale": body_height_scale,
        "head_to_body_scale_ratio": head_scale / body_scale,
        "head_to_body_height_ratio": head_scale / (body_scale * body_height_scale),
    }


def distance_matrix(pixel_labs: np.ndarray, palette_labs: np.ndarray, chunk_size: int = 512) -> np.ndarray:
    output = np.empty((len(pixel_labs), len(palette_labs)), dtype=np.float32)
    for start in range(0, len(pixel_labs), chunk_size):
        end = min(len(pixel_labs), start + chunk_size)
        output[start:end] = ciede2000(pixel_labs[start:end, None, :], palette_labs[None, :, :]).astype(np.float32)
    return output


def select_palette(
    distances: np.ndarray,
    max_colors: int,
    weights: np.ndarray | None = None,
    min_average_gain: float = 0.05,
) -> list[int]:
    if weights is None:
        weights = np.ones(len(distances), dtype=np.float32)
    weights = np.asarray(weights, dtype=np.float32)
    first = int(np.argmin((distances * weights[:, None]).sum(axis=0)))
    selected = [first]
    current = distances[:, first].copy()
    while len(selected) < max_colors:
        gains = (np.maximum(current[:, None] - distances, 0) * weights[:, None]).sum(axis=0)
        gains[selected] = -np.inf
        best = int(np.argmax(gains))
        average_gain = float(gains[best]) / max(1.0, float(weights.sum()))
        if not np.isfinite(gains[best]) or average_gain < min_average_gain:
            break
        selected.append(best)
        current = np.minimum(current, distances[:, best])
    return selected


def ensure_palette_targets(
    selected: list[int],
    palette: list[dict],
    targets: list[tuple[int, int, int]],
    max_colors: int,
) -> list[int]:
    """Reserve low-area but semantically essential portrait colors."""
    selected = list(selected)
    palette_rgb = np.asarray([color["rgb"] for color in palette], dtype=np.float32)
    protected: set[int] = set()
    for target in targets:
        target_index = int(np.argmin(np.linalg.norm(palette_rgb - np.asarray(target, dtype=np.float32), axis=1)))
        if target_index in selected:
            protected.add(target_index)
            continue
        if len(selected) < max_colors:
            selected.append(target_index)
        else:
            replace_at = next(
                (position for position in range(len(selected) - 1, -1, -1) if selected[position] not in protected),
                len(selected) - 1,
            )
            selected[replace_at] = target_index
        protected.add(target_index)
    return list(dict.fromkeys(selected))


def edge_strength(rgb_grid: np.ndarray, occupied: np.ndarray) -> np.ndarray:
    strength = np.zeros((GRID_SIZE, GRID_SIZE), dtype=np.float32)
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        shifted = np.roll(rgb_grid, (dy, dx), axis=(0, 1))
        valid = occupied & np.roll(occupied, (dy, dx), axis=(0, 1))
        if dy == -1:
            valid[-1, :] = False
        elif dy == 1:
            valid[0, :] = False
        if dx == -1:
            valid[:, -1] = False
        elif dx == 1:
            valid[:, 0] = False
        difference = np.linalg.norm(rgb_grid.astype(np.float32) - shifted.astype(np.float32), axis=2)
        strength = np.maximum(strength, np.where(valid, difference, 0))
    return strength


def box_mask(box: tuple[int, int, int, int] | None, padding: int = 0) -> np.ndarray:
    mask = np.zeros((GRID_SIZE, GRID_SIZE), dtype=bool)
    if not box:
        return mask
    x, y, width, height = box
    left = max(0, x - padding)
    top = max(0, y - padding)
    right = min(GRID_SIZE, x + width + padding)
    bottom = min(GRID_SIZE, y + height + padding)
    if right > left and bottom > top:
        mask[top:bottom, left:right] = True
    return mask


def feature_zone(
    face_box: tuple[int, int, int, int],
    center_x: float,
    center_y: float,
    radius_x: float,
    radius_y: float,
) -> np.ndarray:
    x, y, width, height = face_box
    yy, xx = np.mgrid[0:GRID_SIZE, 0:GRID_SIZE]
    cx = x + center_x * width
    cy = y + center_y * height
    rx = max(0.8, radius_x * width)
    ry = max(0.8, radius_y * height)
    return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1


def build_semantic_maps(
    rgb_grid: np.ndarray,
    occupied: np.ndarray,
    layout: dict,
    focus_boxes: list[tuple[int, int, int, int]],
    accent_color: tuple[int, int, int] | None,
    accent_weight: float,
    focus_weight: float,
    design_mode: str,
    portrait_view: str = "front",
) -> tuple[np.ndarray, np.ndarray, dict[str, np.ndarray], list[tuple[int, int, int, int]]]:
    weights = np.ones((GRID_SIZE, GRID_SIZE), dtype=np.float32)
    protected = np.zeros((GRID_SIZE, GRID_SIZE), dtype=bool)
    edge = edge_strength(rgb_grid, occupied)
    if design_mode != "flat":
        weights += np.clip(edge / 65.0, 0, 2.0)
        protected |= occupied & (edge >= 70)

    target_focus = [
        map_box_to_grid(
            box,
            layout["source_crop"],
            layout.get("scale_xy", layout["scale"]),
            layout["offset"],
        )
        for box in focus_boxes
    ]
    for target_box in target_focus:
        focus = box_mask(target_box, padding=1) & occupied
        weights[focus] += focus_weight
        protected |= focus & (edge >= 30)

    features: dict[str, np.ndarray] = {}
    face_box = layout.get("target_face_box")
    if design_mode != "flat" and face_box:
        face = box_mask(face_box, padding=1) & occupied
        weights[face] += 7.0
        if portrait_view == "front":
            features = {
                "left_brow": feature_zone(face_box, 0.31, 0.33, 0.16, 0.07) & occupied,
                "right_brow": feature_zone(face_box, 0.69, 0.33, 0.16, 0.07) & occupied,
                "left_eye": feature_zone(face_box, 0.30, 0.48, 0.23, 0.22) & occupied,
                "right_eye": feature_zone(face_box, 0.70, 0.48, 0.23, 0.22) & occupied,
                "nose": feature_zone(face_box, 0.52, 0.68, 0.10, 0.14) & occupied,
                "mouth": feature_zone(face_box, 0.50, 0.83, 0.25, 0.15) & occupied,
                "left_cheek": feature_zone(face_box, 0.20, 0.64, 0.13, 0.12) & occupied,
                "right_cheek": feature_zone(face_box, 0.80, 0.64, 0.13, 0.12) & occupied,
            }
        else:
            facing_left = portrait_view == "profile-left"
            eye_x = 0.44 if facing_left else 0.56
            nose_x = 0.22 if facing_left else 0.78
            mouth_x = 0.27 if facing_left else 0.73
            cheek_x = 0.39 if facing_left else 0.61
            features = {
                "visible_brow": feature_zone(face_box, eye_x, 0.31, 0.20, 0.09) & occupied,
                "visible_eye": feature_zone(face_box, eye_x, 0.48, 0.25, 0.23) & occupied,
                "nose": feature_zone(face_box, nose_x, 0.67, 0.13, 0.16) & occupied,
                "mouth": feature_zone(face_box, mouth_x, 0.82, 0.23, 0.16) & occupied,
                "visible_cheek": feature_zone(face_box, cheek_x, 0.66, 0.18, 0.13) & occupied,
            }
        for zone in features.values():
            weights[zone] += 11.0
            protected |= zone
        protected |= face & (edge >= 28)

    if accent_color is not None and design_mode != "flat":
        target = np.asarray(accent_color, dtype=np.float32)
        difference = np.linalg.norm(rgb_grid.astype(np.float32) - target, axis=2)
        closeness = np.clip(1 - difference / 145.0, 0, 1)
        accent = occupied & (closeness >= 0.30)
        weights += accent_weight * closeness.astype(np.float32) * accent
        protected |= accent & ((closeness >= 0.52) | (edge >= 25))

    weights[~occupied] = 0
    return weights, protected, features, target_focus


def reinforce_face_features(
    labels: np.ndarray,
    occupied: np.ndarray,
    rgb_grid: np.ndarray,
    selected: list[int],
    palette: list[dict],
    feature_zones: dict[str, np.ndarray],
    face_box: tuple[int, int, int, int] | None,
    design_mode: str = "portrait-cartoon",
) -> tuple[np.ndarray, list[dict]]:
    """Draw a compact comic-face symbol with clustered eyes, brows, nose, and mouth."""
    if not feature_zones or not face_box:
        return labels, []
    labels = labels.copy()
    selected_rgb = np.asarray([palette[index]["rgb"] for index in selected], dtype=np.float32)
    luminance = selected_rgb @ np.asarray([0.2126, 0.7152, 0.0722])
    dark_label = int(np.argmin(luminance))
    x, y, width, height = face_box
    face_pixels = feature_zone(face_box, 0.50, 0.58, 0.30, 0.34) & occupied
    face_ys, face_xs = np.where(face_pixels)
    if not len(face_xs):
        return labels, []

    center_x = max(0, min(GRID_SIZE - 1, round(x + 0.50 * width)))
    local_skin = rgb_grid[face_ys, face_xs].astype(np.float32)
    skin_sample = np.median(local_skin, axis=0)
    skin_label = int(np.argmin(np.linalg.norm(selected_rgb - skin_sample, axis=1)))
    shadow_target = np.clip(skin_sample * np.asarray([0.80, 0.72, 0.68]), 0, 255)
    overly_red_shadow = np.maximum(selected_rgb[:, 0] - selected_rgb[:, 1] - 45, 0) * 4.0
    cool_shadow = np.maximum(selected_rgb[:, 2] - selected_rgb[:, 1] - 5, 0) * 5.0
    shadow_scores = np.linalg.norm(selected_rgb - shadow_target, axis=1) + overly_red_shadow + cool_shadow
    shadow_label = int(np.argmin(shadow_scores))
    nose_target = np.asarray([215, 158, 132], dtype=np.float32)
    nose_penalty = (
        np.maximum(selected_rgb[:, 1] - selected_rgb[:, 0] + 4, 0) * 8.0
        + np.maximum(selected_rgb[:, 2] - selected_rgb[:, 0] + 8, 0) * 5.0
    )
    nose_label = int(np.argmin(np.linalg.norm(selected_rgb - nose_target, axis=1) + nose_penalty))
    anchors: list[dict] = []

    used_cells: set[tuple[int, int]] = set()

    def place(feature: str, target_x: int, target_y: int, label: int, zone_name: str, radius: int = 2) -> bool:
        zone = feature_zones.get(zone_name)
        if zone is None:
            return False
        candidates: list[tuple[int, int, int]] = []
        for search_y in range(max(0, target_y - radius), min(GRID_SIZE, target_y + radius + 1)):
            for search_x in range(max(0, target_x - radius), min(GRID_SIZE, target_x + radius + 1)):
                if not occupied[search_y, search_x] or not zone[search_y, search_x]:
                    continue
                if (search_y, search_x) in used_cells:
                    continue
                distance = abs(search_x - target_x) + abs(search_y - target_y)
                candidates.append((distance, search_y, search_x))
        if not candidates:
            return False
        _, placed_y, placed_x = min(candidates)
        labels[placed_y, placed_x] = label
        used_cells.add((placed_y, placed_x))
        anchors.append(
            {
                "feature": feature,
                "x": placed_x + 1,
                "y": placed_y + 1,
                "code": palette[selected[label]]["code"],
            }
        )
        return True

    def place_exact(feature: str, target_x: int, target_y: int, label: int) -> bool:
        """Place a protected feature cell without allowing one-sided positional drift."""
        if not (0 <= target_x < GRID_SIZE and 0 <= target_y < GRID_SIZE):
            return False
        if not occupied[target_y, target_x] or (target_y, target_x) in used_cells:
            return False
        labels[target_y, target_x] = label
        used_cells.add((target_y, target_x))
        anchors.append(
            {
                "feature": feature,
                "x": target_x + 1,
                "y": target_y + 1,
                "code": palette[selected[label]]["code"],
            }
        )
        return True

    eye_soft_target = np.asarray([92, 55, 38], dtype=np.float32)
    eye_soft_label = int(np.argmin(np.linalg.norm(selected_rgb - eye_soft_target, axis=1)))
    brow_target = np.asarray([48, 31, 28], dtype=np.float32)
    brow_label = int(np.argmin(np.linalg.norm(selected_rgb - brow_target, axis=1)))
    eye_white_target = np.asarray([248, 240, 220], dtype=np.float32)
    eye_white_label = int(np.argmin(np.linalg.norm(selected_rgb - eye_white_target, axis=1)))
    # Use a muted rose darker than blush; brown/gray lips read as a moustache.
    mouth_target = np.asarray([180, 120, 125], dtype=np.float32)
    mouth_saturation = selected_rgb.max(axis=1) - selected_rgb.min(axis=1)
    mouth_penalty = (
        np.maximum(selected_rgb[:, 1] - selected_rgb[:, 0] + 8, 0) * 3.0
        + np.maximum(selected_rgb[:, 2] - selected_rgb[:, 0] + 8, 0) * 3.0
        + np.maximum(28 - mouth_saturation, 0) * 2.0
    )
    mouth_label = int(np.argmin(np.linalg.norm(selected_rgb - mouth_target, axis=1) + mouth_penalty))
    if shadow_label == mouth_label and len(selected_rgb) > 1:
        shadow_scores = shadow_scores.copy()
        shadow_scores[mouth_label] = np.inf
        shadow_label = int(np.argmin(shadow_scores))

    if design_mode == "portrait-pose":
        # Pose-preserving bead portraits use the reference-example face grammar:
        # simple dark vertical eyes, flat cheeks, one tiny mouth, no brows/nose.
        blush_target = np.asarray([253, 149, 123], dtype=np.float32)
        blush_label = int(np.argmin(np.linalg.norm(selected_rgb - blush_target, axis=1)))
        target_eye_y = round(y + 0.46 * height)
        eye_columns = 1 if width < 18 else 2
        target_left_x = round(x + 0.32 * width)
        target_right_x = round(x + 0.68 * width)
        left_offsets = [0] if eye_columns == 1 else [-1, 0]
        right_offsets = [0] if eye_columns == 1 else [0, 1]

        # Search one shared translation for both eyes. Never let each eye drift to
        # its own nearest occupied cell: that creates a cross-eyed/staggered face.
        paired_layout: tuple[int, int, list[int], list[int]] | None = None
        shared_shifts = sorted(
            ((dx, dy) for dy in range(-2, 3) for dx in range(-2, 3)),
            key=lambda shift: (abs(shift[0]) + abs(shift[1]), abs(shift[1]), abs(shift[0]), shift[1], shift[0]),
        )
        for shared_dx, shared_dy in shared_shifts:
            eye_y = target_eye_y + shared_dy
            left_cells = [target_left_x + shared_dx + offset for offset in left_offsets]
            right_cells = [target_right_x + shared_dx + offset for offset in right_offsets]
            candidate_cells = [
                ("left_eye", cell_x, cell_y)
                for cell_x in left_cells
                for cell_y in (eye_y, eye_y + 1)
            ] + [
                ("right_eye", cell_x, cell_y)
                for cell_x in right_cells
                for cell_y in (eye_y, eye_y + 1)
            ]
            if all(
                0 <= cell_x < GRID_SIZE
                and 0 <= cell_y < GRID_SIZE
                and occupied[cell_y, cell_x]
                and feature_zones[feature][cell_y, cell_x]
                for feature, cell_x, cell_y in candidate_cells
            ):
                paired_layout = (eye_y, shared_dx, left_cells, right_cells)
                break

        if paired_layout is not None:
            eye_y, _, left_cells, right_cells = paired_layout
            # Clear an equal skin-colored buffer around both eyes so neither eye
            # visually merges with bangs, hair shadows, cheeks, or stray shading.
            for eye_cells in (left_cells, right_cells):
                for clear_y in range(eye_y - 1, eye_y + 3):
                    for clear_x in range(min(eye_cells) - 1, max(eye_cells) + 2):
                        if (
                            0 <= clear_x < GRID_SIZE
                            and 0 <= clear_y < GRID_SIZE
                            and x <= clear_x < x + width
                            and y <= clear_y < y + height
                            and occupied[clear_y, clear_x]
                        ):
                            labels[clear_y, clear_x] = skin_label
            for feature, eye_cells in (("left_eye", left_cells), ("right_eye", right_cells)):
                for eye_x in eye_cells:
                    place_exact(feature, eye_x, eye_y, dark_label)
                    place_exact(feature, eye_x, eye_y + 1, dark_label)

        cheek_cells = 1 if width < 14 else 2
        for feature, cheek_x in (
            ("left_cheek", round(x + 0.20 * width)),
            ("right_cheek", round(x + 0.80 * width)),
        ):
            for delta_x in range(cheek_cells):
                place(feature, cheek_x + delta_x, round(y + 0.64 * height), blush_label, feature)

        place("mouth", round(x + 0.50 * width), round(y + 0.72 * height), blush_label, "mouth")
        return labels, anchors

    eye_y = round(y + 0.44 * height)
    left_eye_x = round(x + 0.29 * width)
    right_eye_x = round(x + 0.71 * width)
    # Treat the anime eyes as one paired feature. A shared translation preserves
    # baseline, spacing, and shape; independent nearest-cell snapping causes the
    # crossed/staggered-eye failure that is especially visible at bead scale.
    almond_pattern = (
        (-1, 0, dark_label),
        (0, 0, dark_label),
        (1, 0, dark_label),
        (-2, 1, dark_label),
        (-1, 1, eye_white_label),
        (0, 1, dark_label),
        (1, 1, eye_white_label),
        (2, 1, dark_label),
        (-2, 2, dark_label),
        (-1, 2, eye_white_label),
        (0, 2, eye_soft_label),
        (1, 2, eye_white_label),
        (2, 2, dark_label),
        (-1, 3, dark_label),
        (0, 3, eye_soft_label),
        (1, 3, dark_label),
    )
    compact_pattern = (
        (-1, 0, dark_label),
        (0, 0, dark_label),
        (1, 0, dark_label),
        (-1, 1, eye_white_label),
        (0, 1, dark_label),
        (1, 1, eye_white_label),
        (-1, 2, dark_label),
        (0, 2, eye_soft_label),
        (1, 2, dark_label),
    )
    paired_eye_layout: tuple[int, int, tuple[tuple[int, int, int], ...]] | None = None
    shared_shifts = sorted(
        ((dx, dy) for dy in range(-2, 3) for dx in range(-2, 3)),
        key=lambda shift: (abs(shift[0]) + abs(shift[1]), abs(shift[1]), abs(shift[0]), shift[1], shift[0]),
    )
    for pattern in (almond_pattern, compact_pattern):
        for shared_dx, shared_dy in shared_shifts:
            if all(
                0 <= center_x + shared_dx + delta_x < GRID_SIZE
                and 0 <= eye_y + shared_dy + delta_y < GRID_SIZE
                and occupied[eye_y + shared_dy + delta_y, center_x + shared_dx + delta_x]
                and feature_zones[feature][eye_y + shared_dy + delta_y, center_x + shared_dx + delta_x]
                for feature, center_x in (("left_eye", left_eye_x), ("right_eye", right_eye_x))
                for delta_x, delta_y, _ in pattern
            ):
                paired_eye_layout = (shared_dx, shared_dy, pattern)
                break
        if paired_eye_layout is not None:
            break

    if paired_eye_layout is not None:
        shared_dx, shared_dy, eye_pattern = paired_eye_layout
        left_eye_x += shared_dx
        right_eye_x += shared_dx
        eye_y += shared_dy
        minimum_dx = min(delta_x for delta_x, _, _ in eye_pattern)
        maximum_dx = max(delta_x for delta_x, _, _ in eye_pattern)
        maximum_dy = max(delta_y for _, delta_y, _ in eye_pattern)
        for eye_center_x in (left_eye_x, right_eye_x):
            for clear_y in range(eye_y - 1, eye_y + maximum_dy + 2):
                for clear_x in range(eye_center_x + minimum_dx - 1, eye_center_x + maximum_dx + 2):
                    if (
                        0 <= clear_x < GRID_SIZE
                        and 0 <= clear_y < GRID_SIZE
                        and x <= clear_x < x + width
                        and y <= clear_y < y + height
                        and occupied[clear_y, clear_x]
                    ):
                        labels[clear_y, clear_x] = skin_label
        for feature, eye_center_x in (("left_eye", left_eye_x), ("right_eye", right_eye_x)):
            for delta_x, delta_y, label in eye_pattern:
                place_exact(feature, eye_center_x + delta_x, eye_y + delta_y, label)

    brow_y = eye_y - 2
    # Two dark cells form a thin horizontal brow. The following row remains skin,
    # preventing the eyebrow from merging into the four-cell upper eyelash.
    for feature, brow_x in (("left_brow", left_eye_x), ("right_brow", right_eye_x)):
        place(feature, brow_x - 1, brow_y, brow_label, feature)
        place(feature, brow_x, brow_y, brow_label, feature)

    nose_y = round(y + 0.68 * height)
    place_exact("nose", center_x, nose_y, nose_label)

    mouth_y = round(y + 0.83 * height)
    # Two rose cells form a restrained smile; a three-cell V overwhelms a compact bead face.
    place_exact("mouth", center_x - 1, mouth_y, mouth_label)
    place_exact("mouth", center_x, mouth_y, mouth_label)

    return labels, anchors


def preserve_cartoon_eye_catchlights(
    labels: np.ndarray,
    occupied: np.ndarray,
    rgb_grid: np.ndarray,
    selected: list[int],
    palette: list[dict],
    feature_zones: dict[str, np.ndarray],
    face_box: tuple[int, int, int, int] | None,
    portrait_view: str = "front",
) -> tuple[np.ndarray, list[dict]]:
    """Place reference-style white bead groups inside the detected pupils.

    The approved construction reference uses a compact white reflective plane
    isolated inside each dark pupil, not a dot on skin and not a horizontal bar
    merged with the sclera. Detect the pupil connected component first, then
    place the same relative motif in both eyes: one restrained lower-left
    catchlight on 52×52 or a compact 2×2 block on 78×78. Never place a highlight on skin,
    brow, hair, sclera, or outside the existing dark eye component.
    """
    if not feature_zones or not face_box:
        return labels, []
    labels = labels.copy()
    selected_rgb = np.asarray([palette[index]["rgb"] for index in selected], dtype=np.float32)
    luminance = selected_rgb @ np.asarray([0.2126, 0.7152, 0.0722])
    white_label = int(np.argmin(np.linalg.norm(selected_rgb - np.asarray([255, 255, 255]), axis=1)))
    white_code = palette[selected[white_label]]["code"]
    face_x, face_y, face_width, face_height = face_box
    anchors: list[dict] = []
    target_count = 1 if GRID_SIZE == 52 else 4

    def components(mask: np.ndarray) -> list[list[tuple[int, int]]]:
        seen = np.zeros(mask.shape, dtype=bool)
        found: list[list[tuple[int, int]]] = []
        for start_y, start_x in zip(*np.where(mask)):
            if seen[start_y, start_x]:
                continue
            queue = deque([(int(start_y), int(start_x))])
            seen[start_y, start_x] = True
            component: list[tuple[int, int]] = []
            while queue:
                cell_y, cell_x = queue.popleft()
                component.append((cell_y, cell_x))
                for delta_y, delta_x in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    next_y, next_x = cell_y + delta_y, cell_x + delta_x
                    if (
                        0 <= next_y < GRID_SIZE
                        and 0 <= next_x < GRID_SIZE
                        and mask[next_y, next_x]
                        and not seen[next_y, next_x]
                    ):
                        seen[next_y, next_x] = True
                        queue.append((next_y, next_x))
            found.append(component)
        return found

    eye_specs = (
        (
            ("left_eye_highlight", "left_eye", 0.30),
            ("right_eye_highlight", "right_eye", 0.70),
        )
        if portrait_view == "front"
        else (
            (
                "visible_eye_highlight",
                "visible_eye",
                0.44 if portrait_view == "profile-left" else 0.56,
            ),
        )
    )
    for feature, zone_name, center_ratio in eye_specs:
        zone = feature_zones.get(zone_name)
        if zone is None:
            continue
        expected_x = face_x + center_ratio * face_width
        # Anime-Q pupils sit in the upper half of the declared face box.  Using
        # the full generic eye-zone center (0.48) can drift into cheek/hair
        # shadows, especially on the viewer-right side.
        expected_y = face_y + 0.40 * face_height
        ys, xs = np.where(zone & occupied)
        if not len(xs):
            continue
        label_luminance = np.full((GRID_SIZE, GRID_SIZE), 255.0, dtype=np.float32)
        label_luminance[occupied] = luminance[labels[occupied]]
        source_rgb = rgb_grid.astype(np.float32)
        source_luminance = source_rgb @ np.asarray([0.2126, 0.7152, 0.0722], dtype=np.float32)
        grid_y, grid_x = np.indices((GRID_SIZE, GRID_SIZE))
        pupil_window = (
            (np.abs(grid_x - expected_x) <= max(2, round(0.12 * face_width)))
            & (np.abs(grid_y - expected_y) <= max(2, round(0.13 * face_height)))
        )
        search = (
            zone
            & occupied
            & pupil_window
            & (label_luminance <= 125)
            & (source_luminance <= 155)
        )
        pupil_components = [component for component in components(search) if len(component) >= target_count]
        if not pupil_components:
            raise ValueError(f"Could not locate a {target_count}-cell dark pupil for {zone_name}")

        def component_score(component: list[tuple[int, int]]) -> tuple[float, float]:
            center_cell_y = float(np.mean([cell_y for cell_y, _ in component]))
            center_cell_x = float(np.mean([cell_x for _, cell_x in component]))
            distance = abs(center_cell_x - expected_x) + 1.3 * abs(center_cell_y - expected_y)
            return distance - 0.10 * len(component), -float(len(component))

        pupil = min(pupil_components, key=component_score)
        pupil_set = set(pupil)
        minimum_y = min(cell_y for cell_y, _ in pupil)
        maximum_y = max(cell_y for cell_y, _ in pupil)
        minimum_x = min(cell_x for _, cell_x in pupil)
        maximum_x = max(cell_x for _, cell_x in pupil)

        desired_offsets = (
            ((0, 0),)
            if GRID_SIZE == 52
            else ((0, 0), (1, 0), (0, 1), (1, 1))
        )
        target_x = float(minimum_x) if GRID_SIZE == 52 else minimum_x + max(1.0, 0.35 * (maximum_x - minimum_x))
        # One shared face-relative top row keeps the two highlight motifs
        # aligned even when the detected pupil bounding boxes differ by a cell.
        target_y = round(expected_y) if GRID_SIZE == 52 else round(expected_y) - 1
        possible_origins = sorted(
            pupil,
            key=lambda cell: (
                abs(cell[1] - target_x) + abs(cell[0] - target_y),
                cell[0],
                cell[1],
            ),
        )
        chosen_cells: list[tuple[int, int]] = []
        for origin_y, origin_x in possible_origins:
            motif = [(origin_y + delta_y, origin_x + delta_x) for delta_x, delta_y in desired_offsets]
            if all(cell in pupil_set for cell in motif):
                chosen_cells = motif
                break
        if not chosen_cells:
            target_x = minimum_x + 0.35 * (maximum_x - minimum_x)
            target_y = minimum_y + 0.35 * (maximum_y - minimum_y)
            chosen_cells = sorted(
                pupil,
                key=lambda cell: (
                    abs(cell[1] - target_x) + abs(cell[0] - target_y),
                    -cell[0],
                    cell[1],
                ),
            )[:target_count]
            connected = set(chosen_cells)
            if len(connected) != target_count:
                raise ValueError(f"Could not build a compact {target_count}-cell highlight for {zone_name}")

        for cell_y, cell_x in chosen_cells:
            labels[cell_y, cell_x] = white_label
            anchors.append(
                {
                    "feature": feature,
                    "x": cell_x + 1,
                    "y": cell_y + 1,
                    "code": white_code,
                    "pupil_bbox": [
                        minimum_x + 1,
                        minimum_y + 1,
                        maximum_x - minimum_x + 1,
                        maximum_y - minimum_y + 1,
                    ],
                    "layout": "shared-lower-left-single" if GRID_SIZE == 52 else "inner-left-2x2",
                }
            )
    return labels, anchors


def flatten_cartoon_face_planes(
    labels: np.ndarray,
    occupied: np.ndarray,
    rgb_grid: np.ndarray,
    selected: list[int],
    palette: list[dict],
    face_box: tuple[int, int, int, int] | None,
) -> np.ndarray:
    """Reduce the face to one skin fill and two hair tones before drawing features."""
    if not face_box:
        return labels
    labels = labels.copy()
    x, y, width, height = face_box
    face = box_mask(face_box) & occupied
    core = feature_zone(face_box, 0.50, 0.58, 0.28, 0.34) & occupied
    core_y, core_x = np.where(core)
    if not len(core_x):
        return labels
    skin_sample = np.median(rgb_grid[core_y, core_x].astype(np.float32), axis=0)
    color_distance = np.linalg.norm(rgb_grid.astype(np.float32) - skin_sample, axis=2)
    red, green, blue = (rgb_grid[:, :, index].astype(np.int16) for index in range(3))
    skin = face & (color_distance <= 88) & (red >= blue - 5) & (green >= blue - 18)
    if int(skin.sum()) < 12:
        return labels

    selected_rgb = np.asarray([palette[index]["rgb"] for index in selected], dtype=np.float32)
    base_label = int(np.argmin(np.linalg.norm(selected_rgb - skin_sample, axis=1)))
    labels[skin] = base_label

    source_luminance = rgb_grid.astype(np.float32) @ np.asarray([0.2126, 0.7152, 0.0722])
    # The face box is art-directed as a clean icon: every non-skin cell is hair
    # before the explicit brows/eyes/nose/mouth pass redraws facial features.
    # This prevents isolated transition colors around the eyes and jaw.
    hair = face & ~skin
    hair_base_target = np.asarray([42, 32, 34], dtype=np.float32)
    hair_light_target = np.asarray([104, 68, 58], dtype=np.float32)
    hair_base_label = int(np.argmin(np.linalg.norm(selected_rgb - hair_base_target, axis=1)))
    hair_light_label = int(np.argmin(np.linalg.norm(selected_rgb - hair_light_target, axis=1)))
    hair_light = hair & (source_luminance >= 72)
    labels[hair] = hair_base_label
    labels[hair_light] = hair_light_label
    return labels


def merge_small_islands(
    labels: np.ndarray,
    occupied: np.ndarray,
    row_index: np.ndarray,
    distances: np.ndarray,
    selected: list[int],
    rgb_grid: np.ndarray,
    min_island: int,
    protected: np.ndarray | None = None,
) -> np.ndarray:
    if min_island <= 1:
        return labels
    labels = labels.copy()
    contrast = edge_strength(rgb_grid, occupied)
    for _ in range(2):
        visited = np.zeros_like(occupied, dtype=bool)
        changed = False
        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                if not occupied[y, x] or visited[y, x]:
                    continue
                label = int(labels[y, x])
                queue = deque([(y, x)])
                visited[y, x] = True
                component: list[tuple[int, int]] = []
                boundary_labels: set[int] = set()
                while queue:
                    cy, cx = queue.popleft()
                    component.append((cy, cx))
                    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        ny, nx = cy + dy, cx + dx
                        if not (0 <= ny < GRID_SIZE and 0 <= nx < GRID_SIZE) or not occupied[ny, nx]:
                            continue
                        neighbor = int(labels[ny, nx])
                        if neighbor == label and not visited[ny, nx]:
                            visited[ny, nx] = True
                            queue.append((ny, nx))
                        elif neighbor != label:
                            boundary_labels.add(neighbor)
                if len(component) >= min_island or not boundary_labels:
                    continue
                if protected is not None and any(bool(protected[cy, cx]) for cy, cx in component):
                    continue
                if max(float(contrast[cy, cx]) for cy, cx in component) >= 52:
                    continue
                rows = [int(row_index[cy, cx]) for cy, cx in component]
                replacement = min(
                    boundary_labels,
                    key=lambda candidate: float(distances[rows, selected[candidate]].sum()),
                )
                for cy, cx in component:
                    labels[cy, cx] = replacement
                changed = True
        if not changed:
            break
    return labels


def load_font(size: int) -> ImageFont.ImageFont:
    candidates = (
        Path("C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/simhei.ttf"),
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
    )
    for candidate in candidates:
        if candidate.is_file():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default()


def draw_centered(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, font, fill) -> None:
    box = draw.textbbox((0, 0), text, font=font)
    width, height = box[2] - box[0], box[3] - box[1]
    draw.text((xy[0] - width / 2, xy[1] - height / 2), text, font=font, fill=fill)


def make_bead_layout_preview(
    code_grid: list[list[str | None]],
    palette_by_code: dict[str, dict],
    counts: Counter,
) -> Image.Image:
    """Render a clean, size-labelled fuse-bead effect image for visual review."""
    canvas_size = 1200
    board_size = 1000
    board_left = (canvas_size - board_size) / 2
    board_top = 115
    cell = board_size / GRID_SIZE
    bead_radius = max(2.3, cell * 0.43)
    hole_radius = max(1.0, cell * 0.14)
    canvas = Image.new("RGBA", (canvas_size, canvas_size), (246, 244, 240, 255))
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.rounded_rectangle(
        (board_left - 18, board_top - 18, board_left + board_size + 18, board_top + board_size + 18),
        radius=26,
        fill=(255, 255, 255, 255),
        outline=(210, 205, 197, 255),
        width=3,
    )
    for y, row in enumerate(code_grid):
        for x, code in enumerate(row):
            if code is None:
                continue
            red, green, blue = palette_by_code[code]["rgb"]
            center_x = board_left + (x + 0.5) * cell
            center_y = board_top + (y + 0.5) * cell
            bounds = (
                center_x - bead_radius,
                center_y - bead_radius,
                center_x + bead_radius,
                center_y + bead_radius,
            )
            shadow = tuple(value + 1.2 for value in bounds)
            draw.ellipse(shadow, fill=(40, 35, 30, 45))
            draw.ellipse(bounds, fill=(red, green, blue, 255), outline=(30, 25, 20, 90), width=1)
            draw.ellipse(
                (
                    center_x - hole_radius,
                    center_y - hole_radius,
                    center_x + hole_radius,
                    center_y + hole_radius,
                ),
                fill=(max(0, red - 38), max(0, green - 38), max(0, blue - 38), 220),
            )
            highlight_radius = max(0.7, cell * 0.055)
            draw.ellipse(
                (
                    center_x - bead_radius * 0.42 - highlight_radius,
                    center_y - bead_radius * 0.42 - highlight_radius,
                    center_x - bead_radius * 0.42 + highlight_radius,
                    center_y - bead_radius * 0.42 + highlight_radius,
                ),
                fill=(255, 255, 255, 125),
            )
    footer_font = load_font(25)
    footer = f"{GRID_SIZE}x{GRID_SIZE}  |  {len(counts)} colors  |  {sum(counts.values())} beads"
    draw_centered(draw, (canvas_size // 2, 1155), footer, footer_font, (45, 42, 38, 255))
    return canvas.convert("RGB")


def make_grid_chart(
    code_grid: list[list[str | None]],
    used_colors: list[dict],
    counts: Counter,
    title: str,
    maximum_colors: int,
) -> Image.Image:
    cell = 22
    margin = 46
    legend_width = 330
    chart_size = GRID_SIZE * cell
    height = margin + chart_size + 44
    canvas = Image.new("RGB", (margin + chart_size + legend_width, height), "white")
    draw = ImageDraw.Draw(canvas)
    cell_font = load_font(7)
    axis_font = load_font(11)
    title_font = load_font(18)
    legend_font = load_font(13)
    draw.text((12, 10), title, font=title_font, fill="black")
    color_by_code = {color["code"]: color for color in used_colors}
    for y in range(GRID_SIZE):
        for x in range(GRID_SIZE):
            left = margin + x * cell
            top = margin + y * cell
            code = code_grid[y][x]
            # Empty pegs use a gray checkerboard. Opaque white bead cells remain
            # white and carry a MARD code, so they cannot be mistaken for holes.
            fill = (
                (230, 230, 230) if (x + y) % 2 == 0 else (245, 245, 245)
            ) if code is None else color_by_code[code]["hex"]
            draw.rectangle((left, top, left + cell, top + cell), fill=fill)
            if code is not None:
                r, g, b = color_by_code[code]["rgb"]
                text_fill = "black" if 0.2126 * r + 0.7152 * g + 0.0722 * b > 145 else "white"
                draw_centered(draw, (left + cell // 2, top + cell // 2), code, cell_font, text_fill)
    for index in range(GRID_SIZE + 1):
        position = margin + index * cell
        major = index % 10 == 0
        color = (210, 45, 45) if major else (205, 205, 205)
        width = 2 if major else 1
        draw.line((position, margin, position, margin + chart_size), fill=color, width=width)
        draw.line((margin, position, margin + chart_size, position), fill=color, width=width)
        if index < GRID_SIZE and (index == 0 or (index + 1) % 5 == 0):
            draw_centered(draw, (margin + index * cell + cell // 2, margin - 12), str(index + 1), axis_font, "black")
            draw_centered(draw, (margin - 16, margin + index * cell + cell // 2), str(index + 1), axis_font, "black")
    legend_x = margin + chart_size + 25
    draw.text((legend_x, 18), f"颜色 {len(used_colors)} / {maximum_colors}", font=title_font, fill="black")
    y = 52
    for color in sorted(used_colors, key=lambda item: natural_code_key(item["code"])):
        draw.rectangle((legend_x, y, legend_x + 24, y + 24), fill=color["hex"], outline="black")
        draw.text((legend_x + 34, y + 4), f"{color['code']}  {counts[color['code']]}颗", font=legend_font, fill="black")
        y += 31
    draw.text((legend_x, min(height - 60, y + 12)), "HEX为屏幕近似值；实物以批次为准", font=axis_font, fill=(90, 90, 90))
    return canvas


def mirror_box_x(box: tuple[int, int, int, int] | list[int] | None) -> tuple[int, int, int, int] | None:
    """Mirror a grid-space box horizontally without changing its size."""
    if box is None:
        return None
    x, y, width, height = (int(value) for value in box)
    return GRID_SIZE - x - width, y, width, height


def mirror_layout_x(layout: dict) -> dict:
    """Return construction-space layout metadata mirrored from the input."""
    mirrored = dict(layout)
    for key in ("target_face_box", "target_head_box", "target_body_box"):
        if mirrored.get(key) is not None:
            mirrored[key] = mirror_box_x(mirrored[key])
    return mirrored


def mirror_feature_anchors_x(feature_anchors: list[dict]) -> list[dict]:
    """Mirror one-based feature coordinates; layout boxes elsewhere are zero-based."""
    mirrored_anchors: list[dict] = []
    for anchor in feature_anchors:
        mirrored = dict(anchor)
        if "x" in mirrored:
            mirrored["x"] = GRID_SIZE + 1 - int(mirrored["x"])
        for key, value in list(mirrored.items()):
            if key.endswith("_bbox") and isinstance(value, (tuple, list)) and len(value) == 4:
                x, y, width, height = (int(part) for part in value)
                mirrored_box = (GRID_SIZE + 2 - x - width, y, width, height)
                mirrored[key] = list(mirrored_box) if isinstance(value, list) else mirrored_box
        mirrored_anchors.append(mirrored)
    return mirrored_anchors


def write_outputs(
    output: Path,
    fitted: Image.Image,
    code_grid: list[list[str | None]],
    palette: list[dict],
    palette_path: Path,
    labels: np.ndarray,
    occupied: np.ndarray,
    row_index: np.ndarray,
    distances: np.ndarray,
    selected: list[int],
    reserve_ratio: float,
    title: str,
    cutout_method: str,
    args: argparse.Namespace,
    semantic_weights: np.ndarray,
    layout: dict,
    feature_anchors: list[dict],
    target_focus_boxes: list[tuple[int, int, int, int]],
) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    palette_by_code = {color["code"]: color for color in palette}
    counts = Counter(code for row in code_grid for code in row if code is not None)
    used_colors = [palette_by_code[code] for code in counts]
    white_codes = {
        code
        for code in counts
        if min(palette_by_code[code]["rgb"]) >= 250
        and max(palette_by_code[code]["rgb"]) - min(palette_by_code[code]["rgb"]) <= 8
    }
    opaque_white_cell_count = sum(counts[code] for code in white_codes)

    rgba = np.zeros((GRID_SIZE, GRID_SIZE, 4), dtype=np.uint8)
    quant_errors: list[float] = []
    for y in range(GRID_SIZE):
        for x in range(GRID_SIZE):
            code = code_grid[y][x]
            if code is None:
                continue
            rgba[y, x, :3] = palette_by_code[code]["rgb"]
            rgba[y, x, 3] = 255
            row = int(row_index[y, x])
            label = int(labels[y, x])
            quant_errors.append(float(distances[row, selected[label]]))
    pattern = Image.fromarray(rgba, mode="RGBA")
    pattern.save(output / "pattern.png")
    preview_scale = 20 if GRID_SIZE == 52 else 14
    preview_size = GRID_SIZE * preview_scale
    pattern.resize((preview_size, preview_size), RESAMPLING.NEAREST).save(output / "preview.png")
    presentation_pattern = pattern.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    presentation_pattern.save(output / "presentation-pattern.png")
    presentation_pattern.resize((preview_size, preview_size), RESAMPLING.NEAREST).save(
        output / "presentation-preview.png"
    )
    checker = np.zeros((GRID_SIZE, GRID_SIZE, 3), dtype=np.uint8)
    for checker_y in range(GRID_SIZE):
        for checker_x in range(GRID_SIZE):
            checker[checker_y, checker_x] = (
                (224, 224, 224) if (checker_x + checker_y) % 2 == 0 else (244, 244, 244)
            )
    checker_preview = Image.fromarray(checker, mode="RGB")
    checker_preview.paste(pattern.convert("RGB"), mask=pattern.getchannel("A"))
    checker_preview.resize((preview_size, preview_size), RESAMPLING.NEAREST).save(output / "preview-on-grid.png")
    make_bead_layout_preview(code_grid, palette_by_code, counts).save(output / "bead-layout-preview.png")
    face_box = layout.get("target_face_box")
    if face_box:
        face_x, face_y, face_width, face_height = face_box
        crop_box = (
            max(0, face_x - 2),
            max(0, face_y - 2),
            min(GRID_SIZE, face_x + face_width + 2),
            min(GRID_SIZE, face_y + face_height + 2),
        )
        face_pattern = pattern.crop(crop_box)
        face_canvas = Image.new("RGB", face_pattern.size, "white")
        face_canvas.paste(face_pattern.convert("RGB"), mask=face_pattern.getchannel("A"))
        face_canvas.resize((face_canvas.width * 32, face_canvas.height * 32), RESAMPLING.NEAREST).save(
            output / "face-detail.png"
        )
    distance = Image.new("RGB", (GRID_SIZE, GRID_SIZE), (224, 224, 224))
    distance.paste(pattern.convert("RGB"), mask=pattern.getchannel("A"))
    distance.resize((260, 260), RESAMPLING.LANCZOS).save(output / "distance-preview.png")
    fitted.resize((520, 520), RESAMPLING.NEAREST).save(output / "fitted-subject.png")
    make_grid_chart(code_grid, used_colors, counts, title, args.max_colors).save(output / "grid.png")

    weight_max = max(1.0, float(semantic_weights.max()))
    normalized = np.clip(semantic_weights / weight_max, 0, 1)
    heat = np.zeros((GRID_SIZE, GRID_SIZE, 4), dtype=np.uint8)
    heat[:, :, 0] = (255 * normalized).astype(np.uint8)
    heat[:, :, 1] = (210 * np.sqrt(normalized)).astype(np.uint8)
    heat[:, :, 2] = (50 * (1 - normalized)).astype(np.uint8)
    heat[:, :, 3] = np.where(occupied, 255, 0).astype(np.uint8)
    Image.fromarray(heat, mode="RGBA").resize((520, 520), RESAMPLING.NEAREST).save(output / "semantic-weight.png")

    design_preview = fitted.resize((520, 520), RESAMPLING.NEAREST).convert("RGBA")
    design_draw = ImageDraw.Draw(design_preview)
    body_box = layout.get("target_body_box")
    head_box = layout.get("target_head_box")
    if body_box:
        x, y, width, height = body_box
        design_draw.rectangle((x * 10, y * 10, (x + width) * 10 - 1, (y + height) * 10 - 1), outline=(55, 180, 85, 255), width=2)
    if head_box:
        x, y, width, height = head_box
        design_draw.rectangle((x * 10, y * 10, (x + width) * 10 - 1, (y + height) * 10 - 1), outline=(255, 145, 30, 255), width=3)
    face_box = layout.get("target_face_box")
    if face_box:
        x, y, width, height = face_box
        design_draw.rectangle((x * 10, y * 10, (x + width) * 10 - 1, (y + height) * 10 - 1), outline=(255, 40, 40, 255), width=3)
    for x, y, width, height in target_focus_boxes:
        design_draw.rectangle((x * 10, y * 10, (x + width) * 10 - 1, (y + height) * 10 - 1), outline=(0, 180, 255, 255), width=3)
    design_preview.save(output / "semantic-design.png")

    with (output / "grid.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["row/col", *range(1, GRID_SIZE + 1)])
        for row_number, row in enumerate(code_grid, 1):
            writer.writerow([row_number, *(code or "" for code in row)])

    count_rows = []
    with (output / "color-counts.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["code", "hex_screen_reference", "required", "reserve", "purchase_total"])
        for code in sorted(counts, key=natural_code_key):
            required = counts[code]
            reserve = math.ceil(required * reserve_ratio)
            purchase_total = required + reserve
            writer.writerow([code, palette_by_code[code]["hex"], required, reserve, purchase_total])
            count_rows.append(
                {
                    "code": code,
                    "hex_screen_reference": palette_by_code[code]["hex"],
                    "required": required,
                    "reserve": reserve,
                    "purchase_total": purchase_total,
                }
            )

    pattern_payload = {
        "schema_version": 2,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "grid": {"width": GRID_SIZE, "height": GRID_SIZE},
        "constraints": {"maximum_colors": args.max_colors, "reserve_ratio": reserve_ratio},
        "palette": {
            "name": "User-supplied MARD 221 screen reference",
            "source_file": palette_path.name,
            "color_count": len(palette),
            "warning": "HEX values are screen approximations; verify important colors against physical MARD beads and batch.",
        },
        "subject": {
            "mode": args.subject_mode,
            "cutout_method": cutout_method,
            "margin": args.margin,
            "source_crop": args.source_crop,
        },
        "orientation": {
            "input_direction": "source photograph",
            "construction_direction": "horizontal mirror of source photograph",
            "presentation_direction": "horizontal mirror of construction; matches source photograph",
            "construction_mirrored_from_input": True,
            "presentation_mirrored_from_construction": True,
            "presentation_matches_input_direction": True,
        },
        "design": {
            "mode": args.design_mode,
            "portrait_view": args.portrait_view,
            "head_scale": args.head_scale if args.design_mode == "portrait-q" else 1.0,
            "body_scale": args.body_scale if args.design_mode == "portrait-q" else 1.0,
            "body_height_scale": args.body_height_scale if args.design_mode == "portrait-q" else 1.0,
            "head_to_body_scale_ratio": layout.get("head_to_body_scale_ratio"),
            "head_to_body_height_ratio": layout.get("head_to_body_height_ratio"),
            "source_face_box": args.face_box,
            "source_head_box": args.head_box,
            "target_face_box": layout.get("target_face_box"),
            "target_head_box": layout.get("target_head_box"),
            "target_body_box": layout.get("target_body_box"),
            "source_focus_boxes": args.focus_box,
            "target_focus_boxes": target_focus_boxes,
            "focus_weight": args.focus_weight,
            "accent_color": "#%02X%02X%02X" % args.accent_color if args.accent_color else None,
            "feature_anchors": feature_anchors,
        },
        "colors": count_rows,
        "cells": code_grid,
    }
    (output / "pattern.json").write_text(json.dumps(pattern_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    non_empty = int(occupied.sum())
    face_box = layout.get("target_face_box")
    face_width = int(face_box[2]) if face_box else None
    face_region_mask = box_mask(face_box) & occupied
    face_region_colors = {
        code_grid[cell_y][cell_x]
        for cell_y, cell_x in zip(*np.where(face_region_mask))
        if code_grid[cell_y][cell_x] is not None
    }
    face_region_color_count = len(face_region_colors)
    fitted_rgb = np.asarray(fitted.convert("RGB"), dtype=np.uint8)
    face_skin_color_count = 0
    if face_box:
        core = feature_zone(face_box, 0.50, 0.58, 0.28, 0.34) & occupied
        core_y, core_x = np.where(core)
        if len(core_x):
            skin_sample = np.median(fitted_rgb[core_y, core_x].astype(np.float32), axis=0)
            skin_distance = np.linalg.norm(fitted_rgb.astype(np.float32) - skin_sample, axis=2)
            red, green, blue = (fitted_rgb[:, :, index].astype(np.int16) for index in range(3))
            skin_mask = face_region_mask & (skin_distance <= 88) & (red >= blue - 5) & (green >= blue - 18)
            facial_marks = np.zeros((GRID_SIZE, GRID_SIZE), dtype=bool)
            for center_x, center_y, radius_x, radius_y in (
                (0.31, 0.33, 0.16, 0.07),
                (0.69, 0.33, 0.16, 0.07),
                (0.30, 0.48, 0.23, 0.22),
                (0.70, 0.48, 0.23, 0.22),
                (0.52, 0.68, 0.10, 0.14),
                (0.50, 0.83, 0.25, 0.15),
                (0.21, 0.64, 0.11, 0.09),
                (0.79, 0.64, 0.11, 0.09),
            ):
                facial_marks |= feature_zone(face_box, center_x, center_y, radius_x, radius_y)
            skin_mask &= ~facial_marks
            skin_codes = {
                code_grid[cell_y][cell_x]
                for cell_y, cell_x in zip(*np.where(skin_mask))
                if code_grid[cell_y][cell_x] is not None
            }
            face_skin_color_count = len(skin_codes)
    anchored = {anchor["feature"] for anchor in feature_anchors}
    anchor_counts = Counter(anchor["feature"] for anchor in feature_anchors)
    anchor_codes: dict[str, set[str]] = {}
    for anchor in feature_anchors:
        anchor_codes.setdefault(anchor["feature"], set()).add(anchor["code"])
    head_region = box_mask(layout.get("target_head_box")) & occupied
    head_cell_count = int(head_region.sum())
    body_cell_count = int((occupied & ~head_region).sum())
    focus_cell_counts = [int((box_mask(box) & occupied).sum()) for box in target_focus_boxes]
    scale_ratio = float(layout.get("head_to_body_scale_ratio") or 1.0)
    height_ratio = float(layout.get("head_to_body_height_ratio") or scale_ratio)
    portrait_design_mode = args.design_mode in ("portrait-pose", "portrait-q", "portrait-cartoon")
    back_view_mode = portrait_design_mode and args.portrait_view == "back"
    portrait_face_mode = portrait_design_mode and not back_view_mode
    scripted_face_mode = args.design_mode in ("portrait-pose", "portrait-q") and not back_view_mode
    chibi_face_mode = args.design_mode == "portrait-q" and not back_view_mode
    art_directed_face_mode = args.design_mode == "portrait-cartoon" and not back_view_mode
    profile_face_mode = art_directed_face_mode and args.portrait_view in ("profile-left", "profile-right")
    pose_face_mode = args.design_mode == "portrait-pose" and not back_view_mode
    left_eye_cells = [
        (int(anchor["x"]), int(anchor["y"]))
        for anchor in feature_anchors
        if anchor["feature"] == "left_eye"
    ]
    right_eye_cells = [
        (int(anchor["x"]), int(anchor["y"]))
        for anchor in feature_anchors
        if anchor["feature"] == "right_eye"
    ]

    def normalized_cells(cells: list[tuple[int, int]]) -> set[tuple[int, int]]:
        if not cells:
            return set()
        minimum_x = min(cell_x for cell_x, _ in cells)
        minimum_y = min(cell_y for _, cell_y in cells)
        return {(cell_x - minimum_x, cell_y - minimum_y) for cell_x, cell_y in cells}

    target_face_box = layout.get("target_face_box")
    eye_pair_aligned = bool(left_eye_cells and right_eye_cells and target_face_box)
    if eye_pair_aligned:
        left_rows = {cell_y for _, cell_y in left_eye_cells}
        right_rows = {cell_y for _, cell_y in right_eye_cells}
        left_shape = normalized_cells(left_eye_cells)
        right_shape = normalized_cells(right_eye_cells)
        face_x, _, face_width, _ = target_face_box
        face_center = face_x + (face_width - 1) / 2.0 + 1.0
        eye_pair_center = (
            np.mean([cell_x for cell_x, _ in left_eye_cells])
            + np.mean([cell_x for cell_x, _ in right_eye_cells])
        ) / 2.0
        eye_pair_aligned = bool(
            len(left_eye_cells) == len(right_eye_cells)
            and left_rows == right_rows
            and left_shape == right_shape
            and abs(float(eye_pair_center) - float(face_center)) <= 1.0
        )

    def preserved_zone_stats(
        center_x: float,
        center_y: float,
        radius_x: float,
        radius_y: float,
    ) -> dict:
        if not target_face_box:
            return {"cells": 0, "colors": 0, "contrast": 0.0, "dark_y": None}
        zone = feature_zone(target_face_box, center_x, center_y, radius_x, radius_y) & occupied
        ys, xs = np.where(zone)
        codes = [code_grid[cell_y][cell_x] for cell_y, cell_x in zip(ys, xs)]
        codes = [code for code in codes if code is not None]
        if not codes:
            return {"cells": 0, "colors": 0, "contrast": 0.0, "dark_y": None}
        values = np.asarray(
            [
                0.2126 * palette_by_code[code]["rgb"][0]
                + 0.7152 * palette_by_code[code]["rgb"][1]
                + 0.0722 * palette_by_code[code]["rgb"][2]
                for code in codes
            ],
            dtype=np.float32,
        )
        cutoff = float(np.percentile(values, 40))
        dark_rows = ys[values <= cutoff]
        return {
            "cells": len(codes),
            "colors": len(set(codes)),
            "contrast": float(values.max() - values.min()),
            "dark_y": float(np.mean(dark_rows)) if len(dark_rows) else None,
        }

    left_preserved_eye = preserved_zone_stats(0.30, 0.48, 0.23, 0.22)
    right_preserved_eye = preserved_zone_stats(0.70, 0.48, 0.23, 0.22)
    preserved_eye_pair_readable = bool(
        left_preserved_eye["cells"] >= 4
        and right_preserved_eye["cells"] >= 4
        and left_preserved_eye["colors"] >= 2
        and right_preserved_eye["colors"] >= 2
        and left_preserved_eye["contrast"] >= 45
        and right_preserved_eye["contrast"] >= 45
        and left_preserved_eye["dark_y"] is not None
        and right_preserved_eye["dark_y"] is not None
        and abs(left_preserved_eye["dark_y"] - right_preserved_eye["dark_y"]) <= 2.0
    )
    # Validation arrays are in mirrored construction orientation. A source
    # profile-left therefore appears on the right side of the construction face.
    profile_eye_x = 0.56 if args.portrait_view == "profile-left" else 0.44
    visible_profile_eye = preserved_zone_stats(profile_eye_x, 0.48, 0.25, 0.23)
    preserved_profile_eye_readable = bool(
        visible_profile_eye["cells"] >= 4
        and visible_profile_eye["colors"] >= 2
        and visible_profile_eye["contrast"] >= 45
        and visible_profile_eye["dark_y"] is not None
    )
    art_directed_face_color_limit = (
        18 if args.max_colors <= 20 else (26 if args.max_colors <= 30 else 34)
    )
    art_directed_skin_color_limit = (
        6 if args.max_colors <= 20 else (8 if GRID_SIZE == 52 else 12)
    )
    required_eye_highlights = 1 if GRID_SIZE == 52 else 4
    left_highlight_codes = anchor_codes.get("left_eye_highlight", set())
    right_highlight_codes = anchor_codes.get("right_eye_highlight", set())
    visible_highlight_codes = anchor_codes.get("visible_eye_highlight", set())
    expected_highlight_layout = "shared-lower-left-single" if GRID_SIZE == 52 else "inner-left-2x2"
    highlight_feature_names = (
        {"visible_eye_highlight"}
        if profile_face_mode
        else {"left_eye_highlight", "right_eye_highlight"}
    )
    eye_highlight_anchors = [
        anchor
        for anchor in feature_anchors
        if anchor["feature"] in highlight_feature_names
    ]
    highlight_layout_is_reference_style = bool(eye_highlight_anchors) and all(
        anchor.get("layout") == expected_highlight_layout
        and isinstance(anchor.get("pupil_bbox"), list)
        and len(anchor["pupil_bbox"]) == 4
        and anchor["x"] >= anchor["pupil_bbox"][0]
        and anchor["x"] < anchor["pupil_bbox"][0] + anchor["pupil_bbox"][2]
        and anchor["y"] >= anchor["pupil_bbox"][1]
        and anchor["y"] < anchor["pupil_bbox"][1] + anchor["pupil_bbox"][3]
        for anchor in eye_highlight_anchors
    )
    left_highlight_cells = [
        (int(anchor["x"]), int(anchor["y"]))
        for anchor in feature_anchors
        if anchor["feature"] == "left_eye_highlight"
    ]
    right_highlight_cells = [
        (int(anchor["x"]), int(anchor["y"]))
        for anchor in feature_anchors
        if anchor["feature"] == "right_eye_highlight"
    ]
    highlight_pair_aligned = bool(left_highlight_cells and right_highlight_cells) and (
        min(cell_y for _, cell_y in left_highlight_cells)
        == min(cell_y for _, cell_y in right_highlight_cells)
        and normalized_cells(left_highlight_cells) == normalized_cells(right_highlight_cells)
    )
    construction_highlight_is_mirrored_lower_right_at_52 = GRID_SIZE != 52 or all(
        anchor["x"] >= anchor["pupil_bbox"][0] + anchor["pupil_bbox"][2] - 2
        and anchor["y"] >= anchor["pupil_bbox"][1]
        for anchor in eye_highlight_anchors
    )
    validations = {
        "grid_matches_requested_size": len(code_grid) == GRID_SIZE and all(len(row) == GRID_SIZE for row in code_grid),
        "color_count_within_supported_limit_40": 1 <= len(counts) <= MAX_SKILL_COLORS,
        "color_count_at_most_requested": len(counts) <= args.max_colors,
        "exact_color_count_when_requested": not args.exact_colors or len(counts) == args.max_colors,
        "required_white_beads_are_opaque_cells": not args.require_white_beads
        or opaque_white_cell_count > 0,
        "all_codes_in_palette": all(code in palette_by_code for code in counts),
        "counts_equal_non_empty_cells": sum(counts.values()) == non_empty,
        "non_empty_cells_fit_board": non_empty <= GRID_SIZE * GRID_SIZE,
        "portrait_face_wide_enough": not portrait_face_mode
        or bool(
            face_width
            and face_width
            >= (
                (18 if GRID_SIZE == 78 else 12)
                if profile_face_mode
                else (10 if pose_face_mode else (24 if GRID_SIZE == 78 else 16))
            )
        ),
        "portrait_has_two_eye_anchors": not scripted_face_mode or {"left_eye", "right_eye"}.issubset(anchored),
        "portrait_eye_clusters_are_readable": not scripted_face_mode
        or (
            anchor_counts["left_eye"] >= (2 if pose_face_mode else 12)
            and anchor_counts["right_eye"] >= (2 if pose_face_mode else 12)
        ),
        "portrait_eyes_are_pair_aligned": not scripted_face_mode or eye_pair_aligned,
        "portrait_cartoon_preserves_readable_source_eyes": not art_directed_face_mode
        or (preserved_profile_eye_readable if profile_face_mode else preserved_eye_pair_readable),
        "portrait_cartoon_has_balanced_white_eye_highlights": not art_directed_face_mode
        or (
            (
                anchor_counts["visible_eye_highlight"] == required_eye_highlights
                and visible_highlight_codes.issubset(white_codes)
                and highlight_layout_is_reference_style
                and construction_highlight_is_mirrored_lower_right_at_52
            )
            if profile_face_mode
            else (
                anchor_counts["left_eye_highlight"] == required_eye_highlights
                and anchor_counts["right_eye_highlight"] == required_eye_highlights
                and anchor_counts["left_eye_highlight"] == anchor_counts["right_eye_highlight"]
                and left_highlight_codes.issubset(white_codes)
                and right_highlight_codes.issubset(white_codes)
                and highlight_layout_is_reference_style
                and highlight_pair_aligned
                and construction_highlight_is_mirrored_lower_right_at_52
            )
        ),
        "portrait_eyes_have_dark_pupils_and_light_sclera": not chibi_face_mode
        or (len(anchor_codes.get("left_eye", set())) >= 3 and len(anchor_codes.get("right_eye", set())) >= 3),
        "portrait_has_two_brows": not chibi_face_mode
        or (anchor_counts["left_brow"] >= 2 and anchor_counts["right_brow"] >= 2),
        "portrait_has_nose_anchor": not chibi_face_mode or "nose" in anchored,
        "portrait_mouth_cluster_is_readable": not scripted_face_mode
        or anchor_counts["mouth"] >= (1 if pose_face_mode else 2),
        "portrait_nose_and_mouth_are_color_separated": not chibi_face_mode
        or anchor_codes.get("nose", set()).isdisjoint(anchor_codes.get("mouth", set())),
        "portrait_cheeks_are_clean": not chibi_face_mode
        or ("left_cheek" not in anchored and "right_cheek" not in anchored),
        "portrait_pose_has_balanced_cheeks": not pose_face_mode
        or (anchor_counts["left_cheek"] >= 1 and anchor_counts["right_cheek"] >= 1),
        "portrait_skin_uses_one_flat_color": not scripted_face_mode or face_skin_color_count <= 1,
        "portrait_face_uses_at_most_nine_colors": not scripted_face_mode or face_region_color_count <= 9,
        "portrait_cartoon_face_uses_controlled_colors": not art_directed_face_mode
        or (
            face_skin_color_count <= art_directed_skin_color_limit
            and face_region_color_count <= art_directed_face_color_limit
        ),
        "portrait_default_uses_at_most_sixteen_colors": not portrait_design_mode
        or args.exact_colors
        or args.max_colors > DEFAULT_SKILL_COLORS
        or len(counts) <= 16,
        "portrait_extended_palette_respects_requested_limit": not portrait_design_mode
        or len(counts) <= args.max_colors,
        "portrait_pose_preserves_isotropic_body": not pose_face_mode
        or isinstance(layout.get("scale"), (int, float)),
        "portrait_pose_retains_subject_mass": not pose_face_mode or non_empty >= 400,
        "portrait_head_is_emphasized": args.design_mode != "portrait-q"
        or back_view_mode
        or (scale_ratio >= 1.55 and height_ratio >= 1.90),
        "portrait_head_owns_information_budget": args.design_mode != "portrait-q"
        or back_view_mode
        or round(non_empty * 0.45) <= head_cell_count <= round(non_empty * 0.60),
        "portrait_back_has_head_anchor": not back_view_mode
        or (
            head_cell_count >= max(80, round(non_empty * 0.12))
            and body_cell_count >= max(180, round(non_empty * 0.40))
        ),
        "portrait_cartoon_head_body_balance": args.design_mode != "portrait-cartoon"
        or (
            round(non_empty * (0.18 if back_view_mode else (0.30 if profile_face_mode else 0.40)))
            <= head_cell_count
            <= round(non_empty * 0.60)
            and body_cell_count >= max(180, round(non_empty * 0.40))
        ),
        "portrait_body_is_short_and_blocky": args.design_mode != "portrait-q"
        or args.body_height_scale <= 0.84,
        "portrait_body_features_retained": args.design_mode not in ("portrait-q", "portrait-cartoon")
        or body_cell_count
        >= (
            max(180, round(non_empty * 0.40))
            if args.design_mode == "portrait-cartoon"
            else max(180, round(non_empty * 0.40))
        ),
        "signature_focus_regions_retained": not target_focus_boxes
        or all(count >= 12 for count in focus_cell_counts),
        "construction_is_declared_mirror_of_input": True,
        "presentation_is_declared_mirror_of_construction": True,
        "presentation_declared_to_match_input_direction": True,
    }
    summary = {
        "ok": all(validations.values()),
        "validations": validations,
        "grid": f"{GRID_SIZE}x{GRID_SIZE}",
        "used_color_count": len(counts),
        "used_bead_count": non_empty,
        "opaque_white_cell_count": opaque_white_cell_count,
        "opaque_white_codes": sorted(white_codes, key=natural_code_key),
        "empty_cell_count": GRID_SIZE * GRID_SIZE - non_empty,
        "mean_delta_e00": round(float(np.mean(quant_errors)), 3) if quant_errors else None,
        "max_delta_e00": round(float(np.max(quant_errors)), 3) if quant_errors else None,
        "cutout_method": cutout_method,
        "design_mode": args.design_mode,
        "portrait_view": args.portrait_view,
        "orientation": pattern_payload["orientation"],
        "target_face_width_cells": face_width,
        "face_region_color_count": face_region_color_count,
        "face_skin_color_count": face_skin_color_count,
        "face_region_color_limit": art_directed_face_color_limit if art_directed_face_mode else 9,
        "face_skin_color_limit": art_directed_skin_color_limit if art_directed_face_mode else 1,
        "head_scale": args.head_scale if args.design_mode == "portrait-q" else 1.0,
        "body_scale": args.body_scale if args.design_mode == "portrait-q" else 1.0,
        "body_height_scale": args.body_height_scale if args.design_mode == "portrait-q" else 1.0,
        "head_to_body_scale_ratio": round(scale_ratio, 3),
        "head_to_body_height_ratio": round(height_ratio, 3),
        "head_cell_count": head_cell_count,
        "body_non_head_cell_count": body_cell_count,
        "focus_cell_counts": focus_cell_counts,
        "feature_anchors": feature_anchors,
        "palette_warning": pattern_payload["palette"]["warning"],
    }
    (output / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    if not summary["ok"]:
        raise RuntimeError(f"Output validation failed: {summary}")
    return summary


def main() -> int:
    global GRID_SIZE
    args = parse_args()
    palette = load_palette(args.palette)
    GRID_SIZE = args.grid_size
    if not args.input.is_file():
        raise FileNotFoundError(f"Input image not found: {args.input}")
    image = ImageOps.exif_transpose(Image.open(args.input)).convert("RGBA")
    if args.subject_mode == "cutout":
        image, cutout_method = isolate_subject(image, args.mask)
    else:
        cutout_method = "kept-full-frame"
        if args.mask:
            raise ValueError("--mask is only valid with --subject-mode cutout")
    image = smooth_rgba(image, args.smooth)
    if args.source_crop:
        crop_x, crop_y, crop_width, crop_height = clip_box(args.source_crop, image.size)
        image = image.crop((crop_x, crop_y, crop_x + crop_width, crop_y + crop_height))
        if args.face_box:
            face_x, face_y, face_width, face_height = args.face_box
            args.face_box = clip_box(
                (face_x - crop_x, face_y - crop_y, face_width, face_height),
                image.size,
            )
        if args.head_box:
            head_x, head_y, head_width, head_height = args.head_box
            args.head_box = clip_box(
                (head_x - crop_x, head_y - crop_y, head_width, head_height),
                image.size,
            )
        adjusted_focus = []
        for focus_x, focus_y, focus_width, focus_height in args.focus_box:
            adjusted_focus.append(
                clip_box(
                    (focus_x - crop_x, focus_y - crop_y, focus_width, focus_height),
                    image.size,
                )
            )
        args.focus_box = adjusted_focus
    face_detection = None
    head_detection = None
    if args.design_mode in ("semantic", "portrait-pose", "portrait-q", "portrait-cartoon") and args.subject_mode == "cutout":
        if args.portrait_view == "back" and args.design_mode in ("portrait-pose", "portrait-q", "portrait-cartoon"):
            args.face_box = None
            face_detection = "not-applicable-back-view"
            if args.head_box is None:
                args.head_box, head_detection = detect_back_head_box(image)
            else:
                args.head_box = clip_box(args.head_box, image.size)
                head_detection = "user-provided"
        elif args.face_box is None:
            args.face_box, face_detection = detect_face_box(image)
        else:
            args.face_box = clip_box(args.face_box, image.size)
            face_detection = "user-provided"
    if args.design_mode == "portrait-q":
        if args.face_box is None and args.portrait_view != "back":
            raise ValueError("portrait-q requires a detectable face or --face-box")
        if args.portrait_view == "back":
            fitted, layout = fit_to_grid(image, args.subject_mode, args.margin, None)
        else:
            fitted, layout = fit_portrait_q(
                image,
                args.margin,
                args.face_box,
                args.head_scale,
                args.body_scale,
                args.body_height_scale,
            )
    else:
        fitted, layout = fit_to_grid(image, args.subject_mode, args.margin, args.face_box)
        if args.design_mode == "portrait-cartoon" and layout.get("target_face_box") and args.portrait_view != "back":
            face_x, face_y, face_width, face_height = layout["target_face_box"]
            head_left = max(0, round(face_x - 0.34 * face_width))
            head_top = max(0, round(face_y - 0.48 * face_height))
            head_right = min(GRID_SIZE, round(face_x + 1.34 * face_width))
            head_bottom = min(GRID_SIZE, round(face_y + 1.18 * face_height))
            layout["target_head_box"] = (
                head_left,
                head_top,
                max(1, head_right - head_left),
                max(1, head_bottom - head_top),
            )
    if args.head_box:
        layout["target_head_box"] = map_box_to_grid(
            args.head_box,
            layout["source_crop"],
            layout.get("scale_xy", layout["scale"]),
            layout["offset"],
        )
    layout["face_detection"] = face_detection
    layout["head_detection"] = head_detection
    rgba = np.asarray(fitted, dtype=np.uint8)
    occupied = rgba[:, :, 3] >= args.alpha_threshold
    if not np.any(occupied):
        raise ValueError("No occupied cells remain after fitting and alpha thresholding")
    rgb_grid = rgba[:, :, :3]
    foreground_rgb = rgb_grid[occupied]
    semantic_weights, protected, feature_zones, target_focus_boxes = build_semantic_maps(
        rgb_grid,
        occupied,
        layout,
        args.focus_box,
        args.accent_color,
        args.accent_weight,
        args.focus_weight,
        args.design_mode,
        args.portrait_view,
    )
    pixel_labs = rgb_to_lab(foreground_rgb)
    palette_labs = np.asarray([color["lab"] for color in palette])
    distances = distance_matrix(pixel_labs, palette_labs)
    portrait_mode = args.design_mode in ("portrait-pose", "portrait-q", "portrait-cartoon")
    effective_max_colors = (
        min(args.max_colors, 16)
        if portrait_mode and args.max_colors <= DEFAULT_SKILL_COLORS and not args.exact_colors
        else args.max_colors
    )
    selected = select_palette(
        distances,
        effective_max_colors,
        semantic_weights[occupied],
        min_average_gain=(
            -1.0
            if args.exact_colors
            else (0.0001 if args.max_colors > DEFAULT_SKILL_COLORS else 0.05)
        ),
    )
    if args.design_mode in ("portrait-pose", "portrait-q"):
        portrait_targets = (
            [(253, 149, 123)]
            if args.design_mode == "portrait-pose"
            else [(248, 240, 220), (179, 130, 129)]
        )
        selected = ensure_palette_targets(
            selected,
            palette,
            portrait_targets,
            effective_max_colors,
        )
    if args.require_white_beads or args.design_mode == "portrait-cartoon":
        selected = ensure_palette_targets(
            selected,
            palette,
            [(255, 255, 255)],
            effective_max_colors,
        )
    assigned = np.argmin(distances[:, selected], axis=1).astype(np.int16)
    labels = np.full((GRID_SIZE, GRID_SIZE), -1, dtype=np.int16)
    row_index = np.full((GRID_SIZE, GRID_SIZE), -1, dtype=np.int32)
    labels[occupied] = assigned
    row_index[occupied] = np.arange(len(assigned), dtype=np.int32)
    labels = merge_small_islands(
        labels,
        occupied,
        row_index,
        distances,
        selected,
        rgb_grid,
        args.min_island,
        protected,
    )
    if args.design_mode in ("portrait-pose", "portrait-q"):
        labels = flatten_cartoon_face_planes(
            labels,
            occupied,
            rgb_grid,
            selected,
            palette,
            layout.get("target_face_box"),
        )
        labels, feature_anchors = reinforce_face_features(
            labels,
            occupied,
            rgb_grid,
            selected,
            palette,
            feature_zones,
            layout.get("target_face_box"),
            args.design_mode,
        )
    elif args.design_mode == "portrait-cartoon":
        # The art-direction master already contains the approved anime-Q face.
        # Preserve those pixels through palette mapping. Only add tiny white
        # catchlights inside the existing pupil clusters; never stamp a new eye.
        labels, feature_anchors = preserve_cartoon_eye_catchlights(
            labels,
            occupied,
            rgb_grid,
            selected,
            palette,
            feature_zones,
            layout.get("target_face_box"),
            args.portrait_view,
        )
    else:
        feature_anchors = []

    code_grid: list[list[str | None]] = []
    for y in range(GRID_SIZE):
        row: list[str | None] = []
        for x in range(GRID_SIZE):
            if not occupied[y, x]:
                row.append(None)
            else:
                row.append(palette[selected[int(labels[y, x])]]["code"])
        code_grid.append(row)

    # Construction sheets are intentionally mirrored. Ironing flips the fused
    # piece once, so the photographed finished piece returns to the source
    # photograph's direction. Every construction-space array and coordinate is
    # mirrored together; this keeps facial anchors, white highlights, focus
    # boxes, validation masks, and CSV coordinates perfectly synchronized.
    code_grid = [list(reversed(row)) for row in code_grid]
    fitted = ImageOps.mirror(fitted)
    labels = np.fliplr(labels).copy()
    occupied = np.fliplr(occupied).copy()
    row_index = np.fliplr(row_index).copy()
    semantic_weights = np.fliplr(semantic_weights).copy()
    layout = mirror_layout_x(layout)
    feature_anchors = mirror_feature_anchors_x(feature_anchors)
    target_focus_boxes = [mirror_box_x(box) for box in target_focus_boxes]

    summary = write_outputs(
        args.output,
        fitted,
        code_grid,
        palette,
        args.palette,
        labels,
        occupied,
        row_index,
        distances,
        selected,
        args.reserve_ratio,
        args.title,
        cutout_method,
        args,
        semantic_weights,
        layout,
        feature_anchors,
        target_focus_boxes,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)
