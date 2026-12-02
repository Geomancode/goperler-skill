#!/usr/bin/env python3
"""Minimal end-to-end smoke test for the deterministic pattern generator."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw
from palette_fixture import write_test_palette


ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="bead-skill-smoke-") as temp_name:
        temp = Path(temp_name)
        palette = write_test_palette(temp / "synthetic-test-palette.csv")
        source = temp / "source.png"
        outputs: dict[int, Path] = {}

        image = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        draw.ellipse((20, 12, 108, 100), fill=(232, 166, 65, 255), outline=(65, 37, 25, 255), width=5)
        draw.ellipse((46, 42, 56, 54), fill=(20, 18, 16, 255))
        draw.ellipse((72, 42, 82, 54), fill=(20, 18, 16, 255))
        draw.rectangle((48, 44, 52, 48), fill=(255, 255, 255, 255))
        draw.rectangle((74, 44, 78, 48), fill=(255, 255, 255, 255))
        draw.rectangle((48, 78, 80, 85), fill=(145, 43, 48, 255))
        draw.rectangle((18, 64, 31, 75), fill=(45, 110, 205, 255))
        image.save(source)

        for grid_size in (52, 78):
            output = temp / f"output-{grid_size}"
            outputs[grid_size] = output
            command = [
                sys.executable,
                str(ROOT / "scripts" / "make_bead_pattern.py"),
                str(source),
                str(output),
                "--palette", str(palette),
                "--grid-size",
                str(grid_size),
                "--subject-mode",
                "cutout",
                "--design-mode",
                "semantic",
                "--max-colors",
                "8",
                "--require-white-beads",
            ]
            subprocess.run(command, check=True)

            summary = json.loads((output / "summary.json").read_text(encoding="utf-8"))
            assert summary["ok"] is True
            pattern = json.loads((output / "pattern.json").read_text(encoding="utf-8"))
            assert pattern["palette"]["color_count"] == 221
            allowed = {
                f"{series}{number}"
                for series, limit in {"A": 26, "B": 32, "C": 29, "D": 26, "E": 24, "F": 25, "G": 21, "H": 23, "M": 15}.items()
                for number in range(1, limit + 1)
            }
            assert {cell for row in pattern["cells"] for cell in row if cell} <= allowed
            assert summary["grid"] == f"{grid_size}x{grid_size}"
            assert 1 <= summary["used_color_count"] <= 8
            assert summary["used_bead_count"] > 0
            assert summary["orientation"]["construction_mirrored_from_input"] is True
            assert summary["orientation"]["presentation_mirrored_from_construction"] is True
            assert summary["orientation"]["presentation_matches_input_direction"] is True
            assert (output / "grid.png").exists()
            assert (output / "grid.csv").exists()
            assert (output / "color-counts.csv").exists()
            with Image.open(output / "pattern.png") as construction_pattern, Image.open(
                output / "presentation-pattern.png"
            ) as presentation_pattern:
                expected = construction_pattern.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                assert list(presentation_pattern.getdata()) == list(expected.getdata())
            subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "render_exact_effects.py"),
                    str(output),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            audit = json.loads((output / "effect-color-audit.json").read_text(encoding="utf-8"))
            assert audit["ok"] is True
            assert audit["presentation_matches_input_direction"] is True
            assert audit["all_finishes_preserve_every_white_highlight_cell"] is True
            assert audit["all_product_and_scene_variants_use_identical_cell_map"] is True
            assert audit["isolated_product_set_complete"] is True
            assert audit["photographic_scene_set_complete"] is True
            assert audit["white_cell_count"] > 0
            for prefix in ("product", "scene", "effect"):
                for finish in ("standard-hole", "full-fuse", "towel", "textured-mesh"):
                    with Image.open(output / f"{prefix}-{finish}.png") as effect:
                        assert effect.size == (1200, 1200)

            for kind in ("product", "scene"):
                finish_sheet = output / f"{kind}-preview.png"
                subprocess.run(
                    [
                        sys.executable,
                        str(ROOT / "scripts" / "make_finish_contact_sheet.py"),
                        str(output),
                        str(finish_sheet),
                        "--kind",
                        kind,
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                with Image.open(finish_sheet) as finish_sheet_image:
                    assert finish_sheet_image.size == (1896, 2036)

        comparison = temp / "size-comparison.png"
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "make_size_comparison.py"),
                str(outputs[52]),
                str(outputs[78]),
                str(comparison),
                "--source-name",
                "bead-layout-preview.png",
            ],
            check=True,
        )
        with Image.open(comparison) as comparison_image:
            assert comparison_image.size == (2330, 1255)

        for source_name in ("product-preview.png", "scene-preview.png"):
            layered_comparison = temp / f"{source_name.removesuffix('.png')}-comparison.png"
            subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "make_size_comparison.py"),
                    str(outputs[52]),
                    str(outputs[78]),
                    str(layered_comparison),
                    "--source-name",
                    source_name,
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            with Image.open(layered_comparison) as comparison_image:
                assert comparison_image.size == (2330, 1255)

        profile_source = temp / "profile-source.png"
        profile_output = temp / "profile-output"
        profile = Image.new("RGBA", (160, 180), (0, 0, 0, 0))
        profile_draw = ImageDraw.Draw(profile)
        profile_draw.ellipse((18, 8, 140, 130), fill=(92, 35, 32, 255))
        profile_draw.polygon(
            [(30, 35), (82, 35), (82, 96), (65, 110), (40, 96), (25, 78), (34, 70)],
            fill=(245, 190, 145, 255),
        )
        profile_draw.ellipse((48, 52, 66, 69), fill=(245, 240, 220, 255))
        profile_draw.ellipse((51, 54, 62, 68), fill=(38, 22, 18, 255))
        profile_draw.line((45, 47, 65, 46), fill=(55, 28, 24, 255), width=3)
        profile_draw.line((30, 80, 40, 81), fill=(170, 75, 83, 255), width=3)
        profile_draw.polygon([(58, 100), (130, 96), (144, 178), (48, 178)], fill=(235, 190, 38, 255))
        profile_draw.rectangle((32, 110, 66, 165), fill=(245, 190, 145, 255))
        profile_draw.rectangle((25, 126, 55, 146), fill=(251, 248, 238, 255))
        profile.save(profile_source)
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "make_bead_pattern.py"),
                str(profile_source),
                str(profile_output),
                "--palette", str(palette),
                "--grid-size",
                "52",
                "--subject-mode",
                "cutout",
                "--design-mode",
                "portrait-cartoon",
                "--portrait-view",
                "profile-left",
                "--face-box",
                "20,20,80,90",
                "--max-colors",
                "12",
            ],
            check=True,
        )
        profile_summary = json.loads((profile_output / "summary.json").read_text(encoding="utf-8"))
        assert profile_summary["ok"] is True
        assert profile_summary["portrait_view"] == "profile-left"
        profile_features = [anchor["feature"] for anchor in profile_summary["feature_anchors"]]
        assert profile_features.count("visible_eye_highlight") == 1
        assert "left_eye_highlight" not in profile_features
        assert "right_eye_highlight" not in profile_features

        back_source = temp / "back-source.png"
        back_output = temp / "back-output"
        back = Image.new("RGBA", (160, 180), (0, 0, 0, 0))
        back_draw = ImageDraw.Draw(back)
        back_draw.ellipse((28, 8, 132, 104), fill=(83, 35, 31, 255))
        back_draw.rectangle((36, 55, 124, 150), fill=(83, 35, 31, 255))
        back_draw.polygon([(36, 88), (124, 88), (146, 178), (14, 178)], fill=(65, 115, 172, 255))
        back_draw.line((80, 90, 80, 178), fill=(180, 205, 228, 255), width=5)
        back_draw.rectangle((14, 100, 34, 168), fill=(241, 184, 145, 255))
        back_draw.rectangle((126, 100, 146, 168), fill=(241, 184, 145, 255))
        back.save(back_source)
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "make_bead_pattern.py"),
                str(back_source),
                str(back_output),
                "--palette", str(palette),
                "--grid-size",
                "52",
                "--subject-mode",
                "cutout",
                "--design-mode",
                "portrait-cartoon",
                "--portrait-view",
                "back",
                "--head-box",
                "28,8,104,96",
                "--max-colors",
                "8",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        back_summary = json.loads((back_output / "summary.json").read_text(encoding="utf-8"))
        assert back_summary["ok"] is True
        assert back_summary["portrait_view"] == "back"
        assert back_summary["validations"]["portrait_back_has_head_anchor"] is True
        assert back_summary["feature_anchors"] == []
    print("Smoke test passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
