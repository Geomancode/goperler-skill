#!/usr/bin/env python3
"""Minimal end-to-end smoke test for the deterministic pattern generator."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="bead-skill-smoke-") as temp_name:
        temp = Path(temp_name)
        source = temp / "source.png"
        outputs: dict[int, Path] = {}

        image = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        draw.ellipse((20, 12, 108, 100), fill=(232, 166, 65, 255), outline=(65, 37, 25, 255), width=5)
        draw.ellipse((46, 42, 56, 54), fill=(20, 18, 16, 255))
        draw.ellipse((72, 42, 82, 54), fill=(20, 18, 16, 255))
        draw.rectangle((48, 78, 80, 85), fill=(145, 43, 48, 255))
        image.save(source)

        for grid_size in (52, 78):
            output = temp / f"output-{grid_size}"
            outputs[grid_size] = output
            command = [
                sys.executable,
                str(ROOT / "scripts" / "make_bead_pattern.py"),
                str(source),
                str(output),
                "--grid-size",
                str(grid_size),
                "--subject-mode",
                "cutout",
                "--design-mode",
                "semantic",
                "--max-colors",
                "8",
            ]
            subprocess.run(command, check=True, capture_output=True, text=True)

            summary = json.loads((output / "summary.json").read_text(encoding="utf-8"))
            assert summary["ok"] is True
            assert summary["grid"] == f"{grid_size}x{grid_size}"
            assert 1 <= summary["used_color_count"] <= 8
            assert summary["used_bead_count"] > 0
            assert (output / "grid.png").exists()
            assert (output / "grid.csv").exists()
            assert (output / "color-counts.csv").exists()
            with Image.open(output / "effect-preview.png") as effect:
                assert effect.size == (1200, 1200)

        comparison = temp / "size-comparison.png"
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "make_size_comparison.py"),
                str(outputs[52]),
                str(outputs[78]),
                str(comparison),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        with Image.open(comparison) as comparison_image:
            assert comparison_image.size == (2330, 1255)
    print("Smoke test passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
