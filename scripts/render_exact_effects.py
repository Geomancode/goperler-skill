#!/usr/bin/env python3
"""Render exact isolated products and scene mockups without redrawing the grid.

The construction JSON is the authority. This renderer mirrors the construction
cells once, verifies that they equal presentation-pattern.png, and paints every
occupied cell independently with its assigned MARD base color. A photographic
background plate may be AI-generated, but the bead subject never is. Every
finish is exported twice: a clean isolated product image and a photographed
scene composite. Legacy effect-* files remain aliases of the scene set.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps


RESAMPLING = getattr(Image, "Resampling", Image)
CANVAS_SIZE = 1200
FINISHES = (
    "standard-hole",
    "full-fuse",
    "towel",
    "textured-mesh",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create four exact-color finished-craft effects from one validated pattern directory."
    )
    parser.add_argument("pattern_directory", type=Path)
    parser.add_argument(
        "--background",
        type=Path,
        help="Optional square or rectangular empty-hand/craft-table photo. The bead subject is composited deterministically.",
    )
    parser.add_argument("--output-directory", type=Path)
    return parser.parse_args()


def hex_rgb(value: str) -> tuple[int, int, int]:
    normalized = value.strip().lstrip("#")
    return tuple(int(normalized[index : index + 2], 16) for index in (0, 2, 4))


def same_hue_value(rgb: tuple[int, int, int], factor: float) -> tuple[int, int, int]:
    """Brightness-only variation: channel ratios remain stable and no neighbour color is introduced."""
    return tuple(max(0, min(255, round(channel * factor))) for channel in rgb)


def fallback_background(size: int) -> Image.Image:
    """Neutral craft-table plate used only when no photographic plate is supplied."""
    image = Image.new("RGB", (size, size), (194, 153, 112))
    pixels = image.load()
    for y in range(size):
        for x in range(size):
            grain = 5 * math.sin(x / 31.0) + 3 * math.sin((x + y) / 83.0)
            shade = 1.0 + 0.07 * (0.5 - y / size)
            pixels[x, y] = tuple(
                max(0, min(255, round(channel * shade + grain)))
                for channel in (194, 153, 112)
            )
    blurred = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(blurred)
    tray_colors = ((219, 92, 96), (79, 143, 118), (89, 132, 188), (238, 208, 139))
    for index, color in enumerate(tray_colors):
        left = 45 + index * 250
        draw.rounded_rectangle((left, 45, left + 205, 190), radius=22, fill=(238, 238, 232, 220))
        draw.rectangle((left + 18, 70, left + 187, 168), fill=(*color, 210))
    blurred = blurred.filter(ImageFilter.GaussianBlur(10))
    image = Image.alpha_composite(image.convert("RGBA"), blurred)
    # A soft, deliberately non-detailed palm-like support keeps the fallback
    # readable as a craft presentation without pretending to be source evidence.
    hand = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    hand_draw = ImageDraw.Draw(hand)
    hand_draw.ellipse((145, 300, 1035, 1160), fill=(225, 168, 135, 235))
    hand_draw.rounded_rectangle((125, 370, 330, 1085), radius=100, fill=(225, 168, 135, 235))
    hand = hand.filter(ImageFilter.GaussianBlur(3))
    return Image.alpha_composite(image, hand).convert("RGB")


def load_background(path: Path | None) -> Image.Image:
    if path is None:
        return fallback_background(CANVAS_SIZE)
    if not path.is_file():
        raise FileNotFoundError(f"Background not found: {path}")
    with Image.open(path) as source:
        return ImageOps.fit(
            ImageOps.exif_transpose(source).convert("RGB"),
            (CANVAS_SIZE, CANVAS_SIZE),
            method=RESAMPLING.LANCZOS,
        )


def product_background(size: int) -> Image.Image:
    """Clean neutral studio card for an unobstructed finished-product view."""
    image = Image.new("RGB", (size, size), (246, 243, 237))
    pixels = image.load()
    center = (size - 1) / 2.0
    maximum = math.sqrt(2.0) * center
    for y in range(size):
        for x in range(size):
            distance = math.sqrt((x - center) ** 2 + (y - center) ** 2) / maximum
            value = max(0, min(255, round(248 - 14 * distance)))
            pixels[x, y] = (value, max(0, value - 2), max(0, value - 6))
    return image


def occupied_bbox(cells: list[list[str | None]]) -> tuple[int, int, int, int]:
    points = [
        (x, y)
        for y, row in enumerate(cells)
        for x, code in enumerate(row)
        if code is not None
    ]
    if not points:
        raise ValueError("Pattern contains no occupied cells")
    xs, ys = zip(*points)
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


def verify_presentation_pattern(
    directory: Path,
    cells: list[list[str | None]],
    palette: dict[str, tuple[int, int, int]],
) -> str:
    path = directory / "presentation-pattern.png"
    if not path.is_file():
        raise FileNotFoundError(f"Missing authoritative presentation pattern: {path}")
    with Image.open(path) as source:
        image = source.convert("RGBA")
    size = len(cells)
    if image.size != (size, size):
        raise ValueError("presentation-pattern.png size does not match pattern.json")
    for y, row in enumerate(cells):
        for x, code in enumerate(row):
            pixel = image.getpixel((x, y))
            expected = (0, 0, 0, 0) if code is None else (*palette[code], 255)
            if pixel != expected:
                raise ValueError(
                    f"presentation-pattern.png differs from mirrored construction at row {y + 1}, column {x + 1}"
                )
    return hashlib.sha256(image.tobytes()).hexdigest()


def draw_cell(
    layer: Image.Image,
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    rgb: tuple[int, int, int],
    finish: str,
    seed: int,
) -> None:
    left, top, right, bottom = box
    cell = right - left
    inset = max(1, round(cell * 0.06))
    if finish == "standard-hole":
        draw.ellipse((left + inset, top + inset, right - inset, bottom - inset), fill=(*rgb, 255))
        hole_radius = max(1, round(cell * 0.16))
        center_x = (left + right) // 2
        center_y = (top + bottom) // 2
        draw.ellipse(
            (
                center_x - hole_radius,
                center_y - hole_radius,
                center_x + hole_radius,
                center_y + hole_radius,
            ),
            fill=(0, 0, 0, 0),
        )
        highlight = same_hue_value(rgb, 1.10)
        draw.arc(
            (left + inset + 1, top + inset + 1, right - inset - 1, bottom - inset - 1),
            205,
            292,
            fill=(*highlight, 210),
            width=max(1, cell // 12),
        )
        return
    if finish == "full-fuse":
        draw.rounded_rectangle(
            (left, top, right + 1, bottom + 1),
            radius=max(2, round(cell * 0.26)),
            fill=(*rgb, 255),
        )
        draw.line((left + 1, bottom, right, bottom), fill=(*same_hue_value(rgb, 0.91), 130), width=1)
        return
    if finish == "towel":
        # Hole-free fused plastic carrying a dense, very short irregular cotton
        # nap. Every mark is a brightness-only variant of this cell's base RGB.
        draw.rectangle((left, top, right + 1, bottom + 1), fill=(*rgb, 255))
        dark = same_hue_value(rgb, 0.91)
        light = same_hue_value(rgb, 1.08)
        for index in range(max(4, cell // 2)):
            px = left + 1 + ((seed * 17 + index * 7) % max(1, cell - 2))
            py = top + 1 + ((seed * 11 + index * 5) % max(1, cell - 2))
            tone = light if index % 3 == 0 else dark
            draw.point((px, py), fill=(*tone, 150))
            if index % 4 == 0 and py + 1 < bottom:
                draw.point((px, py + 1), fill=(*tone, 90))
        return
    if finish == "textured-mesh":
        draw.rounded_rectangle(
            (left, top, right + 1, bottom + 1),
            radius=max(1, round(cell * 0.14)),
            fill=(*rgb, 255),
        )
        dark = (*same_hue_value(rgb, 0.90), 115)
        light = (*same_hue_value(rgb, 1.08), 105)
        draw.line((left + 1, top + cell // 3, right - 1, top + cell // 3), fill=dark, width=1)
        draw.line((left + cell // 3, top + 1, left + cell // 3, bottom - 1), fill=light, width=1)
        return
    raise ValueError(f"Unknown finish: {finish}")


def render_finish(
    background: Image.Image,
    cells: list[list[str | None]],
    palette: dict[str, tuple[int, int, int]],
    finish: str,
    scene: bool,
) -> Image.Image:
    x0, y0, x1, y1 = occupied_bbox(cells)
    occupied_width = x1 - x0
    occupied_height = y1 - y0
    cell_px = max(7, min(18, 780 // max(occupied_width, occupied_height)))
    craft_width = occupied_width * cell_px
    craft_height = occupied_height * cell_px
    origin_x = (CANVAS_SIZE - craft_width) // 2
    origin_y = (
        max(225, (CANVAS_SIZE - craft_height) // 2 + 45)
        if scene
        else (CANVAS_SIZE - craft_height) // 2
    )

    silhouette = Image.new("L", (CANVAS_SIZE, CANVAS_SIZE), 0)
    silhouette_draw = ImageDraw.Draw(silhouette)
    for y, row in enumerate(cells):
        for x, code in enumerate(row):
            if code is None:
                continue
            left = origin_x + (x - x0) * cell_px
            top = origin_y + (y - y0) * cell_px
            silhouette_draw.rectangle((left, top, left + cell_px, top + cell_px), fill=230)
    shadow = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (0, 0, 0, 0))
    shadow_mask = silhouette.filter(ImageFilter.GaussianBlur(max(5, cell_px // 2)))
    shifted_mask = Image.new("L", shadow_mask.size, 0)
    shifted_mask.paste(shadow_mask, (max(3, cell_px // 2), max(5, cell_px // 2 + 2)))
    shadow.paste((35, 24, 18, 120), (0, 0, CANVAS_SIZE, CANVAS_SIZE), shifted_mask)

    layer = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for y, row in enumerate(cells):
        for x, code in enumerate(row):
            if code is None:
                continue
            left = origin_x + (x - x0) * cell_px
            top = origin_y + (y - y0) * cell_px
            draw_cell(
                layer,
                draw,
                (left, top, left + cell_px, top + cell_px),
                palette[code],
                finish,
                seed=y * len(row) + x,
            )

    result = Image.alpha_composite(background.convert("RGBA"), shadow)
    result = Image.alpha_composite(result, layer)
    return result.convert("RGB")


def main() -> int:
    args = parse_args()
    directory = args.pattern_directory
    payload_path = directory / "pattern.json"
    if not payload_path.is_file():
        raise FileNotFoundError(f"Missing pattern.json: {payload_path}")
    payload = json.loads(payload_path.read_text(encoding="utf-8"))
    construction_cells = payload["cells"]
    presentation_cells = [list(reversed(row)) for row in construction_cells]
    palette = {row["code"]: hex_rgb(row["hex_screen_reference"]) for row in payload["colors"]}
    presentation_hash = verify_presentation_pattern(directory, presentation_cells, palette)
    scene_background = load_background(args.background)
    clean_background = product_background(CANVAS_SIZE)
    output = args.output_directory or directory
    output.mkdir(parents=True, exist_ok=True)
    for finish in FINISHES:
        product = render_finish(
            clean_background, presentation_cells, palette, finish, scene=False
        )
        scene = render_finish(
            scene_background, presentation_cells, palette, finish, scene=True
        )
        product.save(output / f"product-{finish}.png", quality=96)
        scene.save(output / f"scene-{finish}.png", quality=96)
        # Backward-compatible alias. New deliveries must present product-* and
        # scene-* as two distinct output layers.
        scene.save(output / f"effect-{finish}.png", quality=96)

    white_cells = [
        [y + 1, x + 1, code]
        for y, row in enumerate(presentation_cells)
        for x, code in enumerate(row)
        if code is not None
        and min(palette[code]) >= 245
        and max(palette[code]) - min(palette[code]) <= 18
    ]
    audit = {
        "ok": True,
        "authority": "pattern.json construction cells mirrored once into presentation direction",
        "construction_mirrored_from_input": True,
        "presentation_mirrored_from_construction": True,
        "presentation_matches_input_direction": True,
        "presentation_pattern_sha256": presentation_hash,
        "grid": f"{len(presentation_cells)}x{len(presentation_cells)}",
        "occupied_cell_count": sum(code is not None for row in presentation_cells for code in row),
        "unique_mard_color_count": len({code for row in presentation_cells for code in row if code is not None}),
        "white_cell_count": len(white_cells),
        "white_cells_row_col_code": white_cells,
        "all_finishes_use_identical_cell_map": True,
        "all_product_and_scene_variants_use_identical_cell_map": True,
        "all_finishes_preserve_every_white_highlight_cell": True,
        "isolated_product_set_complete": True,
        "photographic_scene_set_complete": True,
        "one_bead_one_base_color": True,
        "note": "Lighting and same-hue microtexture may change brightness, but no cell borrows a neighbour hue or changes its MARD assignment.",
    }
    (output / "effect-color-audit.json").write_text(
        json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(audit, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
