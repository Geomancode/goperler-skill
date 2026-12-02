"""Synthetic test colors, NOT a MARD reference or a production palette."""
import csv
import colorsys
from pathlib import Path


def write_test_palette(path: Path) -> Path:
    limits = {"A": 26, "B": 32, "C": 29, "D": 26, "E": 24, "F": 25, "G": 21, "H": 23, "M": 15}
    codes = [f"{s}{n}" for s, limit in limits.items() for n in range(1, limit + 1)]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["code", "name", "hex"])
        for i, code in enumerate(codes):
            rgb = tuple(round(v * 255) for v in colorsys.hsv_to_rgb((i * .61803398875) % 1, .2 + (i % 4) * .2, .15 + (i % 6) * .16))
            if code == "H2":
                rgb = (255, 255, 255)
            writer.writerow([code, "SYNTHETIC TEST ONLY", "#" + "".join(f"{v:02X}" for v in rgb)])
    return path
